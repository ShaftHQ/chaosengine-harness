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

- Measure bare spawn cost (`floor_ms`) separately from imports and I/O.
- Keep hot CLI/hook entrypoints stdlib-only with lazy imports rather than eager multi-shard loaders.
- For repeated per-tool hooks, use a persistent per-session worker (`hook_daemon.py` over `AF_UNIX` / authenticated `127.0.0.1`) with `mtime` invalidation, idle auto-exit (`IDLE_S = 300.0`), and fail-open direct fallback.
- Fall back to local lexical search (BM25) over `harness-index.json` and `wiki/*.md` before failing on optional vector/graph stores.
- **Multi-signal progress over fixed wall clocks:** track descendant CPU + stdio + DB/WAL/artifact byte/mtime growth rather than parent-only CPU or fixed cutoffs.
- Replace per-item subprocess loops with batched in-process checks or short-lived caches.

## 3. Common Bottleneck Checklist

- **N+1 I/O & queries:** batch lookups, use prepared/indexed queries, avoid per-item subprocess spawns.
- **Unbounded buffers:** stream large logs/diffs/JSONL files line-by-line rather than `read_text()` into RAM.
- **Startup bloat:** defer regex pre-compilation or rarely used schema loads until first matching branch.

## 4. Regression Guard

Record baseline `p50`/`p95` and memory/artifact caps alongside CI benchmarks; fail or warn only on statistically stable regressions (N >= 10-30 samples, relative to platform `floor_ms`).
