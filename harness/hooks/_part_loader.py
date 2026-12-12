"""Load ordered sibling part files as modules without a compile/exec shim."""

from __future__ import annotations

import importlib._bootstrap as _bootstrap
import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

_MISSING = object()
_TRACE_FLAGS = frozenset({"0", "1", "true", "false", "yes", "no", "on", "off"})
_MTIME_CACHE: dict[str, tuple[Path, int, int, ModuleType]] = {}


def _redact_trace(text: str) -> str:
    single = " ".join(str(text).splitlines()).replace("\t", " ")
    try:
        home = str(Path.home())
    except (OSError, RuntimeError):
        home = ""
    if home and home != "~":
        single = single.replace(home, "~")
    return single[:180]


def trace_load_error(module_name: str, path: Path | str, exc: BaseException) -> None:
    """Append one redacted single-line diagnostic when CE_HOOK_TRACE is a file path."""
    trace_path = os.environ.get("CE_HOOK_TRACE", "").strip()
    if not trace_path or trace_path.casefold() in _TRACE_FLAGS:
        return
    display = _redact_trace(str(path))
    msg = _redact_trace(str(exc))
    line = f"load_error\t{module_name}\t{display}\t{os.getpid()}\t{type(exc).__name__}\t{msg}\n"
    try:
        with open(trace_path, "a", encoding="utf-8") as handle:
            handle.write(line)
    except OSError:
        return


def load_module(
    module_name: str,
    path: Path | str,
    *,
    cache: bool = False,
    check_mtime: bool = False,
    cache_key: str | None = None,
) -> ModuleType:
    """Load ``path`` into ``module_name`` with sys.modules registration and rollback."""
    resolved = Path(path).resolve()
    key = cache_key or module_name
    mtime_ns = -1
    file_size = -1
    if cache:
        if check_mtime:
            try:
                st = resolved.stat()
                mtime_ns = st.st_mtime_ns
                file_size = st.st_size
            except OSError as exc:
                trace_load_error(module_name, resolved, exc)
                raise
            hit = _MTIME_CACHE.get(key)
            if (
                hit is not None
                and hit[0] == resolved
                and hit[1] == mtime_ns
                and hit[2] == file_size
                and sys.modules.get(module_name) is hit[3]
            ):
                return hit[3]
        else:
            cached = sys.modules.get(module_name)
            cached_file = getattr(cached, "__file__", None) if cached is not None else None
            if cached is not None and cached_file is not None:
                try:
                    if Path(cached_file).resolve() == resolved:
                        return cached
                except OSError:
                    pass
    spec = importlib.util.spec_from_file_location(module_name, resolved)
    if spec is None or spec.loader is None:
        err = ImportError(f"cannot load {resolved}")
        trace_load_error(module_name, resolved, err)
        raise err
    module = importlib.util.module_from_spec(spec)
    prior = sys.modules.get(spec.name, _MISSING)
    sys.modules[spec.name] = module
    prev_dont_write = sys.dont_write_bytecode
    if check_mtime:
        sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    except BaseException as exc:
        if prior is _MISSING:
            sys.modules.pop(spec.name, None)
        else:
            sys.modules[spec.name] = prior  # type: ignore[assignment]
        if isinstance(exc, Exception):
            trace_load_error(spec.name, resolved, exc)
        raise
    finally:
        sys.dont_write_bytecode = prev_dont_write
    if cache and check_mtime:
        _MTIME_CACHE[key] = (resolved, mtime_ns, file_size, module)
    return module


def load_optional(
    module_name: str,
    path: Path | str,
    *,
    cache: bool = True,
    check_mtime: bool = False,
    cache_key: str | None = None,
) -> ModuleType | None:
    """Return loaded module or ``None`` if missing/failing (traced when CE_HOOK_TRACE is set)."""
    target = Path(path)
    if not target.is_file():
        return None
    try:
        return load_module(module_name, target, cache=cache, check_mtime=check_mtime, cache_key=cache_key)
    except Exception:
        return None


def load_cached(module_name: str, path: Path | str) -> ModuleType:
    """Return the module for ``path``, compiling it once per process."""
    return load_module(module_name, path, cache=True)


class _PartLoader(importlib.machinery.SourceFileLoader):
    def __init__(self, name: str, path: str, parent_name: str, parent_file: str) -> None:
        super().__init__(name, path)
        self._parent_name = parent_name
        self._parent_file = parent_file

    def exec_module(self, module):  # noqa: A003 - importlib API name
        code_name = module.__name__
        if code_name == "__main__":
            module.__name__ = self.name
            code_name = self.name
        code = self.get_code(code_name)
        module.__name__ = self._parent_name
        module.__file__ = self._parent_file
        _bootstrap._call_with_frames_removed(eval, code, module.__dict__)


def load_parts(parent: dict, directory: Path, module_name: str) -> None:
    """Run each part in the parent globals so later parts see earlier names."""
    for part in sorted(path for path in directory.glob("*.py") if path.name != "__init__.py"):
        name = f"{module_name}_{part.stem}"
        loader = importlib.machinery.SourceFileLoader(name, str(part))
        code = loader.get_code(name)
        _bootstrap._call_with_frames_removed(eval, code, parent)
