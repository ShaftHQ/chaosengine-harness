"""User-scope lifecycle. Epic #644 stage 5.4."""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest.mock as mock
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_HARNESS = ROOT / "harness"
if str(_HARNESS) not in sys.path:
    sys.path.insert(0, str(_HARNESS))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from runtime.repo_layout import installer_entry, runtime_root  # noqa: E402
from runtime.user_layer import (  # noqa: E402
    CURSOR_EVENTS,
    LIFECYCLE,
    _is_ce_user_command,
    install_user_layer,
)
from tests.scripts.test_chaos_engine_bootstrap import load as load_bootstrap  # noqa: E402

COMMIT_A = "a" * 40
COMMIT_B = "b" * 40
COMMIT_C = "c" * 40
PROJECT_COMMIT = "1" * 40
FOREIGN = "./my-custom-hook.sh"
STALE = "/opt/chaos-engine/launch.py claude PreToolUse"
READ_PROBE = json.dumps(
    {
        "hook_event_name": "PreToolUse",
        "tool_name": "Read",
        "tool_input": {"file_path": "README.md"},
    }
)
SESSION_PROBE = json.dumps(
    {
        "session_id": "sess-1",
        "hook_event_name": "PreToolUse",
        "tool_name": "Read",
        "tool_input": {"file_path": "README.md"},
    }
)
_STAGES = (
    "Resolve source",
    "Download source",
    "Install core",
    "Activate clients",
    "Verify installation",
)
_CLEAR = (
    "CI",
    "CE_HOOK_TRACE",
    "CHAOS_ENGINE_MODE",
    "CHAOS_ENGINE_SCOPE",
    "CHAOS_ENGINE_VERSION",
    "CHAOS_ENGINE_BRANCH",
    "CHAOS_ENGINE_REPOSITORY",
    "CHAOS_ENGINE_DRY_RUN",
    "CHAOS_ENGINE_NO_INPUT",
    "CHAOS_ENGINE_SKIP_TOOLS",
    "CHAOS_ENGINE_CONSUMER",
    "CHAOS_ENGINE_HOST",
    "CHAOS_ENGINE_JSON",
    "CHAOS_ENGINE_QUIET",
    "CHAOS_ENGINE_USER_HOSTS",
    "CHAOS_ENGINE_HOOK_LAYER",
    "CHAOS_ENGINE_USER_PAYLOAD",
    "CHAOS_ENGINE_OFFLINE",
)


def _load(name: str, path: Path):
    import importlib.util

    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def bootstrap():
    return load_bootstrap()


@pytest.fixture(scope="module")
def installer():
    return _load("ce_user_scope_lifecycle_install", installer_entry(ROOT, "install.py"))


@pytest.fixture(scope="module")
def hosts():
    return _load("ce_user_scope_lifecycle_hosts", runtime_root(ROOT) / "hosts.py")


@pytest.fixture(scope="module")
def clean_source(tmp_path_factory):
    """Tracked tree only. ``entities.json`` in the worktree must not be packaged."""
    dest = tmp_path_factory.mktemp("clean-source")
    listed = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z"])
    for raw in listed.split(b"\0"):
        if not raw or raw == b"entities.json" or raw.endswith(b"/entities.json"):
            continue
        rel = raw.decode()
        src = ROOT / rel
        if not src.is_file():
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
    assert not (dest / "entities.json").exists()
    assert (dest / "harness" / "skills" / "chaos-engine" / "SKILL.md").is_file()
    return dest


class _Cell:
    def __init__(self, root: Path):
        self.root = root
        self.project = root / "project"
        self.home = root / "home"
        self.data = root / "data"
        self.config = root / "config"
        self.state = root / "state"
        self.cache = root / "cache"
        self.project.mkdir()
        self.home.mkdir()
        self.data.mkdir()

    def overlay(self) -> dict[str, str]:
        return {
            "CHAOS_ENGINE_USER_HOME": str(self.home),
            "CHAOS_ENGINE_USER_DIR": str(self.data),
            "CHAOS_ENGINE_CONFIG_HOME": str(self.config),
            "CHAOS_ENGINE_STATE_DIR": str(self.state),
            "CHAOS_ENGINE_CACHE_DIR": str(self.cache),
            "CODEX_HOME": str(self.home / ".codex"),
            "COPILOT_HOME": str(self.home / ".copilot"),
            "GROK_HOME": str(self.home / ".grok"),
            "CHAOS_ENGINE_OFFLINE": "1",
        }


