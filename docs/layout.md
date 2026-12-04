# Repository layout

One map of this checkout. The installer copies the tree into `.chaos-engine/` and leaves out `docs/`, `tests/`, and the other origin-only paths.

| Path | What it is |
| --- | --- |
| `harness/skills/` | Agent skills. Start at `harness/skills/chaos-engine/SKILL.md`. |
| `harness/references/` | On-demand contract pages linked from skills. |
| `docs/guides/` | Human guides: overview, roles, architecture, per-tool pages. Not installed into adopter projects. |
| `harness/runtime/` | Python modules the entry points load by path. Not an import package. |
| `harness/hooks/` | Lifecycle hook runtime. |
| `harness/rules/` | Rule modules. |
| `packs/` | Optional packs. |
| `addons/` | Add-on trees such as design-skills. |
| `plugins/` | Host plugin payloads. |
| `plugin-adapters/` | Adapters that project a plugin into a host. |
| `agent-plugins/` | Plugin package sources. |
| `vendor/` | Vendored upstream skill bodies. |
| `docs/brand/` | Origin identity masters; not installed. |
| `harness/` | Source overlay: `identity.md`, `companions/`, `schemas/`, `profiles/`, `manifests/`, `skills/`, `references/`, `hooks/`, `rules/`, `runtime/`, and `tool.py`. |
| `installer/` | Installer sources: `bootstrap.py`, `install.py`, `cli.py`, `bootstrap_parts/`, `install_parts/`, and `bin/`. |
| `scripts/` | Repository CI helpers. |
| `tests/` | Pytest suite. Not installed. |
| `evals/` | Evaluation fixtures. |
| `experiments/` | Experiment evidence. Not installed. |
| `docs/` | Maintainer notes, evidence, this map, and the generated inventory. Not installed. |
| `graphify-out/` | Derived Graphify index. Gitignored. Not installed. |
| `install.sh`, `install.ps1` | Public one-liners stay at the repository root. Checkout CLI is `harness/tool.py`; installed consumers use `.chaos-engine/tool.py`. |
