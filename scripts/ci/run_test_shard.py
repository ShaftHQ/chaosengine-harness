#!/usr/bin/env python3
"""Weighted LPT test sharding: ``--shard I --total N`` runs pytest on shard I.

Stdlib only. Weight is file size plus a subprocess-call surcharge, so
monolithic files land on different shards. ``--verify-partition`` checks
the partition is exact (complete, disjoint) and exits 0.
"""

from __future__ import annotations

import argparse
import subprocess  # nosec B404 - fixed pytest argv, no shell.
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXTRA_TESTS = Path("harness/skills/local-agency/scripts/tests")
QUARANTINE = Path("tests/scripts/quarantine.txt")


def quarantine_files(root: Path) -> set[Path]:
    """Whole-file ``quarantine.txt`` entries. Same set ``collect_ignore`` drops.

    Node ids (``::``) stay collectable so conftest can skip those tests.
    """
    path = root / QUARANTINE
    if not path.is_file():
        return set()
    skipped: set[Path] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        entry = line.split("#", 1)[0].strip()
        if entry and "::" not in entry:
            skipped.add((root / entry).resolve())
    return skipped


def discover_files(root: Path = ROOT) -> list[Path]:
    """Test files under ``tests/`` plus local-agency tests, minus quarantine files."""
    ignored = quarantine_files(root)
    found: set[Path] = set()
    for base in (root / "tests", root / EXTRA_TESTS):
        if base.is_dir():
            found.update(
                path for path in base.rglob("test_*.py") if path.resolve() not in ignored
            )
    return sorted(found)


def file_weight(path: Path) -> int:
    """Size plus subprocess surcharge; heavier files are slower shards."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        size = path.stat().st_size
    except OSError:
        return 0
    return size + 2048 * text.count("subprocess")


def partition(files: list[Path], total: int) -> list[list[Path]]:
    """Greedy LPT bin-packing: heaviest first onto the lightest shard."""
    if total < 1:
        raise ValueError("total must be >= 1")
    shards: list[list[Path]] = [[] for _ in range(total)]
    loads = [0] * total
    weights = {p: file_weight(p) for p in files}
    for path in sorted(files, key=lambda p: (-weights[p], p.as_posix())):
        index = min(range(total), key=lambda i: (loads[i], i))
        shards[index].append(path)
        loads[index] += weights[path]
    return shards


def shard_files(root: Path, shard: int, total: int) -> list[Path]:
    """Files for 1-based ``shard`` of ``total`` under ``root``."""
    if not 1 <= shard <= total:
        raise ValueError(f"shard {shard} out of range 1..{total}")
    return partition(discover_files(root), total)[shard - 1]


def verify_partition(root: Path, total: int) -> list[str]:
    """Return problem lines; empty means an exact, disjoint partition."""
    files = discover_files(root)
    shards = partition(files, total)
    problems: list[str] = []
    seen: set[Path] = set()
    for index, shard in enumerate(shards, start=1):
        weight = sum(file_weight(p) for p in shard)
        print(f"shard {index}/{total}: {len(shard)} files weight={weight}")
        for path in shard:
            if path in seen:
                problems.append(f"duplicate file in partition: {path}")
            seen.add(path)
    for path in files:
        if path not in seen:
            problems.append(f"file missing from partition: {path}")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", type=int, help="1-based shard index to run")
    parser.add_argument("--total", type=int, default=4)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--verify-partition", action="store_true")
    parser.add_argument("--list", action="store_true", help="print shard files, do not run")
    parser.add_argument("--extra", nargs="*", default=[], help="extra pytest args")
    args = parser.parse_args(argv)
    if args.verify_partition:
        problems = verify_partition(args.root, args.total)
        for problem in problems:
            print(problem)
        return 1 if problems else 0
    if args.shard is None and not args.list:
        parser.error("--shard is required unless --verify-partition is given")
    shard = args.shard or 1
    files = shard_files(args.root, shard, args.total)
    if args.list:
        print("\n".join(p.as_posix() for p in files))
        return 0
    if not files:
        print(f"shard {shard}/{args.total}: no files")
        return 0
    argv = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
            "-n", "auto", "--dist", "worksteal", *args.extra,
            *[p.as_posix() for p in files]]
    return subprocess.run(argv, cwd=args.root, check=False).returncode  # nosec B603


if __name__ == "__main__":
    raise SystemExit(main())
