#!/usr/bin/env python3
"""Resolve and run a project-local tool."""

from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path

# Cold `entry` skips stdlib the read path does not execute. Importing this
# file (tests, other commands) still binds subprocess for patches.
_ENTRY_MAIN = __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "entry"
if _ENTRY_MAIN:
    hashlib = json = re = runpy = shutil = subprocess = None
else:
    import hashlib
    import json
    import re
    import runpy
    import shutil
    import subprocess  # nosec B404 - executes only fixed owned tool names.


def runtime_module(root: Path, name: str) -> Path:
    """Prefer runtime/<name>; fall back to a flat file from an older tree."""
    nested = root / "runtime" / name
    if nested.is_file():
        return nested
    return root / name


TOOLS = {"uv", "mempalace", "mempalace-mcp", "graphify", "memory", "memory-mcp"}
# Memory writes the shared default-branch store; advisory tools may still query when doctor-healthy.
MEMORY_ORIGIN_MAIN_TOOLS = frozenset({"memory", "memory-mcp"})
ADVISORY_ORIGIN_MAIN_TOOLS = frozenset({"mempalace", "mempalace-mcp", "graphify"})
# #6216: the default branch is resolved from origin/HEAD, never hard-coded; these
# conventional names are only the fallback when origin/HEAD is unset.
DEFAULT_REMOTE = "origin"
FETCH_RETRY_ATTEMPTS = 4
FETCH_RETRY_BASE_SECONDS = 1.0

DEFAULT_BRANCH_FALLBACKS = ("main", "master")
HELP_FLAGS = frozenset({"--help", "-h", "help"})
UPGRADE_USAGE = (
    "usage: tool.py upgrade [--branch BRANCH] [--repository OWNER/REPO] "
    "[--yes] [--allow-dirty] [bootstrap flags...]\n"
    "\n"
    "Upgrade the installed ChaosEngine overlay in place via bootstrap.py."
)
_CAPTURE_STORES = frozenset({"mempalace", "graphify"})


CORE_ENTRY_FILES = ("identity.md", "companions/ethics-card.md", "skills/chaos-engine/SKILL.md")
_COMPANION_FILES = {
    "caveman": "companions/caveman-ultra.md",
    "ponytail": "companions/ponytail-ultra.md",
}


def stopped_companions(opt_out: str) -> frozenset[str]:
    """Same phrases as hooks/lifecycle.py stopped_companion_names. Entry does not import it."""
    folded = str(opt_out or "").casefold()
    if "normal mode" in folded:
        return frozenset(_COMPANION_FILES)
    stopped = set()
    if "stop caveman" in folded:
        stopped.add("caveman")
    if "stop ponytail" in folded:
        stopped.add("ponytail")
    return frozenset(stopped)


def entry_files(opt_out: str = "") -> tuple[str, ...]:
    stopped = stopped_companions(opt_out)
    if len(stopped) >= len(_COMPANION_FILES):
        return CORE_ENTRY_FILES
    return CORE_ENTRY_FILES + ("companions/style-card.md",)


def python_cli() -> str:
    """Operator spelling shared with resolve_command. Windows has no python3.exe."""
    return "py -3" if os.name == "nt" else "python3"


def entry_retrieve() -> str:
    return (
        f"Run `{python_cli()} .chaos-engine/tool.py retrieve --store graphify|mempalace "
        '"<q>"` before the first broad search; record `retrieve: used` or '
        "`skipped(<reason>)`.\n"
    )


def retrieve_refusal() -> str:
    return (
        f"run `{python_cli()} .chaos-engine/tool.py retrieve --store graphify|mempalace "
        '"<q>"` first'
    )


def entry_full_hint(digest: str) -> str:
    return (
        f"ChaosEngine entry unchanged ({digest}); new conversation, context summary, or cards not in context: "
        f"run `{python_cli()} .chaos-engine/tool.py entry --full`.\n"
    )


def _style_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = ""
    for line in text.splitlines(keepends=True):
        if line.startswith("<!-- caveman -->"):
            current = "caveman"
            sections[current] = ""
            continue
        if line.startswith("<!-- ponytail -->"):
            current = "ponytail"
            sections[current] = ""
            continue
        if current:
            sections[current] += line
    return {name: body.strip() for name, body in sections.items()}


def _companion_bundle(installed_root: Path, opt_out: str) -> str:
    """One style card. Stop phrases drop a register. A divergent card file still shows."""
    stopped = stopped_companions(opt_out)
    card = installed_root / "companions" / "style-card.md"
    card_text = card.read_text(encoding="utf-8") if card.is_file() else ""
    sections = _style_sections(card_text) if card_text else {}
    parts = []
    for name, relative in _COMPANION_FILES.items():
        if name in stopped:
            continue
        section = sections.get(name, "")
        path = installed_root / relative
        file_text = path.read_text(encoding="utf-8").strip() if path.is_file() else ""
        if file_text and file_text not in section:
            body = (section + "\n" + file_text).strip() if section else file_text
        else:
            body = section or file_text
        if body:
            parts.append(f"<!-- {relative} -->\n{body}\n")
    if not parts and card_text.strip():
        parts.append(f"<!-- companions/style-card.md -->\n{card_text.strip()}\n")
    return "\n".join(parts)


def delegate_entry(installed_root: Path) -> str:
    """Identity Truth, the ethics card, and the delegate card. No router."""
    identity = (installed_root / "identity.md").read_text(encoding="utf-8")
    start = identity.find("<!-- CHAOSENGINE-IDENTITY-TRUTH:START -->")
    end = identity.find("<!-- CHAOSENGINE-IDENTITY-TRUTH:END -->")
    truth = identity[start:end].strip() if start != -1 and end != -1 else ""
    ethics = (installed_root / "companions" / "ethics-card.md").read_text(encoding="utf-8").strip()
    card = (installed_root / "references" / "delegate-card.md").read_text(encoding="utf-8").strip()
    return "\n\n".join(part for part in (truth, ethics, card) if part) + "\n"


def _context_budget_module(installed_root: Path):
    """Load read-only context-budget module (#495 REQ-1)."""
    for candidate in (
        runtime_module(installed_root, "context_budget.py"),
        runtime_module(Path(__file__).resolve().parent, "context_budget.py"),
    ):
        if candidate.is_file():
            spec = importlib.util.spec_from_file_location("_ce_tool_context_budget", candidate)
            if spec is not None and spec.loader is not None:
                mod = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(mod)
                    return mod
                except Exception:  # nosec B110 - entry must not fail on probe error
                    break
    return None


def entry_bundle(installed_root: Path, opt_out: str = "") -> str:
    """#6377: one startup bundle for bots that auto-load nothing (Grok Bot, GPTs)."""
    mod = _context_budget_module(installed_root)
    project = installed_root.parent if installed_root.name in {".chaos-engine", "chaos-engine"} else Path.cwd()
    budget_info = mod.detect_context_budget(project) if mod is not None else {
        "enabled": False,
        "line": "context-budget: off (unknown window; set CHAOS_ENGINE_CONTEXT_WINDOW)",
    }
    if budget_info.get("enabled") and mod is not None:
        return mod.small_entry_bundle(installed_root, budget_info, entry_retrieve())
    parts = []
    companions = False
    for relative in entry_files(opt_out):
        if relative in _COMPANION_FILES.values() or relative == "companions/style-card.md":
            if not companions:
                rendered = _companion_bundle(installed_root, opt_out)
                if rendered:
                    parts.append(rendered)
                companions = True
            continue
        path = installed_root / relative
        if path.is_file():
            parts.append(f"<!-- {relative} -->\n{path.read_text(encoding='utf-8').strip()}\n")
    footer_lines = (
        mod.entry_budget_footer(budget_info)
        if mod is not None
        else [str(budget_info.get("line") or "context-budget: off")]
    )
    economy = runtime_module(installed_root, "token_economy.py")
    if economy.is_file():
        import importlib.util

        spec = importlib.util.spec_from_file_location("_chaos_engine_token_economy", economy)
        if spec is not None and spec.loader is not None:
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            for persona in module.persona_files(installed_root):
                parts.append(f"<!-- persona -->\n{persona.read_text(encoding='utf-8').strip()}\n")
            parts.append(module.receipt(installed_root, stopped=stopped_companions(opt_out)))
            parts.extend(footer_lines)
            return "\n".join(parts)
    parts.extend(footer_lines)
    parts.append(entry_retrieve())
    return "\n".join(parts)


def entry_identity_line(installed_root: Path) -> str:
    """Repo-local ChaosEngine git identity outside allowed remotes → one warning line."""
    path = runtime_module(installed_root, "commit_identity.py")
    if not path.is_file():
        # Source-tree layout during development.
        alt = runtime_module(installed_root.parent / "chaos-engine", "commit_identity.py")
        path = alt if alt.is_file() else path
    if not path.is_file():
        return ""
    import importlib.util

    spec = importlib.util.spec_from_file_location("_ce_commit_identity_entry", path)
    if spec is None or spec.loader is None:
        return ""
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:  # nosec B110 - entry must not crash
        return ""
    project = installed_root.parent if installed_root.name == ".chaos-engine" else installed_root
    warn = module.entry_identity_warning(project)
    return (warn + "\n") if warn else ""


