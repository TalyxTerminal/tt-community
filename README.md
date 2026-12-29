# TALYX Community (`TalyxTerminal/tt-community`)

Official open-source community catalog for [TALYX](https://github.com/TalyxTerminal/TalyxTerminal) — lightweight, source-inspectable financial indicators, quant research artifacts, and market screeners delivered straight into TALYX Discover with commit-pinned SHA-256 verification.

> **中文简介**：本仓库是 TALYX 官方公开社区作品库，收录可审查源码、可一键导入的轻量开源作品（图表指标、回测策略、因子信号、资产配置方案、市场筛选器）。所有作品均以纯文本开源协议托管，并在导入前由 TALYX 进行 commit 锁定与 SHA-256 完整性校验。

---

## Supported Categories · 支持的作品品类

| Module | Category | Scope | Preview Image | Description / 说明 |
| --- | --- | --- | --- | --- |
| `chart` | `indicator` | Global (`My indicators`) | Required (16:9 dark & light) | Custom Pine-style Python chart indicators / 自定义图表技术指标 |
| `quant` | `strategy` | Workspace | Required (16:9 dark & light) | Backtest strategies (`Strategy` protocol) / 量化回测策略 |
| `quant` | `signal` | Workspace | Required (16:9 dark & light) | Cross-sectional & time-series signals / factors / 信号与因子 |
| `quant` | `allocation` | Workspace | Required (16:9 dark & light) | Portfolio weighting & risk allocation models / 资产配置与风控模型 |
| `market` | `screener` | Workspace | None (`ruleSnippet` card) | Conditions, formula, or Python script market screeners / 条件、公式与脚本筛选器 |

> Looking to publish a **full third-party module** (with its own backend process, workspace panels, or data source integration)? Publish a public GitHub Release in your own repository and submit a [Third-Party Module Lead](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml) instead of a PR here.
>
> 如需发布包含独立后端、自定义工作区面板或数据源的**完整第三方模块**，请在作者自己的公开仓库发布 GitHub Release，并通过 [第三方模块推荐表单](https://github.com/TalyxTerminal/tt-community/issues/new?template=third-party-module.yml) 提交线索。

---

## Repository Layout · 目录结构

```text
tt-community/
├── items/
│   └── <item-id>/
│       ├── meta.json            # Author-maintained metadata & payload
│       ├── item.json            # Generated canonical detail manifest (with file sha256/size)
│       ├── README.en.md         # Safe Markdown docs (English)
│       ├── README.zh-CN.md      # Safe Markdown docs (Simplified Chinese, recommended)
│       ├── preview.webp         # 16:9 dark preview (required for non-screener items)
│       ├── preview-light.webp   # 16:9 light preview (required for non-screener items)
│       └── files/               # Plain-text UTF-8 source files
├── scripts/
│   ├── build_catalog.py         # Pure stdlib validator & catalog builder
│   └── serve_local.py           # Local loopback server for testing inside TALYX
└── .github/
    ├── ISSUE_TEMPLATE/third-party-module.yml
    ├── PULL_REQUEST_TEMPLATE.md
    └── workflows/catalog.yml    # PR validation & `catalog` branch index publisher
```

Published catalog index lives on the dedicated **`catalog`** branch at `index.json` (`https://raw.githubusercontent.com/TalyxTerminal/tt-community/catalog/index.json`). Every entry pins `itemCommit` to the latest `main` commit touching `items/<id>/` and records exact `sha256` and `size` digests for `item.json`, `README.*.md`, `preview*`, and every file in `files/`.

---

## Submitting a Work · 如何投稿

1. Fork this repository and add your work under `items/<item-id>/`.
2. Regenerate `item.json` and run local validation:
   ```bash
   python scripts/build_catalog.py --write-items-only
   python scripts/build_catalog.py --check
   ```
3. Preview and test importing inside your local TALYX instance:
   ```bash
   python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000
   python scripts/serve_local.py
   # Start TALYX with TALYX_COMMUNITY_FEED=http://127.0.0.1:18987
   ```
4. Open a Pull Request against `main`. Automated CI runs full schema, syntax, security, and checksum checks before maintainer review.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the complete specification, `meta.json` schema, screenshot requirements, and security rules.

---

## Security & Open-Source Boundaries · 安全与开源边界

- **Plain-text, auditable source only**: All code files must be valid UTF-8 text (total text per item ≤ 512 KB). Binary executables, obfuscated code, and compiled blobs are forbidden.
- **Zero execution on import**: TALYX inspects Python files with AST parsing only during import; nothing runs until the user explicitly opens and executes it.
- **Zero private references**: Items must never reference private watchlists, local file paths, broker-specific prefixes (`mt5:`, `import:`, `local:`), or private Quant snapshot libraries (`$lib.*`, `versionId`, `strategyObjectId`, `freezeId`).
- **Safe Markdown**: `README.*.md` files must not contain raw HTML tags (`<script>`, `<iframe>`, `<img>`, etc.), Markdown images (`![](...)`), or non-`https://` links (`javascript:`, `data:`, `http://`).
- **Bitmap-only previews**: Preview images must be valid PNG, JPEG, or WebP bitmaps (≤ 4 MiB each). SVG is strictly rejected.
- **Open-source license required**: Every item must declare a recognized open-source SPDX license (e.g., `MIT`, `Apache-2.0`, `BSD-3-Clause`).

---

## Community & Support · 交流与反馈

- **Discord**: <https://discord.gg/7GZ87RJ8CU>
- **GitHub Discussions**: <https://github.com/TalyxTerminal/TalyxTerminal/discussions>
- **Main Repository**: <https://github.com/TalyxTerminal/TalyxTerminal>

## License

Repository tooling, templates, and documentation are licensed under the [MIT License](LICENSE). Individual community works under `items/<id>/` are licensed under the SPDX license declared in each item's `meta.json`.
