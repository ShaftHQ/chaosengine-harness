#!/usr/bin/env python3
"""job-search calls the shared abstraction scanner for this skill only."""

import importlib.util
from pathlib import Path

_SHARED = Path(__file__).resolve().parents[2] / "scripts" / "check_abstraction.py"
_spec = importlib.util.spec_from_file_location("job_search_check_abstraction", _SHARED)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
raise SystemExit(_module.main(Path(__file__).resolve().parents[1]))