def _tasks_root() -> Path:
    override = os.environ.get("CHAOS_ENGINE_TASKS_DIR")
    if override:
        return Path(override)
    base = os.environ.get("XDG_STATE_HOME") or str(Path.home() / ".local" / "state")
    return Path(base) / "chaos-engine" / "tasks"


def _entry_unfinished_fast(project: Path) -> str:
    """Same listing as task_ledger.unfinished_listing, without importing that module."""
    root = _tasks_root()
    if not root.is_dir():
        return ""
    import json

    try:
        stale_days = float(os.environ.get("CHAOS_ENGINE_RESUME_STALE_DAYS") or 7)
    except ValueError:
        stale_days = 7.0
    missing_next = "(missing: rerun checkpoint with --next \"<exact next step>\")"
    now = time.time()
    project_real = os.path.realpath(project)
    rows_out = []
    for path in sorted(root.glob("*.jsonl")):
        parsed = []
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        lines = text.splitlines()
        last_nonempty = None
        for _line in reversed(lines):
            stripped = _line.strip()
            if stripped:
                last_nonempty = stripped
                break
        if last_nonempty:
            try:
                last_row = json.loads(last_nonempty)
                if isinstance(last_row, dict) and last_row.get("step") == "done":
                    continue
            except json.JSONDecodeError:
                pass
        for line in lines:
            try:
                parsed.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        stepped = [row for row in parsed if "step" in row]
        if not stepped or stepped[-1].get("step") == "done":
            continue
        timed = [row for row in parsed if "t" in row]
        if not timed:
            continue
        workdir = ""
        nxt = ""
        for row in reversed(parsed):
            if not workdir and row.get("workdir"):
                workdir = str(row["workdir"])
            if not nxt and row.get("next"):
                nxt = str(row["next"])
            if workdir and nxt:
                break
        if not workdir:
            continue
        wd = os.path.realpath(workdir)
        if not (wd == project_real or wd.startswith(project_real + os.sep) or project_real.startswith(wd.rstrip(os.sep) + os.sep)):
            continue
        last_t = timed[-1]["t"]
        rows_out.append((last_t, path.stem, workdir, nxt or missing_next, now - last_t > stale_days * 86400))
    if not rows_out:
        return ""
    rows_out.sort(key=lambda row: row[0], reverse=True)
    lines = ["Unfinished tasks (run `tool.py resume TASK` first; follow its `Resume at:`):"]
    for last_t, name, _workdir, nxt, stale in rows_out:
        when = time.strftime("%Y-%m-%d %H:%M", time.localtime(last_t))
        tag = " [stale]" if stale else ""
        lines.append(f"- {name}{tag} ({when}): Resume at: {nxt}")
    return "\n".join(lines) + "\n"


def entry_unfinished(installed_root: Path) -> str:
    """#8065 R3: unfinished task checkpoints for this project, newest first ('' when none)."""
    project = installed_root.parent if installed_root.name == ".chaos-engine" else Path.cwd()
    return _entry_unfinished_fast(project)
    project = installed_root.parent if installed_root.name == ".chaos-engine" else Path.cwd()
    try:
        module = runpy.run_path(str(candidate))
        return module["unfinished_listing"](project)
    except Exception:  # nosec B110 - entry must not crash
        return ""


def _load_wake_pack(installed_root: Path):
    """Load runtime/wake_pack.py from the installed root or colocated source tree."""
    candidates = (
        runtime_module(installed_root, "wake_pack.py"),
        runtime_module(Path(__file__).resolve().parent, "wake_pack.py"),
    )
    for path in candidates:
        if path.is_file():
            spec = importlib.util.spec_from_file_location("_chaos_engine_wake_pack", path)
            if spec is not None and spec.loader is not None:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module
    return None


def _env_memory_project(installed_root: Path) -> Path:
    if installed_root.name in {".chaos-engine", "chaos-engine"}:
        return installed_root.parent
    if installed_root.resolve() == Path(__file__).resolve().parent:
        return Path.cwd()
    return installed_root


def _claude_project_key(root: str) -> str:
    """ASCII twin of wake_pack's ``re.sub(r'[^A-Za-z0-9-]', '-', root)``."""
    return "".join(ch if ("A" <= ch <= "Z" or "a" <= ch <= "z" or ch.isdigit() or ch == "-") else "-" for ch in root)


def _memory_index_present(project: Path) -> bool:
    """shortcut: miss-path of wake_pack.find_memory_index_files, upgrade when that finder grows a root."""
    environ = os.environ
    root = Path(project).resolve()
    candidates: list[Path] = []
    raw_memory_dir = str(environ.get("MEMORY_DIR") or "").strip()
    if raw_memory_dir:
        mem_path = Path(raw_memory_dir)
        candidates.append(mem_path if mem_path.is_file() else mem_path / "MEMORY.md")
    candidates.append(root / ".memory" / "MEMORY.md")
    candidates.append(root / ".claude" / "memory" / "MEMORY.md")
    raw_home = str(environ.get("HOME") or environ.get("USERPROFILE") or "").strip()
    if not raw_home:
        expanded = os.path.expanduser("~")
        if expanded and not expanded.startswith("~"):
            raw_home = expanded
    if raw_home:
        home = Path(raw_home)
        root_text = str(root)
        encoded = (
            _claude_project_key(root_text),
            root_text.replace("\\", "-").replace("/", "-").replace(":", "-"),
        )
        seen: set[str] = set()
        for item in encoded:
            if item in seen:
                continue
            seen.add(item)
            candidates.append(home / ".claude" / "projects" / item / "memory" / "MEMORY.md")
    for candidate in candidates:
        try:
            if candidate.is_file():
                return True
        except OSError:
            continue
    return False


def entry_env_memory(installed_root: Path) -> str:
    """#205: surface OS/shell/tools memory index hints only when entries match (0 bytes otherwise)."""
    try:
        project = _env_memory_project(installed_root)
        if not _memory_index_present(project):
            return ""
        module = _load_wake_pack(installed_root)
        if module is None or not hasattr(module, "env_memory_hints"):
            return ""
        hints = module.env_memory_hints(project)
        return (hints + "\n") if hints else ""
    except Exception:  # nosec B110 - entry must not crash
        return ""


def env_memory_command(installed_root: Path, arguments: list[str]) -> int:
    """`tool.py env-memory [--tools a,b] [--memory-dir DIR]`: print matching MEMORY.md lines (#205)."""
    import argparse

    if arguments and arguments[0] in HELP_FLAGS:
        print(
            "usage: tool.py env-memory [--tools a,b] [--memory-dir DIR] [--project PATH]\n"
            "\n"
            "Print MEMORY.md index entries matching the current OS, shell, and requested tools.\n"
            "Prints nothing (exit 0) when no index exists or no entry matches.\n",
            end="",
        )
        return 0
    parser = argparse.ArgumentParser(prog="tool.py env-memory", add_help=True)
    parser.add_argument("--tools", action="append", default=[], help="Comma-separated tool names")
    parser.add_argument("--memory-dir", default=None, help="Directory containing MEMORY.md")
    parser.add_argument("--project", type=Path, default=None, help="Project directory")
    try:
        args = parser.parse_args(arguments)
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else 0
    module = _load_wake_pack(installed_root)
    if module is None or not hasattr(module, "env_memory_hints"):
        return 0
    env = dict(os.environ)
    if args.memory_dir:
        env["MEMORY_DIR"] = str(args.memory_dir)
    project = args.project if args.project is not None else _env_memory_project(installed_root)
    hints = module.env_memory_hints(project, env=env, tools=args.tools)
    if hints:
        print(hints)
    return 0


