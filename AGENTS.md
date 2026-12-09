<!-- CHAOSENGINE:START -->
Before every task, follow the canonical ChaosEngine skill at `.chaos-engine/skills/chaos-engine/SKILL.md`. Load `harness/identity.md` here, or `.chaos-engine/identity.md` when installed. Use `harness/tool.py` here, or `.chaos-engine/tool.py` when installed, for the project-local Memory, MemPalace, and Graphify tools. Prefer gh for GitHub when gh exists and is configured. CLI over MCP when both exist. Default MCP catalog never includes GitHub MCP. 2+ steps: materialize the plan; plan.sticky_checklist and plan.auto_pane default on.
<!-- CHAOSENGINE:END -->
# ChaosEngine

Read `.chaos-engine/skills/chaos-engine/SKILL.md` or `harness/skills/chaos-engine/SKILL.md`. Read one, never both. Compare `coreCommit`. Source CLI is `harness/tool.py`; root `tool.py` forwards. Installed CLI is `.chaos-engine/tool.py`. `.chaos-engine/` stays synced via `harness/tool.py maintain`. Python 3.14+ hosts. Installer managed pin: 3.14.0. [overview](docs/guides/overview.md). [CONTRIBUTING.md](CONTRIBUTING.md). Defaults on: caveman=ultra, ponytail=ultra, radio silence, Memory, MemPalace, Graphify, sticky tracker. User and project layers coexist; project wins automatically.
