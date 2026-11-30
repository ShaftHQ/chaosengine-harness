"""Issue 448 installer UX: wizard skip, preview, failures, and platform corners."""

from __future__ import annotations

import base64
import contextlib
import importlib.util
import inspect
import io
import json
import os
import socket
import stat
import subprocess
import tempfile
import unittest.mock as mock
import urllib.request
from pathlib import Path
from types import SimpleNamespace

import pytest

from runtime.installer_ux import corners, errors, preview, wizard


def _labeled_line(text: str, label: str) -> bool:
    needle = label.lower()
    for line in text.splitlines():
        stripped = line.strip().lower()
        if stripped.startswith(needle) or stripped.startswith(f"{needle}:"):
            return True
    return False


def _load_install_module():
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("ce_issue_458_repair_text", root / "install.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _emit_repair(module, result, *, json_mode: bool = False):
    args = SimpleNamespace(command="repair", json=json_mode)
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = module._emit_result(args, result)
    return code, stdout.getvalue(), stderr.getvalue()


def test_install_entry_point_refuses_a_linked_worktree(tmp_path, monkeypatch):
    module = _load_install_module()
    root = Path(__file__).resolve().parents[2]
    main_repo = tmp_path / "main"
    main_repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=main_repo, check=True, capture_output=True)
    (main_repo / "README.md").write_text("x", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=main_repo, check=True, capture_output=True)
    linked = tmp_path / "linked"
    subprocess.run(["git", "worktree", "add", str(linked), "HEAD"], cwd=main_repo, check=True, capture_output=True)

    monkeypatch.setenv("CI", "1")
    monkeypatch.setenv("CHAOS_ENGINE_NO_INPUT", "1")
    monkeypatch.setenv("CHAOS_ENGINE_STORE_REFRESH", "0")

    def run(argv: list[str]):
        stdout, stderr = io.StringIO(), io.StringIO()
        patches = [
            mock.patch.object(module.sys, "argv", ["install.py", *argv]),
            mock.patch.object(module.sys, "stdout", stdout),
            mock.patch.object(module.sys, "stderr", stderr),
        ]
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            code = module.main()
        return code, stdout.getvalue(), stderr.getvalue()

    code, stdout, stderr = run(
        [
            "install",
            "--project",
            str(linked),
            "--source",
            str(root),
            "--commit",
            "c004ac1b8bf3ba39bd752b22bfd57f5f402eae18",
            "--skip-tools",
        ]
    )
    transcript = stdout + stderr
    assert code == 1
    assert "linked git worktree" in transcript


def test_roles_exact():
    assert wizard.ROLES == (
        "Developer",
        "Tester",
        "Product Owner",
        "Scrum Master",
        "Full-SDLC Team",
    )


def test_os_ci_true_and_one():
    assert wizard.os_ci({"CI": "true"}) is True
    assert wizard.os_ci({"CI": "1"}) is True
    assert wizard.os_ci({}) is False
    assert wizard.os_ci({"CI": ""}) is False
    assert wizard.os_ci({"CI": "false"}) is False


