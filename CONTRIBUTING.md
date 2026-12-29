# Contributing to TalyxTerminal Community (`tt-community`)

Thank you for sharing indicators, strategies, signals, allocations, and screeners with the [TalyxTerminal](https://github.com/TalyxTerminal/TalyxTerminal) community!

You only need to add or update your folder under `items/<id>/` — `CATALOG.md`, `CATALOG.zh-CN.md`, and `index.json` are generated automatically by GitHub Actions after merge.

This guide covers the exact structure, metadata schema, screenshot rules, security checks, and local testing commands required for every Pull Request.

---

## 1. Quick Checklist · 投稿自查清单

Before opening a PR, verify every item below:

- [ ] Item folder lives at `items/<id>/` where `<id>` matches `^[a-z0-9][a-z0-9-]{1,63}$` (lowercase letters, digits, hyphens; 2–64 chars).
- [ ] `meta.json` is complete, valid JSON, and declares an open-source SPDX `license` (e.g., `MIT`, `Apache-2.0`).
- [ ] `README.en.md` is provided (and `README.zh-CN.md` is strongly recommended), using **Safe Markdown** only (no raw HTML, no `<img>` or `![](...)`, `https://` links only).
- [ ] Source code lives under `items/<id>/files/` as clean UTF-8 text (no binaries, no symlinks, total text per item ≤ 512 KB).
- [ ] Non-screener items (`indicator`, `strategy`, `signal`, `allocation`) include **both** `preview.webp` (dark theme) and `preview-light.webp` (light theme) in 16:9 bitmap format (≤ 4 MiB each; SVG is rejected).
- [ ] Screener items (`market` / `screener`) omit preview images and include a concise `ruleSnippet` (≤ 180 chars recommended, 300 chars max).
- [ ] **Zero private references**: no personal watchlists, local file paths, private snapshot library references (`$lib.*`, `versionId`, `freezeId`, `listId`), or broker-local prefixes (`mt5:`, `import:`, `local:`).
- [ ] `item.json` is freshly generated and committed alongside `meta.json`.
- [ ] `python scripts/build_catalog.py --check` passes locally with zero errors.

---

## 2. `meta.json` Field Reference · 元数据字段说明

Authors maintain `items/<id>/meta.json`. The build script compiles `items/<id>/item.json` and `catalog/index.json` from it.

```json
{
  "id": "my-awesome-item",
  "module": "market",
  "category": "screener",
  "official": false,
  "featured": null,
  "version": "1.0.0",
  "license": "MIT",
  "minPlatformVersion": "0.3.0",
  "author": {
    "name": "Your Name",
    "github": "your-github-handle"
  },
  "domains": ["us"],
  "tags": ["value", "quality"],
  "updatedAt": "2026-12-29",
  "defaultLocale": "en",
  "locales": {
    "en": {
      "title": "Short Clear Title",
      "summary": "One-sentence summary shown on catalog cards."
    },
    "zh-CN": {
      "title": "简洁明确的中文标题",
      "summary": "展示在社区卡片上的一句话摘要。"
    }
  },
  "ruleSnippet": "Optional 2-3 line monospace summary (screeners only, <= 300 chars)",
  "dataRequirements": {
    "en": "Daily US equity OHLCV bars and TTM financials.",
    "zh-CN": "美股日线行情与 TTM 财务数据。"
  },
  "extraPackages": [],
  "methodology": {
    "en": {
      "universe": "US equities",
      "period": "2020-01 to 2026-06",
      "timeframe": "1d",
      "costs": "0.05% commission + 0.05% slippage",
      "source": "Yahoo Finance + SEC EDGAR"
    }
  },
  "params": {
    "en": [
      {
        "name": "lookback",
        "default": "20",
        "description": "Rolling window length in trading days."
      }
    ]
  },
  "payload": {}
}
```

### Field Rules

| Field | Required | Rules |
| --- | --- | --- |
| `id` | Yes | Must match directory name `items/<id>/`, regex `^[a-z0-9][a-z0-9-]{1,63}$`. |
| `module` | Yes | Target TALYX module id: `chart`, `quant`, or `market`. |
| `category` | Yes | `indicator` (`chart`), `strategy` / `signal` / `allocation` (`quant`), or `screener` (`market`). |
| `official` | Yes | Set to `false` for community submissions (maintainers set `true` for official curated works). |
| `featured` | No | `null` or non-negative integer rank (managed by maintainers). |
| `version` | Yes | Strict SemVer string (e.g., `1.0.0`). |
| `license` | Yes | Non-empty open-source SPDX identifier (e.g., `MIT`, `Apache-2.0`, `BSD-3-Clause`). |
| `minPlatformVersion` | Yes | Minimum compatible TALYX version (SemVer, e.g., `0.3.0`). |
| `author` | Yes | `{"name": "...", "github": "<valid GitHub handle>"}`. |
| `domains` | Yes | Non-empty list from `universal`, `us`, `cn`, `hktw`, `crypto`, `fx`. |
| `tags` | Yes | List of concise lowercase search tags (may be empty `[]`). |
| `updatedAt` | Yes | ISO date `YYYY-MM-DD`. |
| `defaultLocale` | Yes | Must exist in `locales` and have a matching `README.<defaultLocale>.md`. |
| `locales` | Yes | Map of locale code to `{"title": "...", "summary": "..."}`. |
| `ruleSnippet` | No | Optional short monospace preview (`≤ 300` chars; `≤ 180` chars recommended for screener cards). |
| `dataRequirements` | No | Map of locale code to human-readable data requirement string (defaults to `{}`). |
| `extraPackages` | No | List of optional Python package specs if required (defaults to `[]`). |
| `methodology` | No | Optional per-locale reproducible evaluation block with keys `universe`, `period`, `timeframe`, `costs`, `source`. |
| `params` | No | Optional per-locale list of `{"name", "default", "description"}` entries. |
| `payload` | Yes | Category-specific structured payload passed to the module's `import_community` handler. |

---

## 3. Dark & Light Preview Screenshot Guidelines · 深浅截图规范

Required for all visual categories (`indicator`, `strategy`, `signal`, `allocation`); **omit** for `screener` items:

- **Filenames**: `preview.webp` (dark theme) and `preview-light.webp` (light theme). PNG and JPEG are also accepted by the validator, but WebP is strongly preferred for fast loading.
- **Aspect ratio & resolution**: 16:9 recommended (e.g., `1280×720` or `1600×900`).
- **Size ceiling**: ≤ 4 MiB per image (aim for 80–300 KB in WebP).
- **Format**: Valid bitmap header only (PNG / JPEG / WebP). **SVG files are strictly rejected.**
- **Content**: Capture clean TALYX output (chart overlay/pane, backtest equity curve, factor quantile plot, or allocation weights) with no personal account numbers or credentials visible.

---

## 4. Zero Private References Policy · 零私有引用规则

Community works must run cleanly for any user on a fresh installation:

- **Market screeners**:
  - `payload.scope` must be a public market scope (`{"kind": "market", "market": "US" | "CN" | "HK" | "TW" | "FX" | "crypto"}`).
  - Never reference `watchlist`, `watchlistId`, `instruments`, or hardcoded private symbols.
  - Conditions must use `rhs` or `lo`/`hi` (never legacy `value`).
  - Python script screeners must place exactly one `.py` file under `files/` with a top-level literal `SCREEN = {...}` dict and `def screen(m):`.
- **Quant strategies / signals / allocations**:
  - Never include `fromRun`, `fromVersion`, `fromNotebook`, `copyOf`, `libraryInputs`, or `writeAsCode`.
  - Never use private snapshot library references (`$lib.*`, `featureSet: "library"`, `versionId`, `strategyObjectId`, `objectId`).
  - Never reference private data lists (`list`, `listId`, `freezeId`, `importId`, `derivedSeries`, `source`) or private broker prefixes (`mt5:`, `import:`, `imported:`, `local:`).
  - Notebooks are not accepted as community items.
- **Chart indicators**:
  - Only `.py`, `.txt`, and `.md` files are allowed under `files/`.
  - Multi-file indicators must include `files/main.py`; single-file indicators must be a single `.py` file.
- **All items**:
  - Never hardcode local disk paths (`C:\...`, `/Users/...`, `/home/...`) or API keys/tokens.

---

## 5. Local Validation & Live Preview in TALYX · 本地校验与真机预览

All scripts use **Python 3.11+ standard library only** (no extra `pip install` needed).

### Step A — Generate `item.json` and validate

```bash
# 1. Regenerate items/<id>/item.json from meta.json and files/*
python scripts/build_catalog.py --write-items-only

# 2. Run full CI validation (schema, AST syntax, Safe Markdown, bitmap headers, private refs, checksums)
python scripts/build_catalog.py --check

# Optional: enforce dark + light previews on all non-screener items
python scripts/build_catalog.py --check --require-previews
```

### Step B — Build a local `catalog/index.json` and preview inside TALYX

```bash
# Build local catalog/index.json (uses git commits by default, or pass a 40-hex commit for uncommitted drafts)
python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000

# Serve on http://127.0.0.1:18987 (supports ETag + 304)
python scripts/serve_local.py
```

Then start TALYX with the loopback community feed override:

```powershell
# PowerShell (Windows)
$env:TALYX_COMMUNITY_FEED = "http://127.0.0.1:18987"
```

```bash
# bash / zsh (macOS / Linux)
export TALYX_COMMUNITY_FEED="http://127.0.0.1:18987"
```

Open **Community → Discover** in TALYX to inspect your card, dark/light screenshots, README, source viewer, and one-click import end-to-end.

---

## 6. Third-Party Modules

Full TALYX modules (independent backend process, panels, or custom data sources) are hosted in the author's own public repository rather than `items/`. Submit your release via the [Third-Party Module Lead](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml) issue template.