@contextlib.contextmanager
def _isolated(bootstrap, cell: _Cell):
    overlay = cell.overlay()
    signals = [name for name, _host in bootstrap.IMPLICIT_CLIENT_SIGNALS]
    saved = {key: os.environ.get(key) for key in set(overlay) | set(_CLEAR) | set(signals)}
    try:
        for key in saved:
            if key not in overlay:
                os.environ.pop(key, None)
        os.environ.update(overlay)
        yield overlay
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def _download(source: Path):
    def download(*_args, **_kwargs):
        download.last_root_layout = False
        download.last_actions = []
        return source

    return download


def _run(bootstrap, argv: list[str], *, commit: str, source: Path, verify_error: BaseException | None = None):
    stdout = io.StringIO()
    stderr = io.StringIO()
    patches = [
        mock.patch.object(bootstrap, "resolve_latest", return_value=(commit, "main")),
        mock.patch.object(bootstrap, "download_source", _download(source)),
        mock.patch.object(bootstrap, "_prepare_shaft_addons", return_value=None),
        mock.patch.object(bootstrap.sys, "argv", ["bootstrap.py", *argv]),
        mock.patch.object(bootstrap.sys, "stdout", stdout),
        mock.patch.object(bootstrap.sys, "stderr", stderr),
    ]
    if verify_error is not None:
        patches.append(
            mock.patch.object(bootstrap, "_verify_user_scope_install", side_effect=verify_error)
        )
    with contextlib.ExitStack() as stack:
        for patch in patches:
            stack.enter_context(patch)
        code = bootstrap.main()
    return code, stdout.getvalue(), stderr.getvalue()


def _json_result(stdout: str) -> dict:
    text = stdout.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        for line in reversed(text.splitlines()):
            if line.startswith("{"):
                return json.loads(line)
        raise


def _shim(data: Path) -> Path:
    name = "chaosengine-harness.cmd" if os.name == "nt" else "chaosengine-harness"
    return data / "bin" / name


def _child_env(env: dict[str, str]) -> dict[str, str]:
    child = dict(env)
    for key in ("CE_HOOK_TRACE", "CHAOS_ENGINE_HOOK_LAYER", "CHAOS_ENGINE_USER_PAYLOAD"):
        child.pop(key, None)
    return child


def _probe(launch: Path, cwd: Path, env: dict[str, str], payload: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(launch), "claude", "PreToolUse", "--layer", "user"],
        input=payload,
        text=True,
        capture_output=True,
        cwd=cwd,
        env=_child_env(env),
        check=False,
        timeout=60,
    )