def _load_runtime_file(name: str):
    path = Path(__file__).resolve().parent / "runtime" / name
    spec = importlib.util.spec_from_file_location(f"_ce_tool_{name.replace('.', '_')}", path)
    if spec is None or spec.loader is None:
        raise ImportError(name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def entry_output(
    installed_root: Path,
    full: bool = False,
    opt_out: str = "",
    *,
    request: str = "",
    project: Path | None = None,
    tier: str = "",
    record: bool = False,
    role: str = "",
) -> str:
    """Installed re-runs print one line while the bundle is unchanged (token economy).

    A small fixture prints the compact tier bundle. This large repo stays on the normal bundle.
    """
    if role == "delegate":
        return delegate_entry(installed_root)
    if request or project is not None or tier:
        ceremony = _load_runtime_file("ceremony_tier.py")
        project_path = Path(project) if project is not None else None
        if tier in ceremony.TIERS:
            decision = {"tier": tier, "reasons": ["explicit tier"]}
        else:
            decision = ceremony.classify_task(request, root=project_path)
        if record and project_path is not None:
            ceremony.record_tier(project_path, decision)
        if decision.get("tier") == "small":
            return ceremony.small_entry_text()
    return (
        _entry_output(installed_root, full, opt_out)
        + entry_env_memory(installed_root)
        + entry_unfinished(installed_root)
    )


def _entry_cli(arguments: list[str]) -> tuple[bool, str, str, str, str, str]:
    full = False
    project = ""
    request = ""
    tier = ""
    role = ""
    rest: list[str] = []
    index = 0
    while index < len(arguments):
        arg = arguments[index]
        if arg == "--full":
            full = True
        elif arg == "--project" and index + 1 < len(arguments):
            index += 1
            project = arguments[index]
        elif arg.startswith("--project="):
            project = arg.split("=", 1)[1]
        elif arg == "--request" and index + 1 < len(arguments):
            index += 1
            request = arguments[index]
        elif arg.startswith("--request="):
            request = arg.split("=", 1)[1]
        elif arg == "--tier" and index + 1 < len(arguments):
            index += 1
            tier = arguments[index]
        elif arg.startswith("--tier="):
            tier = arg.split("=", 1)[1]
        elif arg == "--role" and index + 1 < len(arguments):
            index += 1
            role = arguments[index]
        elif arg.startswith("--role="):
            role = arg.split("=", 1)[1]
        else:
            rest.append(arg)
        index += 1
    return full, project, request, tier, " ".join(rest), role


def _memory_save_main(arguments: list[str]) -> int | None:
    outcome = _load_runtime_file("memory_save.py").intercept(arguments)
    if outcome is None:
        return None
    code, out, err = outcome
    if out:
        sys.stdout.write(out)
    if err:
        sys.stderr.write(err)
    return code


def _entry_output(installed_root: Path, full: bool = False, opt_out: str = "") -> str:
    bundle = entry_bundle(installed_root, opt_out)
    if installed_root.name != ".chaos-engine":
        return bundle
    import hashlib

    digest = hashlib.sha256(bundle.encode("utf-8")).hexdigest()[:12]
    stamp = installed_root / "runtime" / "entry-stamp"
    try:
        unchanged = stamp.read_text(encoding="utf-8").split(" ", 1)[0].strip() == digest
    except OSError:
        unchanged = False
    identity = entry_identity_line(installed_root)
    if unchanged and not full:
        return identity + entry_full_hint(digest)
    write_entry_stamp(installed_root, opt_out, digest)
    return identity + bundle


def write_entry_stamp(installed_root: Path, opt_out: str = "", digest: str = "") -> None:
    """The one load-stamp writer: `entry` (bots) and SessionStart/PreCompact (CLI hooks)."""
    import hashlib

    if not digest:
        digest = hashlib.sha256(entry_bundle(installed_root, opt_out).encode("utf-8")).hexdigest()[:12]
    stamp = installed_root / "runtime" / "entry-stamp"
    try:
        stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp.write_text(f"{digest} {int(time.time())} {opt_out}".rstrip() + "\n", encoding="utf-8")
    except OSError:
        pass  # read-only installs simply print the bundle every time


def entry_stamp_time(installed_root: Path) -> int:
    try:
        return int((installed_root / "runtime" / "entry-stamp").read_text(encoding="utf-8").split(" ", 2)[1])
    except (OSError, ValueError, IndexError):
        return 0


RETRIEVE_REFUSAL = retrieve_refusal()


def retrieve_owed(installed_root: Path, arguments: list[str]) -> bool:
    """Bot twin of the CLI Stop retrieve gate: a work step needs a retrieve since the last load."""
    if installed_root.name != ".chaos-engine" or len(arguments) < 2:
        return False
    if arguments[1] in {"done", "--budget"} or "--start" in arguments or "--budget" in arguments:
        return False
    gate = installed_root / "hooks" / "retrieve_justification.py"
    if not gate.is_file():
        return False  # partial core: doctor reports it; the CLI Stop gate is absent there too
    spec = importlib.util.spec_from_file_location("_chaos_engine_justification", gate)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return not module.retrieved_since(installed_root.parent, entry_stamp_time(installed_root))


LOAD_STAMP_MAX_AGE = 40 * 60
LOAD_STAMP_GATED = {"checkpoint", "resume"}
LOAD_STAMP_REFUSAL = "run entry --full"


def load_stamp_fresh(installed_root: Path, now: float | None = None) -> bool:
    """Load-stamp gate: the cards were printed by `entry --full` (or a changed bundle) under 40 min ago."""
    if installed_root.name != ".chaos-engine":
        return True
    try:
        digest, stamped, *phrase = (installed_root / "runtime" / "entry-stamp").read_text(encoding="utf-8").split(" ", 2)
        age = (time.time() if now is None else now) - int(stamped)
    except (OSError, ValueError):
        return False
    current = hashlib.sha256(entry_bundle(installed_root, " ".join(phrase).strip()).encode("utf-8")).hexdigest()[:12]
    return 0 <= age <= LOAD_STAMP_MAX_AGE and digest == current


def load_stamp_refusal(installed_root: Path, tool: str) -> str:
    """#7207: say why the stamp is stale and list every step, in order."""
    try:
        digest, stamped, *phrase = (installed_root / "runtime" / "entry-stamp").read_text(encoding="utf-8").split(" ", 2)
        current = hashlib.sha256(entry_bundle(installed_root, " ".join(phrase).strip()).encode("utf-8")).hexdigest()[:12]
        why = "bundle changed after entry (reinstall?)" if digest != current else "stamp older than 40 min"
    except (OSError, ValueError):
        why = "no entry stamp"
    steps = ["install/repair if doctor is not pass", "`tool.py entry --full`"]
    if tool == "checkpoint":
        steps += [retrieve_refusal().removesuffix(" first"), "`tool.py checkpoint <task> <step> --start --spec PATH`"]
    else:
        steps += [f"`tool.py {tool} <task>`"]
    return f"{LOAD_STAMP_REFUSAL} ({why}). Order: " + "; then ".join(steps)


MAINTAIN_STASH = "chaos-engine-maintain"
MAINTAIN_RELOAD = (
    "Reload now: re-read `.chaos-engine/skills/chaos-engine/SKILL.md` and both companion "
    "cards (bots without hooks: `tool.py entry`, see references/bot-entry.md).\n"
)


def _bind_runner(runner):
    """Default runner is subprocess.run. Entry leaves subprocess unbound until a git command."""
    if runner is not None:
        return runner
    global subprocess
    if subprocess is None:
        import subprocess as module

        subprocess = module
    return subprocess.run


def _maintain_git(project: Path, *args: str, runner=None) -> subprocess.CompletedProcess:
    return _bind_runner(runner)(  # nosec B603 - fixed Git argv, no shell.
        [_git_executable(), *args], cwd=project, capture_output=True, text=True, check=False
    )


def maintain_sync(project: Path, *, runner=None) -> tuple[bool, str]:
    """Fast-forward the default-branch checkout, keeping tracked edits (#6377)."""
    runner = _bind_runner(runner)
    def git(*args: str) -> subprocess.CompletedProcess:
        return _maintain_git(project, *args, runner=runner)

    branch = default_branch_name(project)
    current = git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if current != branch:
        return True, f"sync: skipped (on {current or 'detached HEAD'}, not {branch})"
    # Coordinator 2026-10-31: GnuTLS handshake / non-proper TLS termination on fetch.
    fetch_ok = False
    fetch_detail = ""
    for attempt in range(FETCH_RETRY_ATTEMPTS):
        if attempt:
            time.sleep(FETCH_RETRY_BASE_SECONDS * (2 ** (attempt - 1)))
        fetched = git("fetch", DEFAULT_REMOTE, branch)
        if fetched.returncode == 0:
            fetch_ok = True
            break
        fetch_detail = (fetched.stderr or fetched.stdout or "").strip()
        blob = fetch_detail.upper()
        transient = any(
            marker in blob
            for marker in (
                "GNUTLS",
                "TLS",
                "SSL",
                "UNEXPECTED_EOF",
                "CONNECTION RESET",
                "HTTP/2",
                "RPC FAILED",
                "CURL",
            )
        )
        if not transient and attempt + 1 < FETCH_RETRY_ATTEMPTS:
            # Unknown failure: still retry once more (network blips vary by lib).
            continue
        if not transient:
            break
    if not fetch_ok:
        return False, f"sync: failed (git fetch {DEFAULT_REMOTE} {branch})"
    behind = git("rev-list", "--count", f"HEAD..{DEFAULT_REMOTE}/{branch}").stdout.strip()
    if behind in {"", "0"}:
        return True, "sync: current"
    dirty = bool(git("status", "--porcelain", "--untracked-files=no").stdout.strip())
    if dirty and git("stash", "push", "-m", MAINTAIN_STASH).returncode != 0:
        return False, "sync: failed (could not stash tracked edits)"
    merged = git("merge", "--ff-only", f"{DEFAULT_REMOTE}/{branch}").returncode == 0
    if dirty and git("stash", "pop").returncode != 0:
        return False, f"sync: conflict restoring edits; they stay in `git stash list` ({MAINTAIN_STASH})"
    if not merged:
        return False, f"sync: failed (not a fast-forward of {DEFAULT_REMOTE}/{branch})"
    return True, f"sync: fast-forwarded {behind} commit(s)" + (", edits kept" if dirty else "")


MAINTAIN_UNKNOWN_SOURCE = (
    "maintain: cannot recover the install source from its digest; rerun the install one-liner "
    "(or set CHAOS_ENGINE_REPOSITORY=owner/repository) (#6664)"
)


MAINTAIN_NO_LOCAL_SOURCE = (
    "maintain: this harness was installed from a local source and the project has no "
    "chaos-engine/install.py to reinstall from; rerun the install one-liner (#6757)"
)


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _origin_repository(project: Path) -> str:
    """`owner/name` of the project's origin remote, or "" when it is not a GitHub remote."""
    try:
        url = _maintain_git(project, "remote", "get-url", DEFAULT_REMOTE).stdout.strip()
    except (OSError, ValueError):
        return ""
    match = re.search(r"github\.com[:/]([\w.-]+/[\w.-]+?)(?:\.git)?/?$", url)
    return match.group(1) if match else ""


def _match_digest(digest: object, candidates: tuple[str, ...], *, fold: bool = False) -> str:
    """First candidate whose sha256 equals the recorded digest, else ""."""
    for candidate in candidates:
        if candidate and _digest(candidate.casefold() if fold else candidate) == digest:
            return candidate
    return ""


INSTALL_SOURCE_RECORD = ".chaos-engine-state/install-source.json"


def _recorded_install_source(project: Path) -> tuple[str, str]:
    """`repository`/`branch` the bootstrap wrote to local, untracked state."""
    import json

    try:
        value = json.loads((project / INSTALL_SOURCE_RECORD).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "", ""
    if not isinstance(value, dict):
        return "", ""
    repository, branch = value.get("repository"), value.get("branch")
    return (repository if isinstance(repository, str) else "",
            branch if isinstance(branch, str) else "")


def recorded_source(source: dict, project: Path) -> tuple[str, str]:
    """Plain `repository`/`branch` win; git-digest installs match candidates by sha256 (#6664).

    A consumer repository's origin is not the harness source, so the source the
    bootstrap recorded in local state is a candidate too; any candidate is used only when
    its digest matches the manifest.
    """
    recorded_repository, recorded_branch = _recorded_install_source(project)
    repository = str(source.get("repository") or "") or _match_digest(
        source.get("repositorySha256"),
        (os.environ.get("CHAOS_ENGINE_REPOSITORY", ""), _origin_repository(project),
         recorded_repository), fold=True)
    branch = str(source.get("branch") or "") or _match_digest(
        source.get("branchSha256"),
        (default_branch_name(project), *DEFAULT_BRANCH_FALLBACKS, recorded_branch))
    return repository, branch


STORES_REFRESH_JOB = "stores-refresh"


def maintain_commands(installed_root: Path, project: Path) -> list[list[str]]:
    """Reinstall from the recorded source, then doctor and a stale-store refresh.

    Raises ValueError when the source cannot be recovered; empty values are never passed on.
    """
    import json

    manifest = json.loads((installed_root / "manifest.json").read_text(encoding="utf-8"))
    source = manifest.get("source", {})
    python = sys.executable
    if source.get("kind") == "local":
        reinstall = local_reinstall_command(project)
    else:
        repository, branch = recorded_source(source, project)
        if not repository:
            raise ValueError(MAINTAIN_UNKNOWN_SOURCE)
        reinstall = [python, str(installed_root / "bootstrap.py"), "--project", str(project), "--repository", repository]
        if branch:
            reinstall += ["--branch", branch]
    # Do not pin the recorded distribution. The one-liner reidentifies the
    # project (pack home, product user, or portable) and must be able to
    # replace a wrong id from an older install.
    return [
        reinstall,
        [python, str(installed_root / "install.py"), "doctor", "--project", str(project)],
        # #6849: the re-mine can take many minutes after main moves; run it as a durable job.
        [python, str(installed_root / "tool.py"), "job", "start", STORES_REFRESH_JOB, "--",
         python, str(installed_root / "tool.py"), "stores", "refresh", "--if-stale"],
    ]


def local_reinstall_command(project: Path) -> list[str]:
    """Reinstall a `kind: local` harness from a snapshot of the project's own source (#6757).

    The snapshot lives outside the tree, matching the repo-only command in bot-entry.md.
    """
    import tempfile

    source = project / "chaos-engine"
    if not (source / "install.py").is_file():
        raise ValueError(MAINTAIN_NO_LOCAL_SOURCE)
    commit = _maintain_git(project, "rev-parse", "HEAD").stdout.strip()
    snapshot = Path(tempfile.mkdtemp(prefix="chaos-engine-maintain-")) / "chaos-engine"
    shutil.copytree(source, snapshot, ignore=shutil.ignore_patterns("__pycache__"))
    for kind in ("ce-pack", "ce-addons"):
        for path in sorted(project.glob(f"*/{kind}")):
            if path.is_symlink() or not path.is_dir():
                continue
            destination = snapshot.parent / path.parent.name / kind
            if destination.exists() or path.resolve() == destination.resolve():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(path, destination, ignore=shutil.ignore_patterns("__pycache__"))
    return [sys.executable, str(snapshot / "install.py"), "install", "--project", str(project),
            "--source", str(snapshot), "--commit", commit]


def refresh_runs_superseded_code(installed_root: Path, project: Path) -> bool:
    """A live stores refresh started before the reinstall replaced stores.py keeps running old code."""
    import json

    lease_path = project / ".chaos-engine-state/jobs" / STORES_REFRESH_JOB / "lease.json"
    stores = runtime_module(installed_root, "stores.py")
    try:
        lease = json.loads(lease_path.read_text(encoding="utf-8"))
        installed_at = stores.stat().st_mtime
    except (OSError, ValueError):
        return False
    if not isinstance(lease, dict) or lease.get("state") != "running":
        return False
    return float(lease.get("started_at") or 0) < installed_at


def maintain(installed_root: Path, *, runner=None) -> int:
    """`tool.py maintain`: sync, reinstall, doctor, refresh, reload (#6377)."""
    runner = _bind_runner(runner)
    project = shared_project_root(installed_root.resolve().parent)
    ok, summary = maintain_sync(project, runner=runner)
    print(summary)
    if not ok:
        return 1
    mindset_path = runtime_module(installed_root, "harness_mindset.py")
    if mindset_path.is_file():
        mindset = runpy.run_path(str(mindset_path))
        project_for_prune = project
        pruned = mindset["prune_orphaned_host_entries"](project_for_prune)
        print(f"maintain: pruned {len(pruned['removed'])} orphaned host entries")
        print("maintain: " + mindset["usage_line"](project_for_prune))
    try:
        commands = maintain_commands(installed_root, project)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    for command in commands:
        if STORES_REFRESH_JOB in command and refresh_runs_superseded_code(installed_root, project):
            print("maintain: restarting stores refresh on the reinstalled code")
            runner([sys.executable, str(installed_root / "tool.py"), "job", "stop", STORES_REFRESH_JOB],
                   cwd=project, check=False)  # nosec B603 - fixed owned argv.
        completed = runner(command, cwd=project, check=False)  # nosec B603 - fixed owned argv.
        if STORES_REFRESH_JOB in command:
            if getattr(completed, "returncode", 0) != 0:
                print(f"maintain: warning: stores refresh not started (already running or failed); "
                      f"check `tool.py job status {STORES_REFRESH_JOB}`", file=sys.stderr)
            else:
                print(f"maintain: stores refresh runs in the background; `tool.py job status {STORES_REFRESH_JOB}`")
            continue
        if completed.returncode != 0:
            print(f"maintain: failed at `{' '.join(command[1:3])}`", file=sys.stderr)
            return completed.returncode or 1
    print(MAINTAIN_RELOAD, end="")
    return 0


def upgrade(installed_root: Path, arguments: list[str], *, runner=None) -> int:
    """`tool.py upgrade`: reinstall the installed overlay in place via bootstrap.py (#184)."""
    if arguments and arguments[0] in HELP_FLAGS:
        print(UPGRADE_USAGE)
        return 0
    runner = _bind_runner(runner)

    def given(flag: str) -> bool:
        prefix = flag + "="
        return flag in arguments or any(item.startswith(prefix) for item in arguments)

    resolved = installed_root.resolve()
    project = shared_project_root(
        resolved.parent if resolved.name in {".chaos-engine", "chaos-engine"} else resolved
    )
    bootstrap = installed_root / "bootstrap.py"
    if not bootstrap.is_file():
        bootstrap = project / ".chaos-engine" / "bootstrap.py"
    if not bootstrap.is_file():
        bootstrap = Path(__file__).resolve().parent / "bootstrap.py"
    if not bootstrap.is_file():
        print("upgrade: bootstrap.py not found", file=sys.stderr)
        return 1
    import json

    source: dict = {}
    try:
        payload = json.loads((installed_root / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        payload = None
    if isinstance(payload, dict) and isinstance(payload.get("source"), dict):
        source = payload["source"]
    try:
        repository, branch = recorded_source(source, project)
    except (OSError, ValueError, subprocess.CalledProcessError):
        repository, branch = "", ""
    if not repository:
        repository = os.environ.get("CHAOS_ENGINE_REPOSITORY") or "ShaftHQ/chaosengine-harness"
    if not branch:
        branch = os.environ.get("CHAOS_ENGINE_BRANCH") or "main"
    cmd = [sys.executable, str(bootstrap)]
    if not given("--project"):
        cmd.extend(["--project", str(project)])
    if not given("--repository") and not given("--source"):
        cmd.extend(["--repository", repository])
    if not given("--branch") and not given("--commit"):
        cmd.extend(["--branch", branch])
    cmd.extend(arguments)
    completed = runner(cmd, cwd=project, check=False)  # nosec B603 - fixed bootstrap argv, no shell.
    return int(completed.returncode)


def tool_help_text() -> str:
    """One usage text for every host. There is no per-host help."""
    names = ", ".join(sorted(TOOLS | {"retrieve", "entry", "env-memory", "maintain", "upgrade", "job", "checkpoint", "resume", "delete-check", "backups-watch", "pre-done", "plan", "force-push-approve", "output-search", "output-resume", "output-stats", "output-purge", "ethics-check", "supply-chain", "ce-version", "explore", "lessons", "issues", "local-runtime", "routing", "prompt"}))
    return (
        "usage: tool.py <tool|retrieve> [args...]\n"
        "       tool.py --help\n"
        "\n"
        f"tools: {names}\n"
        "\n"
        "entry (bots without hooks: print core card, companions, retrieve step):\n"
        "  tool.py entry [--full] [stop phrase]  (one line while unchanged; --full reprints)\n"
        "\n"
        "env-memory (surface MEMORY.md entries matching current OS, shell, and tools; #205):\n"
        "  tool.py env-memory [--tools a,b] [--memory-dir DIR]  (exit 0; empty when no match)\n"
        "\n"
        "ethics-check (no assessment submit and no live answer-feed without this receipt):\n"
        "  tool.py ethics-check [receipt.json]  (exit 0 allow or alternative; exit 2 person-only submit, decline, or live_feed)\n"
        "\n"
        "issues (upstream ChaosEngine harness bug-report URL and safe gh command):\n"
        "  tool.py issues\n"
        "\n"
        "maintain (after each delivery: fast-forward, reinstall, doctor, refresh, reload):\n"
        "  tool.py maintain\n"
        "\n"
        "upgrade (installed overlay in place via bootstrap.py):\n"
        "  tool.py upgrade [--branch BRANCH] [--repository OWNER/REPO] [--yes] [--allow-dirty]\n"
        "\n"
        "siblings (nightly trackers that share a signature, before triage):\n"
        "  tool.py siblings nightly-failure:<workflow>\n"
        "\n"
        "retrieve (MemPalace or Graphify checks justify later file reads):\n"
        "  tool.py retrieve [--store {memory,mempalace,graphify}] [--mode impact] [--project PATH] [--dry-run] QUERY\n"
        "  tool.py mempalace search QUERY\n"
        "  tool.py graphify query QUERY\n"
        "  tool.py stores refresh [--if-stale]\n"
        "  tool.py stores install-schedule\n"
        "  tool.py stores status\n"
        "\n"
        "job (long work that outlives the session; one worker per job; references/durable-jobs.md):\n"
        "  tool.py job start NAME [--heartbeat S] [--stale S] [--idle-timeout S] [--watch-log P]... [--part-dir D]... -- CMD...\n"
        "  tool.py job status NAME [--json]  (exit 0 live/done, 3 stale/stalled, 4 failed, 5 stopped, 6 absent)\n"
        "  tool.py job wait NAME [--timeout S] [--tail N]  (block until not live; 7 = still live)\n"
        "  tool.py job resume NAME  (watchdog: no-op while live or done)\n"
        "  tool.py job stop NAME\n"
        "  tool.py job checkpoint NAME STEP [--check]\n"
        "\n"
        "checkpoint/resume (agent work across session caps; references/durable-jobs.md):\n"
        "  tool.py checkpoint TASK STEP [--branch B] [--pr N] [--next TEXT] [--start]  (exit 3 = past 35 min, stop)\n"
        "  tool.py checkpoint TASK STEP --start --workdir PATH [--prereq swap|disk:GiB|mem:GiB]  (exit 5 = volatile root)\n"
        "  tool.py checkpoint TASK --verify  (exit 7 = pushed HEAD has no checkpoint)\n"
        "  tool.py checkpoint TASK --budget [35]  (exit 3 = wrap up now)\n"
        "  tool.py resume [TASK]  (brief from the handoff receipt: SHA, open step, verification; exit 6 = no ledger)\n"
        "\n"
        "plan (visual steps, no network; references/visual-plans.md):\n"
        "  tool.py plan new TASK (--from plan.json | --from-md checklist.md) [--goal TEXT]\n"
        "  tool.py plan show TASK [--format term|md|mermaid|html|json] [--out PATH] [--pr-section]\n"
        "  tool.py plan step TASK STEP --status STATUS [--evidence KIND:REF]... [--note TEXT]\n"
        "  tool.py plan edit TASK (--add TITLE [--after ID] | --remove ID | --move ID --after ID | --retitle ID TEXT)\n"
        "  tool.py plan approve TASK [--comment STEP:TEXT]... [--code CODE] [--ref TEXT] | --request-code\n"
        "  tool.py plan stop TASK\n"
        "  tool.py plan gate TASK  (exit 0 approved, 4 awaiting, 5 stopped, 6 no plan)\n"
        "  tool.py plan watch TASK\n"
        "  tool.py plan walkthrough TASK [--out PATH]\n"
        "\n"
        "pre-done (report parity, and the mechanical done gate):\n"
        "  tool.py pre-done REPORT.md [--json]  (exit 1 = findings, 2 = usage)\n"
        "  tool.py pre-done --gate OBS.json  (exit 1 = a mechanical rule was skipped, 2 = usage)\n"
        "\n"
        "supply-chain (outside-skill pin and provenance; #8060):\n"
        "  tool.py supply-chain pin PATH HASH  (exit 1 = bytes do not match the pin)\n"
        "  tool.py supply-chain provenance --name NAME --origin ORIGIN --trust TRUST  (exit 1 = provenance required)\n"
        "\n"
        "ce-version (read and check the harness VERSION file):\n"
        "  tool.py ce-version check  (exit 1 = missing, invalid, or future-dated)\n"
        "  tool.py ce-version read|broadcast [--path VERSION]\n"
        "\n"
        "output store (manual search of saved tool output; it does not replace host output):\n"
        "  tool.py output-search QUERY [--project PATH]\n"
        "  tool.py output-resume ID [--project PATH]\n"
        "  tool.py output-stats [--project PATH]\n"
        "  tool.py output-purge [--project PATH]\n"
        "\n"
        "local-runtime (verify smoke test and budget analysis for local OpenAI-compat runtimes):\n"
        "  tool.py local-runtime verify [--base-url URL] [--model NAME] [--receipt PATH]\n"
        "  tool.py local-runtime budget [--context N] [--headroom PCT] [--hardware-json PATH]\n"
    )


def _record_store_output(installed_root: Path, store: str, text: str) -> None:
    path = installed_root / "hooks" / "retrieve_justification.py"
    if not path.is_file() or not text.strip():
        return
    spec = importlib.util.spec_from_file_location("chaos_engine_retrieve_justification", path)
    if spec is None or spec.loader is None:
        return
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.record_citations(
        shared_project_root(installed_root.resolve().parent),
        store,
        text,
    )


def _git_executable() -> str:
    """Resolve git once to an absolute path (Bandit B607 parity, #6165)."""
    git = shutil.which("git")
    if git is None:
        raise FileNotFoundError("git executable not found on PATH")
    return git


def shared_project_root(project: Path) -> Path:
    """Resolve the primary checkout that owns shared MemPalace / Memory / Graphify state."""
    if not (project / "tools/repository-map/resolve_mempalace.py").is_file():
        return project.resolve()
    git_file = project / ".git"
    if git_file.is_file():
        try:
            pointer = git_file.read_text(encoding="utf-8").strip()
            if pointer.startswith("gitdir: "):
                gitdir = Path(pointer[len("gitdir: ") :].strip())
                if not gitdir.is_absolute():
                    gitdir = (project / gitdir).resolve()
                common_text = (gitdir / "commondir").read_text(encoding="utf-8").strip()
                common = Path(common_text)
                if not common.is_absolute():
                    common = (gitdir / common).resolve()
                return common.parent.resolve()
        except (OSError, ValueError):
            pass
    try:
        completed = subprocess.run(  # nosec B603 - fixed Git query, no shell.
            [_git_executable(), "rev-parse", "--git-common-dir"],
            cwd=project,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return project.resolve()
    common = Path(completed.stdout.strip())
    if not common.is_absolute():
        common = (project / common).resolve()
    return common.parent.resolve()


def default_branch_name(root: Path) -> str:
    """Resolve the remote default branch from origin/HEAD, else a conventional fallback."""
    try:
        git = _git_executable()
        symbolic = subprocess.run(  # nosec B603 - fixed Git query, no shell.
            [git, "symbolic-ref", "--quiet", f"refs/remotes/{DEFAULT_REMOTE}/HEAD"],
            cwd=root, capture_output=True, text=True, check=False,
        ).stdout.strip()
        prefix = f"refs/remotes/{DEFAULT_REMOTE}/"
        if symbolic.startswith(prefix):
            return symbolic[len(prefix):]
        for name in DEFAULT_BRANCH_FALLBACKS:
            probe = subprocess.run(  # nosec B603 - fixed Git query, no shell.
                [git, "rev-parse", "--verify", "--quiet", f"{prefix}{name}"],
                cwd=root, capture_output=True, text=True, check=False,
            )
            if probe.returncode == 0:
                return name
    except (OSError, ValueError):
        # No git or no probe: fall back to the first documented default below.
        pass
    return DEFAULT_BRANCH_FALLBACKS[0]


def default_remote_ref(root: Path) -> str:
    return f"{DEFAULT_REMOTE}/{default_branch_name(root)}"


def sync_fix_next(root: Path) -> str:
    branch = default_branch_name(root)
    # Two lines: PowerShell 5.1 rejects ``&&``.
    return (
        f"git fetch {DEFAULT_REMOTE} {branch}\n"
        f"git merge --ff-only {DEFAULT_REMOTE}/{branch}"
    )


def origin_main_revisions(root: Path) -> tuple[str, str]:
    """Return (HEAD, remote default-branch tip) for the primary checkout."""
    revisions = subprocess.run(  # nosec B603 - fixed Git query, no shell.
        [_git_executable(), "rev-parse", "HEAD", f"refs/remotes/{default_remote_ref(root)}"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    if len(revisions) != 2:
        ref = default_remote_ref(root)
        raise ValueError(
            f"primary checkout HEAD and {ref} could not both be resolved "
            f"(not synchronized with {ref}). fix-next: {sync_fix_next(root)}"
        )
    return revisions[0], revisions[1]


QUIET_ENVIRONMENT = {
    "TQDM_DISABLE": "1",
    "HF_HUB_DISABLE_PROGRESS_BARS": "1",
    "TRANSFORMERS_VERBOSITY": "error",
    "TOKENIZERS_PARALLELISM": "false",
}


def quiet_environment(environment: dict[str, str]) -> dict[str, str]:
    """#6179: retrieval output carries answers, not download progress bars."""
    return {**environment, **QUIET_ENVIRONMENT}


def desync_notice_applies(repo: Path) -> bool:
    """#6179: detached session worktrees never see the default-branch desync notice."""
    try:
        completed = subprocess.run(  # nosec B603 - fixed Git query, no shell.
            [_git_executable(), "symbolic-ref", "-q", "HEAD"],
            cwd=repo,
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return True
    # `symbolic-ref -q` exits 1 only for a detached HEAD; other failures keep the notice.
    return completed.returncode != 1


def origin_main_desync_message(head: str, origin_main: str, root: Path | None = None) -> str:
    """Name HEAD != the default-branch tip and print the fast-forward fix-next (#5591)."""
    root = root or Path.cwd()
    ref = default_remote_ref(root)
    return (
        f"primary checkout HEAD ({head}) != {ref} ({origin_main}) "
        f"(not synchronized with {ref}). fix-next: {sync_fix_next(root)}"
    )


def enforce_tool_origin_main_policy(project: Path, tool: str) -> None:
    """Hard-fail Memory tools when HEAD != the default branch; soft-warn advisory tools."""
    if not (project / "tools/repository-map/resolve_mempalace.py").is_file():
        return
    root = shared_project_root(project)
    head, origin_main = origin_main_revisions(root)
    if head == origin_main:
        return
    message = origin_main_desync_message(head, origin_main, root)
    retrieve = os.environ.get("CHAOS_ENGINE_RETRIEVE") == "1"
    if tool in MEMORY_ORIGIN_MAIN_TOOLS and not retrieve:
        raise ValueError(message)
    if (tool in ADVISORY_ORIGIN_MAIN_TOOLS or retrieve) and desync_notice_applies(project):
        print(f"warning: {message}", file=sys.stderr)


def load_host_controller(installed_root: Path):
    """Load the colocated state classifier without requiring a Python package."""
    path = runtime_module(installed_root, "hosts.py")
    if not path.is_file():
        raise ValueError("ChaosEngine host controller could not be loaded")
    return runpy.run_path(str(path), run_name="_chaos_engine_runtime_hosts")


def _load_stores(installed_root: Path):
    """Load the colocated store resolver, including a source tree beside tool.py."""
    import runpy as runpy_mod

    candidates = (
        runtime_module(installed_root, "stores.py"),
        runtime_module(Path(__file__).resolve().parent, "stores.py"),
    )
    for path in candidates:
        if path.is_file():
            return runpy_mod.run_path(str(path), run_name="_chaos_engine_stores")
    raise ValueError("ChaosEngine store resolver could not be loaded")


def bind_store_invocation(tool: str, invocation: list[str], project: Path, installed_root: Path) -> list[str]:
    """Pin MemPalace and Graphify invocations to the shared repository stores."""
    if tool not in {"mempalace", "mempalace-mcp", "graphify"} or len(invocation) < 2:
        return invocation
    stores = _load_stores(installed_root)
    if tool in {"mempalace", "mempalace-mcp"}:
        try:
            palace = stores["resolve_palace"](project)
        except RuntimeError as error:
            raise ValueError(str(error)) from error
        return [invocation[0], *stores["inject_mempalace_arguments"](invocation[1:], palace)]
    graph_json = stores["resolve_graph_out"](project) / "graph.json"
    return [invocation[0], *stores["inject_graphify_arguments"](invocation[1:], graph_json)]


def search_local_tools(query: str, limit: int = 5, root: Path | None = None) -> list[dict]:
    """Rank harness index, MCP names, and the level-1 catalog. Never more than ``limit``."""
    import json

    project = Path(root) if root is not None else Path(__file__).resolve().parent
    tokens = [token for token in re.findall(r"[a-z0-9]+", query.casefold()) if len(token) > 1]
    documents: list[dict] = []
    index = project / "harness-index.json"
    if index.is_file():
        try:
            payload = json.loads(index.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            payload = {}
        for entry in payload.get("entries") or []:
            if not isinstance(entry, dict):
                continue
            text = " ".join(
                str(entry.get(key) or "") for key in ("name", "description", "path", "kind", "family")
            )
            documents.append(
                {"name": entry.get("name"), "path": entry.get("path"), "source": "harness-index", "text": text}
            )
    catalog = project / "references" / "level-1-catalog.md"
    if not catalog.is_file():
        catalog = project / ".chaos-engine" / "references" / "level-1-catalog.md"
    if catalog.is_file():
        try:
            lines = catalog.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            lines = []
        for line in lines:
            stripped = line.strip()
            if stripped:
                documents.append(
                    {"name": stripped[:80], "path": "references/level-1-catalog.md", "source": "catalog", "text": stripped}
                )
    policy = runtime_module(project / "chaos-engine" if (project / "chaos-engine" / "runtime").is_dir() else project, "mcp_policy.py")
    if not policy.is_file():
        policy = project / "runtime" / "mcp_policy.py"
    if policy.is_file():
        try:
            namespace = runpy.run_path(str(policy), run_name="_chaos_engine_tool_search")
        except (OSError, RuntimeError, ValueError):
            namespace = {}
        table = namespace.get("EXPECTED_MCP_TOOL_NAMES") or {}
        if isinstance(table, dict):
            for server, names in table.items():
                documents.append({"name": str(server), "path": "runtime/mcp_policy.py", "source": "mcp", "text": str(server)})
                for name in names or []:
                    documents.append(
                        {"name": str(name), "path": "runtime/mcp_policy.py", "source": "mcp", "text": f"{server} {name}"}
                    )
    ranked = []
    for document in documents:
        folded = str(document["text"]).casefold()
        score = sum(folded.count(token) for token in tokens)
        if score <= 0:
            continue
        ranked.append((score, {key: value for key, value in document.items() if key != "text"}))
    ranked.sort(key=lambda item: (-item[0], str(item[1].get("name") or "")))
    return [row for _score, row in ranked[: max(0, int(limit))]]


def tools_command(installed_root: Path, arguments: list[str]) -> int:
    """`tool.py tools search <query> --limit N`."""
    import json

    if not arguments or arguments[0] != "search":
        print("usage: tool.py tools search <query> [--limit N]", file=sys.stderr)
        return 2
    limit = 5
    words: list[str] = []
    pending = arguments[1:]
    index = 0
    while index < len(pending):
        if pending[index] == "--limit" and index + 1 < len(pending):
            limit = int(pending[index + 1])
            index += 2
            continue
        words.append(pending[index])
        index += 1
    project = installed_root.resolve()
    if not (project / "harness-index.json").is_file():
        project = project.parent
    rows = search_local_tools(" ".join(words), limit=limit, root=project)
    print(json.dumps(rows[:limit]))
    return 0


def stores_command(installed_root: Path, arguments: list[str]) -> int:
    """Refresh, describe, or schedule the shared MemPalace, Graphify, and Memory stores."""
    stores = _load_stores(installed_root)
    project = installed_root.resolve().parent
    action = arguments[0] if arguments else ""
    if action in HELP_FLAGS or action == "":
        print(
            "usage: tool.py stores refresh [--if-stale]\n"
            "       Pulls origin/<default> when behind, then refreshes graphify, mempalace, and memory.\n"
            "       tool.py stores status\n"
            "       tool.py stores install-schedule\n",
            end="",
        )
        return 0 if action in HELP_FLAGS else 2
    if action == "status":
        fresh, message = stores["graph_freshness"](project)
        print(message)
        return 0 if fresh else 1
    if action == "install-schedule":
        print(stores["install_schedule"](project))
        return 0
    if action == "refresh":
        return int(stores["refresh"](project, if_stale="--if-stale" in arguments[1:]))
    if action == "refresh-registered":
        return int(stores["refresh_registered"]())
    if action == "coverage":
        import json

        print(json.dumps(stores["store_coverage"](project), separators=(",", ":")))
        return 0
    raise ValueError(f"unsupported stores command: {action}")


def mempalace_mcp_arguments(installed_root: Path, arguments: list[str]) -> list[str]:
    """Resolve the one owned palace and return its native MCP arguments."""
    project = installed_root.resolve().parent
    if arguments:
        raise ValueError(
            "MemPalace MCP does not accept host-supplied storage arguments"
        )
    try:
        palace = _load_stores(installed_root)["resolve_palace"](project)
    except RuntimeError as error:
        raise ValueError(str(error)) from error
    if not palace.is_absolute():
        raise ValueError("MemPalace MCP resolver returned a relative path")
    palace = palace.resolve()
    controller = load_host_controller(installed_root)
    state = controller["mempalace_directory_status"](palace)
    if state.get("status") != "healthy":
        raise ValueError(
            f"MemPalace runtime is {state.get('status', 'unknown')}: "
            f"{state.get('detail', 'operator action required')}"
        )
    return ["--palace", str(palace), "--backend", "sqlite_exact"]


def guard_mempalace_mcp(installed_root: Path, arguments: list[str]) -> None:
    """Compatibility wrapper for callers that only need validation."""
    mempalace_mcp_arguments(installed_root, arguments)


def resolve_command(
    installed_root: Path, tool: str, arguments: list[str] | None = None
) -> list[str]:
    if tool not in TOOLS:
        raise ValueError(f"unsupported ChaosEngine tool: {tool}")
    installed_project = installed_root.resolve().parent
    project = shared_project_root(installed_project)
    enforce_tool_origin_main_policy(installed_project, tool)
    path = runtime_module(installed_root, "dependencies.py")
    if not path.is_file():
        cli = python_cli()
        raise ValueError(
            "ChaosEngine dependency controller could not be loaded "
            f"(wiped or incomplete `.chaos-engine` runtime). fix-next: run the "
            f"ChaosEngine install one-liner from INSTALL.md, then "
            f"`{cli} .chaos-engine/install.py doctor --project .`"
        )
    controller = runpy.run_path(str(path), run_name="_chaos_engine_runtime_dependencies")
    return controller["active_dispatch"](project, tool, arguments or [])



def resolve_maven_tools_command(installed_root: Path) -> list[str]:
    """Resolve java + cached jar via hosts discover_maven_tools_runtime (#5782)."""
    controller = load_host_controller(installed_root)
    discover = controller.get("discover_maven_tools_runtime")
    if not callable(discover):
        raise ValueError("maven-tools-mcp runtime discovery is unavailable")
    runtime = discover()
    if runtime is None:
        raise ValueError(
            "maven-tools-mcp cache runtime is absent; install with "
            "`--with-maven-tools` or use docker mode"
        )
    java, jar = runtime
    # Same no-context7 profile as the publication probe, not docker.
    return [str(java), "-jar", str(jar), "--spring.profiles.active=no-context7"]


# In-process stdlib scripts: dod, usage, #6525 durable jobs, #6854 task ledger, #7325 pre-done.
PRODUCTION_RUNTIME = (
    "conformance.py",
    "context_rot.py",
    "deep_research.py",
    "draft_skill_pr.py",
    "external_reflection.py",
    "genai_spans.py",
    "insight_extract.py",
    "intent_converge.py",
    "issue_repository.py",
    "live_task.py",
    "meta_optimize.py",
    "moving_channel_pin.py",
    "profile_installs.py",
    "progress_log.py",
    "prompt_evolve.py",
    "sdlc_flows.py",
    "self_modify.py",
    "session_logs.py",
    "silent_verify.py",
    "trace_recorder.py",
    "windows_py_shim.py",
    "workflow_induce.py",
)


def load_production_runtime(installed_root: Path) -> tuple[str, ...]:
    """Import runtime modules shared by evals and product commands."""
    loaded: list[str] = []
    for name in PRODUCTION_RUNTIME:
        path = runtime_module(installed_root, name)
        if not path.is_file():
            raise FileNotFoundError(path)
        spec = importlib.util.spec_from_file_location(f"_ce_prod_{path.stem}", path)
        if spec is None or spec.loader is None:
            raise ImportError(name)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        loaded.append(name)
    return tuple(loaded)


SCRIPT_TOOLS = {
    "dod": "dod.py",
    "usage": "session_token_usage.py",
    "job": "jobs.py",
    "checkpoint": "task_ledger.py",
    "resume": "task_ledger.py",
    "check": "task_ledger.py",
    "loop": "loop_runner.py",
    "delete-check": "delete_guard.py",
    "backups-watch": "backups_watch.py",
    "pre-done": "pre_done_review.py",
    "plan": "plan_cli.py",
    "state": "state_bundle.py",
    "force-push-approve": "force_push_approve.py",
    "output-search": "tool_output_store.py",
    "output-resume": "tool_output_store.py",
    "output-stats": "tool_output_store.py",
    "output-purge": "tool_output_store.py",
    "ethics-check": "rules/ethics_check.py",
    "supply-chain": "supply_chain.py",
    "ce-version": "scripts/ci/ce_version.py",
    "routing": "model_routing.py",
    "prompt": "model_routing.py",
}


def script_tool(installed_root: Path, tool: str, arguments: list[str]) -> int:
    if tool in LOAD_STAMP_GATED and not load_stamp_fresh(installed_root):
        print(load_stamp_refusal(installed_root, tool), file=sys.stderr)
        return 2
    if tool == "checkpoint" and retrieve_owed(installed_root, arguments):
        print(retrieve_refusal(), file=sys.stderr)
        return 2
    relative = SCRIPT_TOOLS[tool]
    module_path = installed_root / relative if "/" in relative else runtime_module(installed_root, relative)
    module = runpy.run_path(str(module_path), run_name=f"_chaos_engine_{tool}")
    if tool == "usage":
        return int(module["main"](["usage", *arguments]))
    if tool in {"checkpoint", "resume", "check", "output-search", "output-resume", "output-stats", "output-purge"}:
        return int(module["main"](arguments, tool))
    if tool == "routing":
        return int(module["main_routing"](arguments, installed_root))
    if tool == "prompt":
        return int(module["main_prompt"](arguments, installed_root))
    return int(module["main"](arguments))


def upstream_issues_text(installed_root: Path) -> str:
    """Return the issue URL and safe gh commands for filing a harness bug."""
    _ir = runtime_module(installed_root, "issue_repository.py")
    if _ir.is_file():
        repo = runpy.run_path(str(_ir))["HARNESS_REPO"]
    else:
        repo = "ShaftHQ/chaosengine-harness"
    url = f"https://github.com/{repo}/issues"
    return (
        f"Issue tracker: {url}\n"
        "\n"
        "Safe POSIX command (runs outside consumer hook root):\n"
        '(cd "${TMPDIR:-/tmp}" && gh issue create --repo '
        f'{repo}'
        ' --title \'<short cause>\' --body-file /tmp/ce-issue.md)\n'
        "\n"
        "Safe Windows PowerShell command (runs outside consumer hook root):\n"
        f'Push-Location $env:TEMP; try {{ gh issue create --repo {repo} '
        "--title \'<short cause>\' --body-file \"$env:TEMP\\ce-issue.md\" }} finally {{ Pop-Location }}"
    ) + "\n"


def _dispatch_core(installed_root: Path, tool: str, arguments: list[str]) -> int | None:
    if tool in {"issues", "upstream-issues"}:
        usage = "usage: tool.py issues\n"
        if arguments and arguments[0] in {"--help", "-h"}:
            print(usage, end="")
            return 0
        if arguments:
            print(usage, file=sys.stderr)
            return 2
        print(upstream_issues_text(installed_root), end="")
        return 0
    if tool == "memory":
        handled = _memory_save_main(arguments)
        if handled is not None:
            return handled
    if tool == "entry":
        if arguments[:1] == ["--bot-paste"]:
            import runpy as _runpy

            module = _runpy.run_path(str(runtime_module(installed_root, "bot_paste.py")))
            return int(module["main"](arguments[1:]))
        try:
            stores = _load_stores(installed_root)
            spawn = stores.get("maybe_spawn_refresh")
            if callable(spawn):
                # An installed copy lives in <project>/.chaos-engine or chaos-engine.
                # A source checkout's tool.py is the project root itself.
                project = installed_root.resolve()
                if project.name in {".chaos-engine", "chaos-engine"}:
                    project = project.parent
                spawn(project)
        except (OSError, RuntimeError, ValueError, TypeError):
            pass
        full, project, request, tier, phrase, role = _entry_cli(arguments)
        project_path = Path(project) if project else None
        text = entry_output(
            installed_root,
            full=full,
            opt_out=phrase,
            request=request,
            project=project_path,
            tier=tier,
            record=project_path is not None,
            role=role,
        )
        overlay_project = project_path or (
            installed_root.parent if installed_root.name in {".chaos-engine", "chaos-engine"} else Path.cwd()
        )
        try:
            if not ((overlay_project / ".chaos-engine-user").is_dir() or (overlay_project / ".chaos-engine-state" / "user-overlay.json").is_file()):
                raise ImportError("no user overlay present")
            import runtime.user_overlay as user_overlay
            text += user_overlay.entry_lines(overlay_project)
        except (OSError, RuntimeError, ValueError, TypeError, ImportError):
            pass
        print(text, end="")
        return 0
    if tool == "env-memory":
        return env_memory_command(installed_root, arguments)
    if tool == "maintain":
        usage = "usage: tool.py maintain\n"
        if arguments and arguments[0] in HELP_FLAGS:
            print(usage, end="")
            return 0
        if arguments:
            print(usage, end="", file=sys.stderr)
            return 2
        return maintain(installed_root)
    if tool == "upgrade":
        return upgrade(installed_root, arguments)
    if tool == "tools":
        return tools_command(installed_root, arguments)
    if tool == "siblings":
        if not arguments:
            print("usage: tool.py siblings nightly-failure:<workflow>", file=sys.stderr)
            return 2
        mindset = runpy.run_path(str(runtime_module(installed_root, "harness_mindset.py")))
        signature = arguments[0]
        print(mindset["sibling_tracker_query"](signature))
        rows = mindset["sibling_trackers"](signature)
        if rows:
            import json

            print(json.dumps(rows, sort_keys=True))
        return 0
    if tool in SCRIPT_TOOLS:
        return script_tool(installed_root, tool, arguments)
    if tool == "verify-turn":
        module = runpy.run_path(str(runtime_module(installed_root, "verify_turn.py")))
        return int(module["main"](arguments))
    if tool == "stores":
        return stores_command(installed_root, arguments)
    if tool == "explore":
        path = runtime_module(installed_root, "explore.py")
        if not path.is_file():
            print("explore.py missing from installed core", file=sys.stderr)
            return 1
        module = runpy.run_path(str(path), run_name="_chaos_engine_explore")
        return int(module["main"](arguments))
    if tool == "lessons":
        path = runtime_module(installed_root, "org_lessons.py")
        if not path.is_file():
            print("org_lessons.py missing from installed core", file=sys.stderr)
            return 1
        module = runpy.run_path(str(path), run_name="_chaos_engine_org_lessons")
        return int(module["main"](arguments, project=shared_project_root(installed_root.resolve().parent)))
    if tool == "retrieve":
        path = runtime_module(installed_root, "retrieve.py")
        if not path.is_file():
            print("retrieve.py missing from installed core", file=sys.stderr)
            return 1
        # Re-exec as retrieve CLI (argv[0] style via runpy is awkward; call main).
        spec_mod = runpy.run_path(str(path), run_name="_chaos_engine_retrieve")
        return int(spec_mod["main"](arguments))
    if tool == "local-runtime":
        scripts_root = Path(__file__).resolve().parent / "skills" / "local-runtimes" / "scripts" / "local-openai-compat"
        subcmd = arguments[0] if arguments else ""
        usage = "usage: tool.py local-runtime verify [--base-url URL] [--model NAME]\n" \
                "       tool.py local-runtime budget [--context N] [--headroom PCT]\n"
        if subcmd in {"", "--help", "-h"}:
            print(usage, end="")
            return 0 if subcmd in {"--help", "-h"} else 2
        if subcmd == "verify":
            verify_path = scripts_root / "verify.py"
            if not verify_path.is_file():
                print("verify.py missing from local-openai-compat scripts", file=sys.stderr)
                return 1
            module = runpy.run_path(str(verify_path), run_name="_chaos_engine_local_runtime_verify")
            return int(module["main"](arguments[1:]))
        if subcmd == "budget":
            budget_path = scripts_root / "budget.py"
            if not budget_path.is_file():
                print("budget.py missing from local-openai-compat scripts", file=sys.stderr)
                return 1
            module = runpy.run_path(str(budget_path), run_name="_chaos_engine_local_runtime_budget")
            return int(module["main"](arguments[1:]))
        print(f"unknown local-runtime subcommand: {subcmd}", file=sys.stderr)
        return 2
    return None


def _dispatch_process(installed_root: Path, tool: str, arguments: list[str]) -> int:
    if tool == "mempalace-mcp":
        arguments = mempalace_mcp_arguments(installed_root, arguments)
    if tool == "maven-tools-mcp":
        command = resolve_maven_tools_command(installed_root)
        environment = quiet_environment(os.environ.copy())
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        return subprocess.call(  # nosec B603
            [*command, *arguments],
            env=environment,
            cwd=shared_project_root(installed_root.resolve().parent),
        )
    command = resolve_command(installed_root, tool, arguments)
    environment = quiet_environment(os.environ.copy())
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    invocation = (
        command
        if isinstance(command, list)
        else [str(command), *arguments]  # Compatibility for injected legacy tests.
    )
    project = shared_project_root(installed_root.resolve().parent)
    invocation = bind_store_invocation(tool, invocation, project, installed_root)
    if tool in _CAPTURE_STORES:
        completed = subprocess.run(  # nosec B603
            invocation,
            env=environment,
            cwd=project,
            capture_output=True,
            text=True,
            check=False,
        )
        text_out = completed.stdout
        if os.environ.get("CHAOS_ENGINE_RETRIEVE") == "1" and tool in {"graphify", "mempalace"}:
            mode = os.environ.get("CHAOS_ENGINE_TOKEN_BUDGET", "balanced").strip().casefold().replace("_", "-")
            cap = {"ultra-lean": 800, "lean": 800, "balanced": 1500, "default": 1500, "deep": 2500}.get(mode, 1500)
            raw = text_out.encode("utf-8")
            if len(raw) > cap:
                text_out = raw[:cap].decode("utf-8", errors="ignore")
        sys.stdout.write(text_out)
        sys.stderr.write(completed.stderr)
        if completed.returncode == 0:
            try:
                _record_store_output(
                    installed_root,
                    tool,
                    completed.stdout + "\n" + completed.stderr,
                )
            except (OSError, RuntimeError, ValueError):
                # The store text already printed. A ledger write must not hide it.
                pass
        return completed.returncode
    return subprocess.call(  # nosec B603
        invocation,
        env=environment,
        cwd=project,
    )


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: tool.py <tool|retrieve> [args...]", file=sys.stderr)
        print("try: tool.py --help", file=sys.stderr)
        return 2
    if sys.argv[1] in HELP_FLAGS:
        print(tool_help_text(), end="")
        return 0
    try:
        installed_root = Path(__file__).resolve().parent
        local = _dispatch_core(installed_root, sys.argv[1], sys.argv[2:])
        if local is not None:
            return local
        return _dispatch_process(installed_root, sys.argv[1], sys.argv[2:])
    except (OSError, RuntimeError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
