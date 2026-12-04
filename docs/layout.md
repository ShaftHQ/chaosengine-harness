# Repository layout

One map of this checkout. The installer copies the tree into `.chaos-engine/` and leaves out `docs/`, `tests/`, and the other origin-only paths.

| Path | What it is |
| --- | --- |
| `skills/` | Agent skills. Start at `skills/chaos-engine/SKILL.md`. |
| `references/` | On-demand contract pages linked from skills. |
| `docs/guides/` | Human guides: overview, roles, architecture, per-tool pages. Not installed into adopter projects. |
| `runtime/` | Python modules the entry points load by path. Not an import package. |
| `hooks/` | Lifecycle hook runtime. |
| `rules/` | Rule modules. |
| `packs/` | Optional packs. |
| `profiles/` | Install profiles. Portable is the public default. |
| `addons/` | Add-on trees such as design-skills. |
| `plugins/` | Host plugin payloads. |
| `plugin-adapters/` | Adapters that project a plugin into a host. |
| `agent-plugins/` | Plugin package sources. |
| `companions/` | Companion cards linked from the core skill. |
| `vendor/` | Vendored upstream skill bodies. |
| `docs/brand/` | Origin identity masters; not installed. |
| `harness/manifests/` | Catalog JSON: `always-loaded-budget.json`, `dependencies.json`, `distributions.json`, `harness-index.json`. |
| `installer/` | Installer sources: `bootstrap.py`, `install.py`, `cli.py`, `bootstrap_parts/`, `install_parts/`, and `bin/`. |
| `schemas/` | JSON schemas for host-neutral contracts such as `ce-plan/v1`. |
| `scripts/` | Repository CI helpers. |
| `tests/` | Pytest suite. Not installed. |
| `evals/` | Evaluation fixtures. |
| `experiments/` | Experiment evidence. Not installed. |
| `docs/` | Maintainer notes, evidence, this map, and the generated inventory. Not installed. |
| `graphify-out/` | Derived Graphify index. Gitignored. Not installed. |
| `install.sh`, `install.ps1`, `tool.py` | Public one-liners and `tool.py` stay at the repository root. |
