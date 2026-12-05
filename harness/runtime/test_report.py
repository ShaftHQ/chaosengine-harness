"""Print the executed-tests summary. Parsing stays in the recorder."""

from __future__ import annotations

import importlib.util
from pathlib import Path


def _recorder():
    path = Path(__file__).resolve().parents[1] / "hooks" / "test_run_recorder.py"
    spec = importlib.util.spec_from_file_location("ce_test_report_recorder", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main(arguments: list[str]) -> int:
    task = arguments[0] if arguments else "default"
    print(_recorder().render_session_report(task), end="")
    return 0
