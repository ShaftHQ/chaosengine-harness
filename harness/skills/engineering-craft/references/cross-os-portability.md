# Cross-OS Portability & Minimal-Env Resilience

Load when writing filesystem, subprocess, shell, path, hook, installer, or CLI code that must work identically on Linux/WSL2, macOS (Intel & Apple Silicon), and Windows 10/11 (PowerShell 5.1/7 & `cmd.exe`).

## 1. Minimal-Env Home, Path & Launcher Rules

- **Never assume `Path.home()` succeeds:** stripped CI containers or Windows service accounts missing `HOME`/`USERPROFILE` raise `RuntimeError`. Route through one central helper: override env -> `Path.home()` -> `HOME`/`USERPROFILE` -> `HOMEDRIVE+HOMEPATH` -> temp/cwd fallback (respecting strict callers that want explicit fallback).
- **Portable process liveness & tree termination:** never use raw `os.kill(pid, 0)` or `SIGTERM` on Windows; share `proc_utils.pid_alive()` (Win32 `ctypes` `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` + `GetExitCodeProcess == 259` vs POSIX zombie-aware `/proc/<pid>/stat`) and `proc_utils.terminate_process()` (`taskkill /T /F` vs process-group `SIGTERM` -> `SIGKILL`).
- **Explicit UTF-8 & temp-root safety:** specify `encoding="utf-8"` on every `.read_text()`/`.write_text()` call, use `tempfile.gettempdir()` instead of `TEMP="."` or hardcoded `"/tmp"`, filter `Microsoft\WindowsApps` stubs, and fall back to `${XDG_CACHE_HOME:-$HOME/.cache}` when `/tmp` is mounted `noexec`.
- **Never hardcode `/` or bare `python3`:** use `pathlib.Path`, `sys.executable` for re-spawning Python, and explicit macOS Apple Silicon `/opt/homebrew/bin` / `/usr/local/bin` fallback when `PATH` is minimal.
- **Guard `subprocess.run` on missing executables:** catch `(FileNotFoundError, OSError)` (including `[WinError 2]` on Windows) and return clear diagnostic status rather than crashing callers.

## 2. Windows Shell, NTFS & Line-Ending Trap Avoidance

| Surface | Failure Mode | Portable Pattern |
| --- | --- | --- |
| Quoting & spaces | Unquoted paths with spaces (`C:\Program Files\...`) split in `cmd`/PS | Pass argv list (`shell=False`); never concatenate shell strings |
| NTFS file locks | Atomic rename fails briefly while AV/indexer holds file (`WinError 5/32`) | Retry transient sharing locks with short backoff before failing |
| Symlinks vs junctions | Windows non-admin `os.symlink` fails without Developer Mode | Use junctions or atomic directory swaps/copies cleanly on `nt` |
| Line endings (`CRLF`) | `.gitattributes` / `core.autocrlf=true` injects `\r` into `.sh` / YAML | Enforce LF in `.gitattributes` for shell scripts; normalize `\r\n` on reads |
| Case sensitivity | Linux is case-sensitive; Windows & default macOS APFS are case-insensitive | Normalize case comparisons intentionally; never rely on `Foo` vs `foo` |

## 3. Mandatory Sibling Scan

Whenever touching a hook, wrapper, installer, or CLI entrypoint: inspect every sibling script (`.sh`, `.ps1`, `.js`, `.py`) and verify path separators, quoting, env overrides, and exit codes across all 3 OSes.
