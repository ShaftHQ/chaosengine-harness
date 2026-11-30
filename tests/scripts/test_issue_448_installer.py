"""Issue 448 installer UX: wizard skip, preview, failures, and platform corners."""

from __future__ import annotations

import inspect
import os
import stat
from pathlib import Path

import pytest

from runtime.installer_ux import corners, errors, preview, wizard


def _labeled_line(text: str, label: str) -> bool:
    needle = label.lower()
    for line in text.splitlines():
        stripped = line.strip().lower()
        if stripped.startswith(needle) or stripped.startswith(f"{needle}:"):
            return True
    return False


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
