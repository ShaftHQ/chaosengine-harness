# Server modes and timeouts

Stateless is the default. Each `tool.py mcp call` starts the declared server, performs one MCP request, and exits. No background process remains.

Stateful mode is opt-in per server. It keeps one loopback lease until `idleTimeoutSec` (default 120, range 10–3600). Each call uses `callTimeoutSec` (default 30, range 1–600). The lease binds `127.0.0.1` and stores its token in `.chaos-engine-state/mcp-sessions/` with mode 0600. It is not a traffic proxy and it does not wrap the host.
