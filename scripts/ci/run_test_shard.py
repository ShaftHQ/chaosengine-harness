#!/usr/bin/env python3
"""Weighted LPT test sharding: ``--shard I --total N`` runs pytest on shard I.

Stdlib only. Weight is file size plus a subprocess-call surcharge, so
monolithic files land on different shards. ``--verify-partition`` checks
the partition is exact (complete, disjoint) and exits 0.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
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
    """Size plus process/fixture surcharge so heavy suites spread evenly across shards."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
        size = path.stat().st_size
    except OSError:
        return 0
    return (
        size
        + 2048 * text.count("subprocess")
        + 1024 * text.count("_play(")
        + 512 * text.count("TemporaryDirectory")
        + 512 * text.count("parametrize")
    )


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


def verify_no_stranded_tests(root: Path, total: int) -> list[str]:
    ignored = quarantine_files(root)
    all_tests = {p.resolve() for base in (root / "tests", root / EXTRA_TESTS) if base.is_dir() for p in base.rglob("test_*.py")}
    shards = partition(discover_files(root), total)
    covered = {p.resolve() for s in shards for p in s}
    problems = [f"stranded test file outside all shards and quarantine: {p}" for p in sorted(all_tests - covered - ignored)]
    problems.extend(verify_partition(root, total))
    if not problems:
        print(f"zero stranded tests: {len(covered)} sharded across {total} shard(s), {len(ignored)} whole-file quarantined")
    return problems


def _pytest_cmd(files: list[Path], extra: list[str]) -> list[str]:
    argv = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    if importlib.util.find_spec("xdist") is not None:
        argv.extend(["-n", "auto", "--dist", "worksteal"])
    argv.extend([*extra, *[p.as_posix() for p in files]])
    return argv


def affected_shards(root: Path, changed_paths: list[str], total: int = 6) -> dict[int, list[Path]]:
    """Map changed hook/runtime/installer/test paths onto affected 1-based shard indices."""
    files = discover_files(root)
    shards = partition(files, total)
    normalized = [p.replace("\\", "/").strip().removeprefix("./") for p in changed_paths if p and p.strip()]
    if not normalized:
        return {}
    tokens: set[str] = set()
    direct_tests: set[Path] = set()
    for rel in normalized:
        p = Path(rel)
        if rel.startswith("tests/") and p.name.startswith("test_") and p.suffix == ".py":
            direct_tests.add((root / rel).resolve())
        elif rel.startswith(("harness/hooks/", "harness/runtime/", "installer/", "scripts/ci/")):
            stem = p.stem
            if stem and stem not in {"__init__", "00", "01", "02", "03", "04", "05", "06", "07", "08"}:
                tokens.add(stem)
            if p.parent.name in {"guard_parts", "kernel_parts", "stores_parts", "install_parts", "bootstrap_parts"}:
                tokens.add(p.parent.name.removesuffix("_parts"))
    token_re = re.compile(r"\b(?:" + "|".join(re.escape(t) for t in sorted(tokens)) + r")\b") if tokens else None
    matched: dict[int, list[Path]] = {}
    for idx, shard_paths in enumerate(shards, start=1):
        hits: list[Path] = []
        for test_path in shard_paths:
            resolved = test_path.resolve()
            if resolved in direct_tests:
                hits.append(test_path)
                continue
            if token_re is not None:
                try:
                    text = test_path.read_text(encoding="utf-8", errors="ignore")
                except OSError:
                    continue
                if token_re.search(test_path.name) or token_re.search(text):
                    hits.append(test_path)
        if hits:
            matched[idx] = hits
    return matched


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shard", type=int, help="1-based shard index to run (omit to run all shards 1..total)")
    parser.add_argument("--total", type=int, default=6)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--verify-partition", action="store_true")
    parser.add_argument("--verify-no-stranded-tests", action="store_true")
    parser.add_argument("--list", action="store_true", help="print shard files, do not run")
    parser.add_argument("--affected", nargs="*", default=None, help="list or run only shards affected by changed paths")
    parser.add_argument("--extra", nargs="*", default=[], help="extra pytest args")
    args = parser.parse_args(argv)
    if args.verify_no_stranded_tests:
        problems = verify_no_stranded_tests(args.root, args.total)
        for problem in problems:
            print(problem)
        return 1 if problems else 0
    if args.verify_partition:
        problems = verify_partition(args.root, args.total)
        for problem in problems:
            print(problem)
        return 1 if problems else 0
    if args.affected is not None:
        shards_map = affected_shards(args.root, list(args.affected), total=args.total)
        if args.list:
            for s, paths in sorted(shards_map.items()):
                print(f"shard {s}/{args.total}: {', '.join(p.relative_to(args.root).as_posix() for p in paths)}")
            return 0
        for s in sorted(shards_map):
            files = shard_files(args.root, s, args.total)
            print(f"running affected shard {s}/{args.total} ({len(files)} files)")
            rc = subprocess.run(_pytest_cmd(files, args.extra), cwd=args.root, check=False).returncode  # nosec B603
            if rc != 0:
                return rc
        return 0
    if args.shard is None and not args.list:
        for s in range(1, args.total + 1):
            files = shard_files(args.root, s, args.total)
            if not files:
                continue
            print(f"shard {s}/{args.total}: running {len(files)} file(s)")
            rc = subprocess.run(_pytest_cmd(files, args.extra), cwd=args.root, check=False).returncode  # nosec B603
            if rc != 0:
                return rc
        return 0
    shard = args.shard or 1
    files = shard_files(args.root, shard, args.total)
    if args.list:
        print("\n".join(p.as_posix() for p in files))
        return 0
    if not files:
        print(f"shard {shard}/{args.total}: no files")
        return 0
    return subprocess.run(_pytest_cmd(files, args.extra), cwd=args.root, check=False).returncode  # nosec B603


if __name__ == "__main__":
    raise SystemExit(main())
