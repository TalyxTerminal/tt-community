## Summary

- **Item ID**: `items/<id>/`
- **Module / Category**: `chart/indicator` | `quant/strategy` | `quant/signal` | `quant/allocation` | `market/screener`
- **Domains**: `universal` | `us` | `cn` | `hktw` | `crypto` | `fx`
- **License (SPDX)**: `MIT` / `Apache-2.0` / ...

Brief description of what this work does and any changes in this PR:

## Pre-PR Checklist

- [ ] `items/<id>/meta.json` follows the schema in `CONTRIBUTING.md` (`id` matches folder name, SemVer versions, valid GitHub handle, `updatedAt` set).
- [ ] `items/<id>/item.json` was regenerated with `python scripts/build_catalog.py --write-items-only` and committed.
- [ ] `README.en.md` (and `README.zh-CN.md` if applicable) uses Safe Markdown only (no raw HTML, no `<img>` / `![](...)`, `https://` links only).
- [ ] Visual items (`indicator`, `strategy`, `signal`, `allocation`) include 16:9 dark (`preview.webp`) and light (`preview-light.webp`) bitmaps (≤ 4 MiB, no SVG).
- [ ] Zero private references (no private watchlists, local disk paths, `$lib.*`, `versionId`, `freezeId`, or `mt5:`/`import:`/`local:` prefixes).
- [ ] `python scripts/build_catalog.py --check` passed locally.
- [ ] Tested importing into a local TALYX instance via `scripts/serve_local.py` (`TALYX_COMMUNITY_FEED=http://127.0.0.1:18987`).
