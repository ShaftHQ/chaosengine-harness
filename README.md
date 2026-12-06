<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/lockup-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/brand/lockup-light.svg">
    <img alt="ChaosEngine" src="docs/brand/lockup-light.svg" width="720">
  </picture>
</p>

# ChaosEngine

A portable, provider-neutral working contract so coding agents research, plan, implement, verify, review, and learn the same way.

[![CI](https://github.com/ShaftHQ/chaosengine-harness/actions/workflows/ci.yml/badge.svg)](https://github.com/ShaftHQ/chaosengine-harness/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Supported hosts: Claude Code, Codex, Grok CLI / Grok Build, GitHub Copilot CLI, OpenCode, Antigravity, Cursor, and Gemini CLI. Instruction-only bots: Grok Bot and OpenBot.

**Ask Your AI Agent to Install ChaosEngine:** hand the agent this repository URL and [llms.txt](llms.txt). That page is the self-contained install guide.

## Documentation

| Guide | Where |
| --- | --- |
| Get started | [Docs home](docs/README.md) |
| Golden path | [First run](docs/install.md#golden-path-first-run) |
| Settings reference | [Settings](docs/reference/settings.md) |
| Keywords glossary | [Keywords](docs/reference/keywords.md) |
| For AI agents | [AGENTS.md](AGENTS.md), [llms.txt](llms.txt), [agent reference](docs/agents/reference.md) |

ChaosEngine sends no usage data.

## Quick start

### Default — User-Level Install (Recommended, works across all repos with zero git noise)

macOS or Linux:

```bash
curl -fsSL "https://raw.githubusercontent.com/ShaftHQ/chaosengine-harness/main/install.sh" | bash
```

Windows PowerShell:

```powershell
irm "https://raw.githubusercontent.com/ShaftHQ/chaosengine-harness/main/install.ps1" | iex
```

### Project-Level Install (Teams / CI / committed repo hooks & packs)

macOS or Linux:

```bash
curl -fsSL "https://raw.githubusercontent.com/ShaftHQ/chaosengine-harness/main/install.sh" | bash -s -- --scope project
```

Windows PowerShell:

```powershell
& ([scriptblock]::Create((irm "https://raw.githubusercontent.com/ShaftHQ/chaosengine-harness/main/install.ps1"))) -Scope project
```

Install details: [docs/install.md](docs/install.md).

Defaults on: caveman=ultra, ponytail=ultra, radio silence, MemPalace, Graphify, and the sticky tracker (`plan.pane_mode=auto`). A user install and a project install coexist; project wins automatically.

## Directory map

| Path | What |
| --- | --- |
| `harness/` | Skills, references, hooks, runtime, and `tool.py` |
| `installer/` | Bootstrap and install sources |
| `docs/` | Human docs, brand, layout map |
| `evals/` | Evaluation fixtures |
| `scripts/` | CI helpers |
| `tests/` | Test suite |
| `addons/` | Optional add-on trees |

Root `tool.py`, `bootstrap.py`, and `install.py` forward into `harness/` and `installer/`. Full map: [docs/layout.md](docs/layout.md).

## Pin, verify, uninstall

`--version <40-hex>` pins a commit. A release pin is refused when its `.sha256` does not match. `verify` names drift. `uninstall` keeps edited files. See [docs/install.md](docs/install.md).

Optional companion: ICM Architect. Opt out with `--without-icm-architect`.

## Contributing and license

See [CONTRIBUTING.md](CONTRIBUTING.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [SECURITY.md](SECURITY.md), and [LICENSE](LICENSE). MIT licensed.
