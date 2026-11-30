# Token tactics card

On demand; every bot and host. Measured waste first: polling, CI round trips, long reports.

- Register: Caveman and Ponytail ultra for bot-to-bot messages (agent messages,
  handoffs, delegate briefs and reports) and internal thinking or notes, keeping
  the full reasoning. Humans get short plain full sentences under Caveman content
  rules (no filler, preamble or narration; each fact once), not telegraphic style.
- Retrieve once before broad search, then scope `rg` to hits. Callers and
  symbols use Graphify `explain`, `affected`, or `path`. Decisions and history
  use MemPalace default search. Gotchas use Memory `query` then `inspect`.
  Do not use `retrieve --mode impact` or MemPalace `--query-task code` for callers.
  Bots: `tool.py checkpoint` refuses a work step until a retrieve is recorded since entry.
- Open bodies from the [harness map](../references/harness-map.md) only when a line matches.
- Script first; one search; read ≤ 80-line excerpts; filter logs to the verdict.
- Delegate large reads; their content stays in the delegate's context.
- Compact or summarize at task boundaries, then rerun `tool.py entry --full`.
- Stable prefix first (cards never carry timestamps) so prompt caches hit.
