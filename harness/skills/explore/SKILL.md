---
name: explore
description: Use when building or refreshing a cited project knowledge base from repos, OpenAPI, docs, and connectors. Run tool.py explore. Output stays in the user-owned overlay.
---

# Explore

Run `tool.py explore`. Do not copy overlay files into core paths.

The knowledge base and drafted skills live in the user-owned overlay (`.chaos-engine-user/` unless `overlay.path` says otherwise). Install, upgrade, rollback, and uninstall do not edit a file that is already there.

Commands:

- `tool.py explore add <url-or-path>`
- `tool.py explore lint`
- `tool.py explore sync <openapi.json>`
- `tool.py explore export --public`
- `tool.py explore promote <name> --verified-by <name>`
- `tool.py explore crawl <url>`
- `tool.py explore inventory <repo>`
- `tool.py explore eval`

`overlay.commit` defaults to false. `freshness.maxAgeDays` defaults to 30. There is no live model call.

Guide: [explore.md](../../../docs/guides/explore.md). Hosts: [explore-hosts.md](../../../docs/guides/explore-hosts.md).
