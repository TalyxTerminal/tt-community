<div align="center">

# TalyxTerminal Community

**Official open-source community catalog for [TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal) — an open-source modular financial terminal.**

*Indicators · Quant Strategies · Alpha Signals · Asset Allocations · Market Screeners*

[![Catalog CI](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml/badge.svg)](https://github.com/TalyxTerminal/tt-community/actions/workflows/catalog.yml)
[![Community Works](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FTalyxTerminal%2Ftt-community%2Fcatalog%2Findex.json&query=%24.items.length&label=community%20works&color=ea580c)](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**English** · [简体中文](README.zh-CN.md) · [Browse Full Catalog →](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md) · [TalyxTerminal Main Repo](https://github.com/TalyxTerminal/TalyxTerminal)

</div>

---

<p align="center">
  <a href="https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/community-discover-dark.webp">
      <source media="(prefers-color-scheme: light)" srcset="assets/community-discover-light.webp">
      <img alt="TalyxTerminal Community Discover" src="assets/community-discover-dark.webp">
    </picture>
  </a>
</p>

<p align="center">
  <sub>Real capture of <strong>TalyxTerminal → Community → Discover</strong> (adapts automatically to your GitHub dark / light theme).</sub>
</p>

---

## What Is This Repository?

**TalyxTerminal Community** (`tt-community`) is the official public content catalog backing the built-in **Community → Discover** view in **[TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal)**, an open-source, local-first modular financial terminal.

Every entry is plain-text, human-auditable source code with paired documentation and real captures — verified automatically by GitHub Actions and delivered to TalyxTerminal with commit-pinned SHA-256 integrity checks and zero code execution on import.

- **Browse in the app**: Open **TalyxTerminal → Community → Discover** to filter by category or asset class, inspect source code & methodology, and import with one click.
- **Browse on GitHub**: View the always-up-to-date, CI-generated directory in [**CATALOG.md**](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md) ([中文目录](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md)), or inspect raw items under [`items/`](items/).

---

## Supported Categories

| Module | Category | Scope | Preview | Description |
| --- | --- | --- | --- | --- |
| `chart` | `indicator` | Global (`My indicators`) | 16:9 Dark & Light WebP | Custom Pine-style Python chart indicators |
| `quant` | `strategy` | Workspace | 16:9 Dark & Light WebP | Event-driven `Strategy` backtests |
| `quant` | `signal` | Workspace | 16:9 Dark & Light WebP | Cross-sectional & time-series alpha factors |
| `quant` | `allocation` | Workspace | 16:9 Dark & Light WebP | Portfolio weighting & risk allocation models |
| `market` | `screener` | Workspace | `ruleSnippet` card | Condition, formula, or Python script screeners |

Looking to publish a **full third-party TalyxTerminal module** (with its own backend process, workspace panels, or data source)? Host it in your own public repository with a GitHub Release and submit a [Third-Party Module Lead](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml).

---

## Automated Catalog Delivery & Security

Whenever a Pull Request is merged into `main`, GitHub Actions validates every item and automatically publishes the generated artifacts to the dedicated **`catalog`** branch — keeping `main` clean and free of manual README or index edits:

- [`catalog/index.json`](https://raw.githubusercontent.com/TalyxTerminal/tt-community/catalog/index.json) — machine-readable catalog consumed by TalyxTerminal.
- [`CATALOG.md`](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.md) & [`CATALOG.zh-CN.md`](https://github.com/TalyxTerminal/tt-community/blob/catalog/CATALOG.zh-CN.md) — auto-generated bilingual directory pages with live counts and featured previews.
- **Integrity & safety**: Every entry pins `itemCommit` to the exact `main` commit that last modified `items/<id>/`, and records SHA-256 digests and byte sizes for `item.json`, `README.*.md`, previews, and every file under `files/`. TalyxTerminal verifies all hashes before writing files and never executes imported code until you explicitly open and run it.

```text
tt-community (main)
├── assets/                          # Repository-level real app screenshots
├── items/<item-id>/
│   ├── meta.json                    # Author-maintained metadata & bilingual summaries
│   ├── item.json                    # Canonical manifest built by scripts/build_catalog.py
│   ├── README.en.md                 # Safe Markdown documentation (no HTML / external imgs)
│   ├── README.zh-CN.md              # Optional Simplified Chinese documentation
│   ├── preview.webp                 # 16:9 dark theme capture (non-screener works)
│   ├── preview-light.webp           # 16:9 light theme capture (non-screener works)
│   └── files/                       # Plain-text source files (<= 512 KB per item)
├── scripts/
│   ├── build_catalog.py             # Validator + item.json & index.json builder
│   ├── render_catalog_md.py         # Auto-generates CATALOG.md & CATALOG.zh-CN.md
│   └── serve_local.py               # Local feed server for testing inside TalyxTerminal
└── .github/workflows/catalog.yml    # Validates PRs & publishes catalog branch on push
```

---

## Contributing

Community submissions are welcome! You only need to add your folder under `items/<item-id>/` — you do **not** need to edit `README.md` or any catalog table.

1. Fork this repository and follow [CONTRIBUTING.md](CONTRIBUTING.md) to add `items/<item-id>/`.
2. Build `item.json` and run all checks locally (Python 3.11+ standard library only):
   ```bash
   python scripts/build_catalog.py --write-items-only
   python scripts/build_catalog.py --check --require-previews
   ```
3. Preview and test one-click import in your local TalyxTerminal instance:
   ```bash
   python scripts/serve_local.py --port 18987
   # Launch TalyxTerminal with:
   #   TALYX_COMMUNITY_FEED=http://127.0.0.1:18987
   ```
4. Open a Pull Request targeting `main`. CI validates schema, AST safety, Safe Markdown, bitmap previews, zero private references, and SHA-256 freshness automatically.

---

## License

Repository tooling and documentation are licensed under the [MIT License](LICENSE). Individual community works under `items/` carry their own open-source SPDX license declared in each item's `meta.json`.
