"""Status surface for the brain node. A later argv wire calls this main."""

from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None, *, home: Path | None = None) -> int:
    """Print ``off``, ``local``, ``remote``, or ``error``. No socket when unconfigured."""
    args = list(sys.argv[1:] if argv is None else argv)
    if args not in ([], ["status"]):
        print("usage: brain status", file=sys.stderr)
        return 2
    from runtime.stores import brain_status

    word = brain_status(home=home)
    return 1 if word == "error" else 0


if __name__ == "__main__":
    raise SystemExit(main())
