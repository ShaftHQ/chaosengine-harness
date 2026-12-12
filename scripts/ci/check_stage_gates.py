#!/usr/bin/env python3
"""CI and pre-push: validate every tracked *.stage-gates.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "harness" / "runtime"))
import stage_gates  # noqa: E402


def main(argv=None):
    return stage_gates.main(["scan"])


if __name__ == "__main__":
    sys.exit(main())