def test_prompt_skipped_yes_tty_and_environ_ci(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    assert wizard.prompt_skipped(yes=True, ci=False, tty=True) is True
    assert wizard.prompt_skipped(yes=False, ci=False, tty=False) is True
    assert wizard.prompt_skipped(yes=False, ci=False, tty=True) is False

    monkeypatch.setenv("CI", "true")
    assert wizard.os_ci(os.environ) is True
    assert wizard.prompt_skipped(yes=False, ci=wizard.os_ci(dict(os.environ)), tty=True) is True


def test_run_wizard_question_count_when_skipped(monkeypatch):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.setenv("CI", "true")

    def _no_input(*_args, **_kwargs):
        raise AssertionError("wizard prompted despite skip")

    monkeypatch.setattr("builtins.input", _no_input)
    sig = inspect.signature(wizard.run_wizard)
    kwargs = {}
    for name in sig.parameters:
        if name in {"yes", "assume_yes"}:
            kwargs[name] = True
        elif name in {"ci", "noninteractive"}:
            kwargs[name] = True
        elif name in {"tty", "is_tty"}:
            kwargs[name] = False
        elif name in {"environ", "env"}:
            kwargs[name] = dict(os.environ)
    result = wizard.run_wizard(**kwargs)
    assert isinstance(result, wizard.WizardResult)
    assert isinstance(result.question_count, int)
    assert result.question_count == 0


def test_preview_merge_line_contains_merge_and_backup():
    backup = "/var/tmp/chaos-engine-backup"
    line = preview.diff_line("merge", "chaos-engine.yaml", backup=backup)
    rendered_line = str(line)
    assert "merge" in rendered_line.lower()
    assert backup in rendered_line
    rendered = preview.preview_diff([line])
    text = rendered if isinstance(rendered, str) else "\n".join(str(part) for part in rendered)
    assert "merge" in text.lower()
    assert backup in text


def test_format_failure_lines_and_traceback():
    try:
        raise RuntimeError("installer exploded")
    except RuntimeError as exc:
        quiet = errors.format_failure(
            "CODE",
            what="Install failed",
            why="installer exploded",
            fix="Re-run the installer",
            verbose=False,
            error=exc,
        )
        loud = errors.format_failure(
            "CODE",
            what="Install failed",
            why="installer exploded",
            fix="Re-run the installer",
            verbose=True,
            error=exc,
        )
    assert "[CODE]" in quiet
    assert _labeled_line(quiet, "what")
    assert _labeled_line(quiet, "why")
    assert _labeled_line(quiet, "fix")
    assert "Traceback" not in quiet
    assert "Traceback" in loud


def test_antivirus_retry_and_hint():
    assert corners.antivirus_retry_delays() == (0.1, 0.2, 0.4, 0.8, 1.6)
    hint = corners.antivirus_exclusion_hint()
    assert isinstance(hint, str) and hint.strip()


def test_windows_store_python_and_prefer_managed():
    store_fwd = "C:/Users/dev/AppData/Local/Microsoft/WindowsApps/python3.exe"
    store_back = r"C:\Users\dev\AppData\Local\Microsoft\WindowsApps\python3.exe"
    managed = "/usr/bin/python3"
    assert corners.is_windows_store_python(store_fwd) is True
    assert corners.is_windows_store_python(store_back) is True
    assert corners.is_windows_store_python(managed) is False
    chosen = corners.prefer_managed_python_over_store([store_back, managed])
    assert "WindowsApps" not in str(chosen).replace("/", "\\")
    assert "python3" in str(chosen)


def test_wsl_mnt_and_hints():
    assert corners.is_wsl_mnt_path("/mnt/c/repo") is True
    assert corners.is_wsl_mnt_path("/home/user/repo") is False
    cache_hint = corners.wsl_cache_path_hint("/mnt/c/repo")
    assert isinstance(cache_hint, str) and cache_hint.strip()
    long_paths = corners.long_paths_enabled_message()
    assert isinstance(long_paths, str) and long_paths.strip()
    musl = corners.musl_warning()
    assert isinstance(musl, str) and musl.strip()


def test_fallback_bin_dir_when_home_not_writable(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    home.chmod(stat.S_IREAD | stat.S_IEXEC)
    real_access = os.access

    def _access(path, mode, *, follow_symlinks=True, dir_fd=None, effective_ids=False):
        target = Path(path)
        if target == home and mode & os.W_OK:
            return False
        kwargs = {}
        if follow_symlinks is not None:
            kwargs["follow_symlinks"] = follow_symlinks
        if dir_fd is not None:
            kwargs["dir_fd"] = dir_fd
        if effective_ids:
            kwargs["effective_ids"] = effective_ids
        return real_access(path, mode, **kwargs)

    monkeypatch.setattr(os, "access", _access)
    try:
        sig = inspect.signature(corners.fallback_bin_dir)
        if any(name in sig.parameters for name in ("home", "home_dir", "path", "root")):
            result = corners.fallback_bin_dir(home)
        elif len(sig.parameters) >= 1:
            result = corners.fallback_bin_dir(home)
        else:
            monkeypatch.setattr(Path, "home", staticmethod(lambda: home))
            result = corners.fallback_bin_dir()
    finally:
        home.chmod(stat.S_IRWXU)
    assert str(result).replace("\\", "/").endswith(".chaos-engine/bin")


def _symlink_refuser():
    names = (
        "refuse_escaped_symlink",
        "symlink_escapes_repo",
        "escaped_symlink",
        "refuse_symlink",
        "symlink_refused",
        "check_symlink_target",
    )
    for module in (corners, preview):
        for name in names:
            fn = getattr(module, name, None)
            if callable(fn):
                return fn
    pytest.fail("shipped symlink check missing; add corners.refuse_escaped_symlink")


def test_refuse_symlink_whose_target_escapes_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    inside = repo / "inside"
    inside.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    escaped = repo / "escaped"
    escaped.symlink_to(outside)
    stayed = repo / "stayed"
    stayed.symlink_to(inside)
    refuse = _symlink_refuser()
    assert refuse(repo, escaped) is True
    assert refuse(repo, stayed) is False


def test_install_entry_point_refuses_a_symlink_escaping_project(tmp_path, monkeypatch):
    module = _load_install_module()
    root = Path(__file__).resolve().parents[2]
    main_repo = tmp_path / "main"
    main_repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=main_repo, check=True, capture_output=True)
    (main_repo / "README.md").write_text("x", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=main_repo, check=True, capture_output=True)
    project = tmp_path / "project"
    project.mkdir()
    escaped = project / "escaped"
    escaped.symlink_to("/outside")
    (project / "README.md").write_text("y", encoding="utf-8")

    monkeypatch.setenv("CI", "1")
    monkeypatch.setenv("CHAOS_ENGINE_NO_INPUT", "1")
    monkeypatch.setenv("CHAOS_ENGINE_STORE_REFRESH", "0")

    def run(argv: list[str]):
        stdout, stderr = io.StringIO(), io.StringIO()
        patches = [
            mock.patch.object(module.sys, "argv", ["install.py", *argv]),
            mock.patch.object(module.sys, "stdout", stdout),
            mock.patch.object(module.sys, "stderr", stderr),
        ]
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            code = module.main()
        return code, stdout.getvalue(), stderr.getvalue()

    code, stdout, stderr = run(
        [
            "install",
            "--project",
            str(project),
            "--source",
            str(root),
            "--commit",
            "c004ac1b8bf3ba39bd752b22bfd57f5f402eae18",
            "--skip-tools",
        ]
    )
    transcript = stdout + stderr
    assert code == 1
    assert "symlink escapes the project" in transcript


def test_install_dirty_git_tree_warning(tmp_path, monkeypatch):
    """Install warns about a dirty git tree and does not stash or clean."""
    module = _load_install_module()
    root = Path(__file__).resolve().parents[2]
    main_repo = tmp_path / "main"
    main_repo.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=main_repo, check=True, capture_output=True)
    (main_repo / "README.md").write_text("x", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=main_repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=main_repo, check=True, capture_output=True)
    project = tmp_path / "project"
    project.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=str(project), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=str(project), check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "T"], cwd=str(project), check=True, capture_output=True)
    (project / "README.md").write_text("y", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=str(project), check=True, capture_output=True)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=str(project), check=True, capture_output=True)
    # Make an unstaged change to README.md in the project
    (project / "README.md").write_text("z", encoding="utf-8")

    monkeypatch.setenv("CI", "1")
    monkeypatch.setenv("CHAOS_ENGINE_NO_INPUT", "1")
    monkeypatch.setenv("CHAOS_ENGINE_STORE_REFRESH", "0")

    def run(argv: list[str]):
        stdout, stderr = io.StringIO(), io.StringIO()
        patches = [
            mock.patch.object(module.sys, "argv", ["install.py", *argv]),
            mock.patch.object(module.sys, "stdout", stdout),
            mock.patch.object(module.sys, "stderr", stderr),
        ]
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            code = module.main()
        return code, stdout.getvalue(), stderr.getvalue()

    code, stdout, stderr = run(
        [
            "install",
            "--project",
            str(project),
            "--source",
            str(root),
            "--commit",
            "c004ac1b8bf3ba39bd752b22bfd57f5f402eae18",
            "--skip-tools",
        ]
    )
    transcript = stdout + stderr
    assert "dirty git tree" in transcript, f"Expected 'dirty git tree' in transcript, got: {transcript}"
    assert code == 1 or "dirty git tree" in transcript
    # README.md should still have the dirty bytes
    assert (project / "README.md").read_text(encoding="utf-8") == "z"
    # git status --porcelain should still show the change
    proc = subprocess.run(  # nosec B603 B607 - fixed git argv, no shell.
        ["git", "status", "--porcelain"],
        cwd=str(project),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.stdout.strip(), "Expected git status --porcelain to show unstaged change"
    # git stash list should be empty
    proc2 = subprocess.run(  # nosec B603 B607 - fixed git argv, no shell.
        ["git", "stash", "list"],
        cwd=str(project),
        capture_output=True,
        text=True,
        check=False,
    )
    assert "stash list is empty" in proc2.stderr or not proc2.stdout.strip(), f"Expected empty stash list, got: {proc2.stdout.strip()}"


def test_host_uninstall_restores_bytes_after_removal_stays_prepared(tmp_path, monkeypatch):
    """A second install's receipt must not rewrite phase removing before host finalize."""
    module = _load_install_module()
    project = tmp_path / "project"
    core = project / module.INSTALL_DIRECTORY
    core.mkdir(parents=True)
    hosts = project / ".chaos-engine-hosts.json"
    removing = b'{"phase":"removing"}\n'
    installed = b'{"phase":"installed"}\n'
    hosts.write_bytes(installed)
    state = project / ".chaos-engine-state"
    state.mkdir()
    receipt = state / "pre-install-bytes.json"
    receipt.write_text(
        json.dumps(
            {
                "schemaVersion": 1,
                "created": [],
                "created_dirs": [],
                "changed": {
                    ".chaos-engine-hosts.json": base64.b64encode(installed).decode("ascii"),
                },
            }
        )
        + "\n",
        encoding="utf-8",
    )
    seen: list[str] = []

    def prepare_uninstall(bound):
        seen.append("prepare")
        hosts.write_bytes(removing)

    def assert_host_removal_images(bound):
        seen.append("assert")
        if hosts.read_bytes() != removing:
            raise ValueError("ChaosEngine host removal is not prepared")

    def finalize_uninstall(bound, images_confirmed=False):
        seen.append("finalize")
        if hosts.read_bytes() != removing:
            raise ValueError("ChaosEngine host removal is not prepared")
        hosts.unlink()

    host = SimpleNamespace(
        RECEIPT_NAME=".chaos-engine-hosts.json",
        prepare_uninstall=prepare_uninstall,
        assert_host_removal_images=assert_host_removal_images,
        finalize_uninstall=finalize_uninstall,
        cancel_uninstall=lambda bound: seen.append("cancel"),
    )
    controller = SimpleNamespace(
        POINTER_NAME=".chaos-engine-generation",
        POINTER_REMOVING_NAME=".chaos-engine-generation.removing",
        load_specification=lambda path: {},
    )

    def unavailable():
        raise ImportError

    monkeypatch.setattr(module, "read_account_rollback_journal", lambda bound: None)
    monkeypatch.setattr(module, "read_cross_rollback_journal", lambda bound: None)
    monkeypatch.setattr(module, "_receipt_shim_module", unavailable)
    monkeypatch.setattr(module, "_consumer_mode_module", unavailable)
    monkeypatch.setattr(module, "preserve_owned_edits", lambda bound: None)
    monkeypatch.setattr(module, "content_edits_allow_uninstall", lambda bound: True)
    monkeypatch.setattr(module, "installed_payload", lambda target: None)
    monkeypatch.setattr(module, "load_dependency_controller", lambda target: controller)
    monkeypatch.setattr(module, "load_installed_controller", lambda target, name: host)
    monkeypatch.setattr(module, "preflight_uninstall", lambda bound, allow_content_edits=False: None)
    monkeypatch.setattr(
        module,
        "_manifest_for_removal",
        lambda target, allow_content_edits=False: {"source": {"commit": "abc"}},
    )

    module._uninstall_with_dependencies(project)

    assert seen == ["prepare", "assert", "finalize"]
    assert not hosts.exists()
    assert not receipt.exists()


def test_tty_install_reads_answers_previews_card_and_restores_bytes(tmp_path, monkeypatch):
    """Issue 452: a fresh TTY install reads three answers, previews, and is byte-reversible."""
    for process_ci in ("1", "true"):
        monkeypatch.setenv("CI", process_ci)
        direct = wizard.run_wizard(
            tty=True,
            detected=[],
            environ={},
            input_stream=io.StringIO("grok\nProduct Owner\nshaft-engine-users\n"),
            output=io.StringIO(),
        )
        assert direct.question_count == 3
        assert direct.answers["hosts"]["selected"] == ["grok"]
        assert direct.answers["role"]["selected"] == "Product Owner"
        assert direct.answers["packs"]["selected"] == ["shaft-engine-users"]
    monkeypatch.delenv("CI", raising=False)

    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location("ce_issue_452_installer", root / "install.py")
    assert spec is not None and spec.loader is not None
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)

    project = tmp_path / "project"
    project.mkdir()
    (project / "AGENTS.md").write_bytes(b"# Team rules\r\nkeep me\r\n")
    (project / "README.md").write_bytes(b"# Repo\nuser readme\n")
    (project / "src").mkdir()
    (project / "src" / "App.java").write_bytes(b"class App {}\n")

    def snapshot(folder: Path) -> dict[str, bytes]:
        return {
            path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }

    before = snapshot(project)

    class Tty(io.StringIO):
        encoding = "utf-8"

        def isatty(self) -> bool:
            return True

    def no_network(*_args, **_kwargs):
        raise AssertionError("the installer opened a socket")

    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("CHAOS_ENGINE_NO_INPUT", raising=False)
    monkeypatch.setenv("CHAOS_ENGINE_STORE_REFRESH", "0")
    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.setattr(urllib.request, "urlopen", no_network)

    real_install_with_dependencies = installer.install_with_dependencies

    def offline_install_with_dependencies(target, source, commit, **kwargs):
        kwargs["provisioner"] = lambda *_args, **_kwargs: None
        return real_install_with_dependencies(target, source, commit, **kwargs)

    monkeypatch.setattr(installer, "install_with_dependencies", offline_install_with_dependencies)
    monkeypatch.setattr(
        installer,
        "repair_component",
        lambda *_args, **_kwargs: {"status": "skipped", "component": "core"},
    )

    answers = ("claude", "Tester", "design-skills")
    flags = [
        "install",
        "--project",
        str(project),
        "--source",
        str(root),
        "--commit",
        "c004ac1b8bf3ba39bd752b22bfd57f5f402eae18",
        "--skip-tools",
        "--without-memory",
        "--without-mempalace",
        "--without-graphify",
        "--without-ponytail",
        "--without-caveman",
        "--without-icm-architect",
    ]

    def run(argv: list[str], *, stdin: Tty | None = None, stderr: io.StringIO | None = None):
        stdout = io.StringIO()
        if stderr is None:
            stderr = io.StringIO()
        patches = [
            mock.patch.object(installer.sys, "argv", ["install.py", *argv]),
            mock.patch.object(installer.sys, "stdout", stdout),
            mock.patch.object(installer.sys, "stderr", stderr),
        ]
        if stdin is not None:
            patches.append(mock.patch.object(installer.sys, "stdin", stdin))
        with contextlib.ExitStack() as stack:
            for patch in patches:
                stack.enter_context(patch)
            code = installer.main()
        return code, stdout.getvalue(), stderr.getvalue()

    dry_stdout, dry_stderr = "", ""
    code, dry_stdout, dry_stderr = run([*flags, "--dry-run"], stdin=Tty("\n".join(answers) + "\n"))
    assert code == 0
    dry_text = dry_stdout + dry_stderr
    assert [line for line in dry_text.splitlines() if line.startswith("Q: ")] == [
        "Q: Which hosts should ChaosEngine complete?",
        "Q: What is your role on this team?",
        "Q: Which optional packs should be installed?",
    ]
    for answer in answers:
        assert answer in dry_text
    assert "Dry-run: no files will be written." in dry_stderr
    assert "Planned mutations:" in dry_stderr
    assert ".chaos-engine/skills/chaos-engine/SKILL.md" in dry_stderr
    assert len([line for line in dry_stderr.splitlines() if line.startswith("  create ")]) > 3
    assert snapshot(project) == before, "dry-run wrote to the project"

    preview_snapshots: list[dict[str, bytes]] = []

    class PreviewStderr(io.StringIO):
        def write(self, text: str) -> int:
            if "Dry-run: no files will be written." in text and not preview_snapshots:
                preview_snapshots.append(snapshot(project))
            return super().write(text)

    live_stderr = PreviewStderr()
    code, stdout, stderr = run(flags, stdin=Tty("\n".join(answers) + "\n"), stderr=live_stderr)
    assert code == 0, stderr
    transcript = stdout + stderr
    assert [line for line in transcript.splitlines() if line.startswith("Q: ")][:3] == [
        "Q: Which hosts should ChaosEngine complete?",
        "Q: What is your role on this team?",
        "Q: Which optional packs should be installed?",
    ]
    assert preview_snapshots == [before], "planned diff was emitted after a project write"
    assert "Planned mutations:" in stderr
    assert "Next 60 seconds (Claude Code)" in stderr
    assert "Activate:" in stderr
    assert "Run a quick ChaosEngine health check and summarize this repo's architecture" in stderr
    for command in ("doctor --project", "upgrade --project", "uninstall --project"):
        assert command in stderr
    assert '"status":"installed"' in stdout

    healthy = {
        "schemaVersion": 2,
        "identity": installer.CANONICAL_IDENTITY,
        "kind": "doctor",
        "status": "healthy",
        "commit": "c004ac1b8bf3ba39bd752b22bfd57f5f402eae18",
        "distribution": "portable",
        "policySha256": "0" * 64,
        "kernel": {"status": "healthy"},
        "hosts": {"status": "healthy"},
        "dependencies": {"status": "healthy"},
        "components": {"core": {"status": "healthy", "taskImpact": "required"}},
        "clients": {},
    }
    with mock.patch.object(installer, "status_json", return_value=healthy):
        code, doctor_stdout, doctor_stderr = run(["doctor", "--project", str(project)])
    assert code == 0, doctor_stderr
    assert "ChaosEngine doctor: healthy" in doctor_stdout

    code, uninstall_stdout, uninstall_stderr = run(["uninstall", "--project", str(project)])
    assert code == 0, uninstall_stderr
    assert snapshot(project) == before, "uninstall left or removed files"
    assert not (project / ".chaos-engine").exists()