def _help(shim: Path, cwd: Path, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    if os.name == "nt":
        argv = ["cmd", "/d", "/c", "call", str(shim), "--help"]
    else:
        argv = [str(shim), "--help"]
    return subprocess.run(
        argv,
        cwd=cwd,
        env=_child_env(env),
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )


def _snapshot(root: Path) -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            continue
        rel = path.relative_to(root).as_posix()
        if path.is_file():
            stat = path.stat()
            snap[rel] = (stat.st_mtime_ns, stat.st_size)
        elif path.is_dir():
            snap[rel] = (-1, -1)
    return snap


def _assert_unchanged(before: dict[str, tuple[int, int]], after: dict[str, tuple[int, int]]) -> None:
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(key for key in before.keys() & after.keys() if before[key] != after[key])
    assert not added and not removed and not changed, {
        "added": added[:30],
        "removed": removed[:30],
        "changed": changed[:30],
    }


def _ce_count(node: object) -> int:
    if isinstance(node, dict):
        command = node.get("command")
        count = 1 if isinstance(command, str) and _is_ce_user_command(command) else 0
        return count + sum(_ce_count(value) for value in node.values())
    if isinstance(node, list):
        return sum(_ce_count(item) for item in node)
    return 0


def _assert_one_ce_per_event(document: dict, events: tuple[str, ...] | list[str]) -> None:
    hooks = document["hooks"]
    for event in events:
        assert _ce_count(hooks[event]) == 1, (event, hooks[event])


def _hook_file(path: Path, body: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")


def test_fresh_user_scope_pipeline_completes_and_verifies(bootstrap, tmp_path: Path) -> None:
    cell = _Cell(tmp_path)
    argv = [
        "--project",
        str(cell.project),
        "--repository",
        "Example/Project",
        "--scope",
        "user",
        "--skip-tools",
        "--json",
    ]
    with _isolated(bootstrap, cell) as env:
        code, stdout, stderr = _run(bootstrap, argv, commit=COMMIT_A, source=ROOT)
    assert code == 0, stderr
    result = _json_result(stdout)
    assert result["status"] == "installed"
    assert result["scope"] == "user"
    assert list(cell.project.iterdir()) == []
    receipt = cell.data / "user-receipt.json"
    launch = cell.data / "current" / "launch.py"
    shim = _shim(cell.data)
    payload_install = cell.data / "payload" / COMMIT_A / "install.py"
    assert receipt.is_file()
    assert launch.is_file()
    assert shim.is_file()
    assert payload_install.is_file()
    assert json.loads(receipt.read_text(encoding="utf-8"))["scope"] == "user"
    trace = json.loads((cell.state / "install-trace.json").read_text(encoding="utf-8"))
    rendered = json.dumps(trace.get("trace"))
    for stage in _STAGES:
        assert stage in rendered, stage
    probed = _probe(launch, cell.project, env, READ_PROBE)
    assert probed.returncode == 0, probed.stderr + probed.stdout
    assert "Traceback" not in probed.stderr
    helped = _help(shim, cell.project, env)
    assert helped.returncode == 0, helped.stderr + helped.stdout
    assert "Traceback" not in (helped.stderr + helped.stdout)
    assert list(cell.project.iterdir()) == []
    assert (cell.home / ".claude" / "settings.json").is_file()
    rules = cell.home / ".grok" / "rules" / "chaos-engine-user.md"
    assert rules.is_file()
    assert rules.stat().st_size > 0


def test_user_scope_upgrade_replaces_hooks_cleans_legacy_and_prunes_payloads(bootstrap, tmp_path: Path) -> None:
    cell = _Cell(tmp_path)
    legacy_group = {"hooks": [{"type": "command", "command": STALE}], "matcher": "*"}
    foreign = {"command": FOREIGN}
    _hook_file(
        cell.home / ".claude" / "settings.json",
        {"hooks": {"PreToolUse": [legacy_group, foreign]}},
    )
    _hook_file(
        cell.home / ".codex" / "hooks.json",
        {"hooks": {"PreToolUse": [legacy_group, foreign]}},
    )
    _hook_file(
        cell.home / ".cursor" / "hooks.json",
        {"version": 1, "hooks": {"preToolUse": [{"command": STALE}, foreign]}},
    )
    _hook_file(
        cell.home / ".grok" / "hooks" / "chaos-engine-user.json",
        {"hooks": {"PreToolUse": [legacy_group]}},
    )
    legacy_plugin = cell.home / ".config" / "opencode" / "plugins" / "chaos-engine-user.js"
    legacy_plugin.parent.mkdir(parents=True, exist_ok=True)
    legacy_plugin.write_text("legacy\n", encoding="utf-8")
    selected = ("claude", "codex", "cursor", "grok", "opencode")
    with _isolated(bootstrap, cell) as env:
        for commit in (COMMIT_A, COMMIT_B, COMMIT_C):
            result = install_user_layer(
                home=cell.home,
                project=cell.project,
                source=ROOT,
                commit=commit,
                hosts=selected,
                hooks=True,
            )
            assert result["status"] == "installed"
        helped = _help(_shim(cell.data), cell.project, env)
    assert helped.returncode == 0, helped.stderr + helped.stdout
    assert (cell.data / "payload" / COMMIT_C / "packs" / "java" / "installer.py").is_file()
    claude = json.loads((cell.home / ".claude" / "settings.json").read_text(encoding="utf-8"))
    codex = json.loads((cell.home / ".codex" / "hooks.json").read_text(encoding="utf-8"))
    cursor = json.loads((cell.home / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
    grok = json.loads((cell.home / ".grok" / "hooks" / "chaos-engine-user.json").read_text(encoding="utf-8"))
    _assert_one_ce_per_event(claude, LIFECYCLE)
    _assert_one_ce_per_event(codex, LIFECYCLE)
    _assert_one_ce_per_event(cursor, list(dict.fromkeys(CURSOR_EVENTS.values())))
    _assert_one_ce_per_event(grok, LIFECYCLE)
    for document in (claude, codex, cursor):
        assert FOREIGN in json.dumps(document)
        assert STALE not in json.dumps(document)
    assert STALE not in json.dumps(grok)
    assert not legacy_plugin.exists()
    plugin = cell.home / ".config" / "opencode" / "plugins" / "chaos-engine-user" / "index.js"
    assert plugin.is_file()
    names = {path.name for path in (cell.data / "payload").iterdir() if path.is_dir()}
    assert names == {COMMIT_B, COMMIT_C}
    assert json.loads((cell.data / "user-receipt.json").read_text(encoding="utf-8"))["commit"] == COMMIT_C
    assert list(cell.project.iterdir()) == []


def _arm_project_hooks(project: Path) -> None:
    settings = project / ".claude" / "settings.json"
    if not settings.exists():
        _hook_file(settings, {"hooks": {}})
    layer = project / ".chaos-engine-state" / "sessions" / "sess-1.layer"
    layer.parent.mkdir(parents=True, exist_ok=True)
    layer.write_text("project\n", encoding="utf-8")


def test_user_scope_coexistence_inside_project_scoped_repo(
    bootstrap, installer, clean_source: Path, tmp_path: Path
) -> None:
    cell = _Cell(tmp_path)
    installer.install(cell.project, clean_source, PROJECT_COMMIT)
    assert (cell.project / ".chaos-engine" / "install.py").is_file()
    assert (cell.project / ".chaos-engine" / "hooks" / "launch.py").is_file()
    _arm_project_hooks(cell.project)
    before = _snapshot(cell.project)
    argv = [
        "--project",
        str(cell.project),
        "--repository",
        "Example/Project",
        "--scope",
        "user",
        "--skip-tools",
        "--json",
    ]
    with _isolated(bootstrap, cell) as env:
        code, stdout, stderr = _run(bootstrap, argv, commit=COMMIT_B, source=clean_source)
    assert code == 0, stderr
    result = _json_result(stdout)
    assert result["status"] == "installed"
    assert result["scope"] == "user"
    assert result["coexistence"] == "project-wins"
    _assert_unchanged(before, _snapshot(cell.project))
    launch = cell.data / "current" / "launch.py"
    probed = _probe(launch, cell.project, env, SESSION_PROBE)
    assert probed.returncode == 0, probed.stderr + probed.stdout
    lines = [line for line in probed.stdout.splitlines() if line.strip()]
    assert len(lines) <= 1
    if lines:
        assert json.loads(lines[0]) == {}
    assert "Traceback" not in probed.stderr


def test_migrate_to_user_verifies_user_first_then_uninstalls_project(
    bootstrap, installer, hosts, clean_source: Path, tmp_path: Path
) -> None:
    cell = _Cell(tmp_path)
    installer.install(cell.project, clean_source, PROJECT_COMMIT)
    hosts.install(cell.project, core_commit=PROJECT_COMMIT)
    assert (cell.project / ".chaos-engine").is_dir()
    assert (cell.project / ".chaos-engine-hosts.json").is_file()
    custom = cell.project / ".chaos-engine-user" / "custom.md"
    custom.parent.mkdir(parents=True, exist_ok=True)
    custom.write_text("keep-me\n", encoding="utf-8")
    argv = [
        "--project",
        str(cell.project),
        "--repository",
        "Example/Project",
        "--migrate-to-user",
        "--skip-tools",
        "--yes",
        "--json",
    ]
    with _isolated(bootstrap, cell):
        failed, _stdout, stderr = _run(
            bootstrap,
            argv,
            commit=COMMIT_A,
            source=clean_source,
            verify_error=RuntimeError("verify failed"),
        )
    assert failed != 0, stderr
    assert "verify failed" in stderr
    assert (cell.project / ".chaos-engine").is_dir()
    assert (cell.project / ".chaos-engine-hosts.json").is_file()
    assert custom.read_text(encoding="utf-8") == "keep-me\n"
    with _isolated(bootstrap, cell):
        code, stdout, stderr = _run(bootstrap, argv, commit=COMMIT_B, source=clean_source)
    assert code == 0, stderr
    result = _json_result(stdout)
    assert result["status"] == "installed"
    assert result["scope"] == "user"
    assert result.get("migratedFromProject") is True
    assert (cell.data / "user-receipt.json").is_file()
    assert (cell.data / "current" / "launch.py").is_file()
    assert not (cell.project / ".chaos-engine").exists()
    assert not (cell.project / ".chaos-engine-hosts.json").exists()
    assert custom.read_text(encoding="utf-8") == "keep-me\n"
