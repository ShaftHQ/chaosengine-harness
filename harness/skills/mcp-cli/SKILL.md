---
name: mcp-cli
description: "Use tool.py mcp to call one MCP server; leases are opt-in only."
---

# mcp-cli

Prefer a healthy first-party CLI. Do not add graphify or GitHub MCP when `gh` is healthy.

1. Pick stdio or http. Write secrets as `${ENV}` only.
2. Use stateful mode for a browser, database, or slow JVM server. Leave every other server stateless ([server-modes-and-timeouts.md](references/server-modes-and-timeouts.md)).
3. Run `python3 .chaos-engine/tool.py mcp add ...` or `mcp add --preset playwright`.
4. Call with `python3 .chaos-engine/tool.py mcp call <server> <tool> --json '{}'`.
5. Stop a heavy lease with `python3 .chaos-engine/tool.py mcp session stop <server>`.

Do not put the server in host `.mcp.json` unless the user asks for interactive OAuth. Do not install a traffic proxy or host-invoke wrapper.