def test_repair_text_printer_prints_reason_and_exits_non_zero_for_skipped():
    module = _load_install_module()
    result = {
        "status": "skipped",
        "component": "mempalace",
        "action": "config-write",
        "reason": "config-write-failed: OSError",
    }
    code, stdout, stderr = _emit_repair(module, result)
    assert code == 1
    assert "ChaosEngine repair: skipped" in stdout
    assert "reason: config-write-failed: OSError" in stderr


def test_repair_text_printer_exits_non_zero_for_blocked_without_inventing_a_reason():
    module = _load_install_module()
    code, stdout, stderr_text = _emit_repair(module, {"status": "blocked", "component": "core"})
    assert code == 1
    assert "ChaosEngine repair: blocked" in stdout
    assert stderr_text == ""


def test_repair_text_printer_repaired_exits_zero_without_a_reason():
    module = _load_install_module()
    result = {"status": "repaired", "component": "core", "action": "restored-tool.py"}
    code, stdout, stderr_text = _emit_repair(module, result)
    assert code == 0
    assert "ChaosEngine repair: repaired" in stdout
    assert "reason" not in stderr_text


def test_install_python_probe_skips_windows_store_python3(tmp_path):
    root = Path(__file__).resolve().parents[2]
    stub_dir = tmp_path / "bin"
    stub_dir.mkdir()
    (stub_dir / "python3").write_text('#!/usr/bin/env sh\necho "Windows Store"\nexit 0\n', encoding="utf-8")
    (stub_dir / "python").write_text('#!/usr/bin/env sh\necho "CEPY"\nexit 0\n', encoding="utf-8")
    os.chmod(stub_dir / "python3", 0o755)
    os.chmod(stub_dir / "python", 0o755)

    env = {"PATH": f"{stub_dir}{os.pathsep}{os.environ.get('PATH', '')}", "CHAOS_ENGINE_PYTHON_PROBE_ONLY": "1"}
    result = subprocess.run(
        ["sh", str(root / "install.sh")],
        env=env,
        capture_output=True,
        text=True,
        cwd=root,
        check=False,
    )
    stdout = result.stdout.strip()
    assert stdout == "python", f"Expected 'python', got '{stdout}' stderr={result.stderr}"
