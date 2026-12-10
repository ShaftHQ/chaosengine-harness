# Prompt-Cache Preservation and 90% Compaction Survival

- **4 Buckets:** `cache_read` (~0.1x), `cache_write` (~1.25x), `uncached_input` (1x), `output` (3-5x); keep rules/MCPs/model static.
- **~90% Compaction:** Middle turns summarize; resume via **receipt + `git status` + `git diff`**.
