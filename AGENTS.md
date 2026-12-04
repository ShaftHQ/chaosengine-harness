# ChaosEngine

Read `.chaos-engine/skills/chaos-engine/SKILL.md` or `harness/skills/chaos-engine/SKILL.md`. Read one, never both. Compare `coreCommit`. In this source tree the CLI is `harness/tool.py` (root `tool.py` is a SHIM_POLICY forwarder). Installed consumers use `.chaos-engine/tool.py`. `.chaos-engine/` stays synced via `harness/tool.py maintain`. Python 3.11+ hosts. Installer managed pin: 3.14.0. [overview](docs/guides/overview.md). [CONTRIBUTING.md](CONTRIBUTING.md).

<!-- CHAOSENGINE:START -->
Before every task, follow the canonical ChaosEngine skill at `.chaos-engine/skills/chaos-engine/SKILL.md`. Load `harness/identity.md` in this source tree, or `.chaos-engine/identity.md` when installed. Use `harness/tool.py` here, or `.chaos-engine/tool.py` in a consumer project, for the project-local Memory, MemPalace, and Graphify tools. Prefer gh for GitHub when gh exists and is configured. CLI over MCP when both exist. Default MCP catalog never includes GitHub MCP.
<!-- CHAOSENGINE:END -->
