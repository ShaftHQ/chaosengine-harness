# Performance Profiling, Cold-Start & Memory Budgeting

Load before optimizing latency, startup time, throughput, or memory footprint—or when enforcing automated performance regression budgets.

## 1. Measure First (Never Guess Hotspots)

Baseline **median (p50)**, **tail (p95 / p99)**, **interpreter/VM floor**, and **peak RSS/allocations** across multiple warmed/cold runs before changing a line of code:

| Stack | CPU / Wall Profiler | Memory / Allocation Tool |
| --- | --- | --- |
| Python | `python3 -X importtime`, `cProfile`, `py-spy`, `scalene` | `tracemalloc`, `memray` |
| Java / JVM | JDK Flight Recorder (`jfr`), `async-profiler` | JFR allocation events, Eclipse MAT |
| Node / TS | `node --cpu-prof`, `--prof`, `0x` flamegraphs | `--heap-prof`, Chrome DevTools heap snapshot |
| Go | `pprof` CPU & trace (`go test -bench -cpuprofile`) | `pprof -alloc_space`, `GODEBUG=gctrace=1` |
| Rust | `cargo flamegraph`, `perf`, `criterion` | `dhat`, `heaptrack` |

## 2. Cold-Start, Daemonization & Fallback Discipline

- Measure bare runtime spawn cost (`floor_ms`) separately from module import and I/O cost.
- Keep hot CLI/hook entrypoints dependency-free (stdlib only, lazy capability imports over eager multi-shard `eval()` loaders).
- For repeated per-tool hook invocations, use a persistent per-session worker (`hook_daemon.py` via `AF_UNIX` / authenticated `127.0.0.1` loopback) with `mtime` cache invalidation, bounded idle auto-exit (`IDLE_S = 300.0`), and fail-open direct fallback.
- Provide zero-dependency local lexical (BM25) fallback over `harness-index.json` + local `wiki/*.md` before failing on optional external vector/graph stores.
- **Multi-signal forward progress over fixed wall clocks:** measure long-running local jobs via composite progress (descendant process-tree CPU + stdio + target DB/WAL/artifact byte and mtime growth) rather than parent-shim-only CPU ticks or arbitrary wall-clock cutoffs.
- Replace repeated subprocess calls inside loops with batched in-process checks or short-lived cached indexes.

## 3. Common Bottleneck Checklist

- **N+1 I/O & queries:** batch lookups, use prepared/indexed queries, avoid per-item subprocess spawns.
- **Unbounded buffers:** stream large logs/diffs/JSONL files line-by-line rather than `read_text()` into RAM.
- **Startup bloat:** defer regex pre-compilation or rarely used schema loads until first matching branch.

## 4. Regression Guard

Record baseline `p50`/`p95` and memory/artifact caps alongside CI benchmarks; fail or warn only on statistically stable regressions (N >= 10-30 samples, relative to platform `floor_ms`).
