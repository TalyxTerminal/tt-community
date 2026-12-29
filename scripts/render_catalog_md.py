#!/usr/bin/env python3
"""Render always-up-to-date English and Simplified Chinese catalog pages from catalog/index.json.

Intended to run inside GitHub Actions right after `scripts/build_catalog.py` builds `catalog/index.json`,
so the published `catalog` branch carries `index.json`, `CATALOG.md`, and `CATALOG.zh-CN.md` while
`main`'s `README.md` and `README.zh-CN.md` stay evergreen with zero manual edits per submission.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

REPO_URL = "https://github.com/TalyxTerminal/tt-community"
MAIN_REPO_URL = "https://github.com/TalyxTerminal/TalyxTerminal"
RAW_MAIN_BASE = "https://raw.githubusercontent.com/TalyxTerminal/tt-community/main"
BLOB_MAIN_BASE = f"{REPO_URL}/blob/main"
TREE_MAIN_BASE = f"{REPO_URL}/tree/main"
BLOB_CATALOG_BASE = f"{REPO_URL}/blob/catalog"

CATEGORY_ORDER = ("indicator", "strategy", "signal", "allocation", "screener")

CATEGORY_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "indicator": "Chart Indicators",
        "strategy": "Quant Strategies",
        "signal": "Signals & Factors",
        "allocation": "Asset Allocations",
        "screener": "Market Screeners",
    },
    "zh-CN": {
        "indicator": "图表指标",
        "strategy": "量化策略",
        "signal": "信号与因子",
        "allocation": "资产配置",
        "screener": "市场筛选器",
    },
}

CATEGORY_TAG_SHORT: dict[str, dict[str, str]] = {
    "en": {
        "indicator": "Indicator",
        "strategy": "Strategy",
        "signal": "Signal & Factor",
        "allocation": "Allocation",
        "screener": "Screener",
    },
    "zh-CN": {
        "indicator": "图表指标",
        "strategy": "量化策略",
        "signal": "信号与因子",
        "allocation": "资产配置",
        "screener": "市场筛选器",
    },
}

DOMAIN_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "universal": "Universal",
        "us": "US",
        "cn": "CN A-Shares",
        "hktw": "HK & TW",
        "crypto": "Crypto",
        "fx": "FX",
    },
    "zh-CN": {
        "universal": "通用",
        "us": "美股",
        "cn": "A 股",
        "hktw": "港台",
        "crypto": "加密",
        "fx": "外汇",
    },
}


def _esc_md(text: str) -> str:
    return text.replace("|", "\\|").replace("\r\n", " ").replace("\n", " ").strip()


def _esc_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _pick_locale(item: dict[str, Any], lang: str) -> dict[str, str]:
    locales = item.get("locales") or {}
    default_loc = item.get("defaultLocale") or "en"
    entry = locales.get(lang) or locales.get(default_loc) or locales.get("en") or {}
    return {
        "title": str(entry.get("title") or item.get("id") or ""),
        "summary": str(entry.get("summary") or ""),
    }


def _pick_readme_path(item: dict[str, Any], lang: str) -> str:
    readmes = item.get("readmes") or {}
    default_loc = item.get("defaultLocale") or "en"
    ref = readmes.get(lang) or readmes.get(default_loc) or readmes.get("en")
    if not ref and readmes:
        ref = next(iter(readmes.values()))
    if isinstance(ref, dict) and ref.get("path"):
        return str(ref["path"])
    return f"items/{item['id']}"


def _format_domains(item: dict[str, Any], lang: str) -> str:
    labels = DOMAIN_LABELS[lang]
    domains = item.get("domains") or []
    return ", ".join(labels.get(str(d), str(d)) for d in domains)


def _format_author(item: dict[str, Any]) -> str:
    author = item.get("author") or {}
    name = str(author.get("name") or "Community")
    gh = str(author.get("github") or "").strip()
    if gh:
        return f"[{_esc_md(name)}](https://github.com/{gh})"
    return _esc_md(name)


def _featured_visual_items(items: list[dict[str, Any]], limit: int = 4) -> list[dict[str, Any]]:
    candidates = [
        item for item in items
        if isinstance(item.get("featured"), int)
        and isinstance(item.get("preview"), dict)
        and item["preview"].get("path")
    ]
    candidates.sort(key=lambda x: (int(x["featured"]), str(x["id"])))
    return candidates[:limit]


def _render_featured_grid(items: list[dict[str, Any]], lang: str) -> str:
    featured = _featured_visual_items(items, limit=4)
    if not featured:
        return ""
    lines = ["<table>"]
    for row_start in range(0, len(featured), 2):
        row = featured[row_start : row_start + 2]
        lines.append("<tr>")
        for item in row:
            loc = _pick_locale(item, lang)
            title = _esc_html(loc["title"])
            summary = _esc_html(loc["summary"])
            readme_url = f"{BLOB_MAIN_BASE}/{_pick_readme_path(item, lang)}"
            dark_path = str(item["preview"]["path"])
            light_ref = item.get("previewLight") or {}
            light_path = str(light_ref.get("path") or dark_path)
            dark_url = f"{RAW_MAIN_BASE}/{dark_path}"
            light_url = f"{RAW_MAIN_BASE}/{light_path}"
            cat_tag = _esc_html(CATEGORY_TAG_SHORT[lang].get(str(item.get("category")), str(item.get("category"))))
            cell = (
                f'<td width="50%" valign="top">'
                f'<a href="{readme_url}">'
                f"<picture>"
                f'<source media="(prefers-color-scheme: dark)" srcset="{dark_url}">'
                f'<source media="(prefers-color-scheme: light)" srcset="{light_url}">'
                f'<img alt="{title}" src="{dark_url}">'
                f"</picture>"
                f"</a><br>"
                f'<strong><a href="{readme_url}">{title}</a></strong> · <code>{cat_tag}</code><br>'
                f"<sub>{summary}</sub>"
                f"</td>"
            )
            lines.append(cell)
        if len(row) == 1:
            lines.append('<td width="50%"></td>')
        lines.append("</tr>")
    lines.append("</table>")
    return "\n".join(lines)


def _sort_category_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def key(item: dict[str, Any]) -> tuple[int, int, int, str]:
        feat = item.get("featured")
        has_feat = 0 if isinstance(feat, int) else 1
        feat_rank = int(feat) if isinstance(feat, int) else 999999
        official_rank = 0 if item.get("official") else 1
        return (has_feat, feat_rank, official_rank, str(item.get("id") or ""))

    return sorted(items, key=key)


def render_catalog(index_data: dict[str, Any], lang: str) -> str:
    items: list[dict[str, Any]] = list(index_data.get("items") or [])
    generated_at = str(index_data.get("generatedAt") or "")
    total = len(items)

    by_cat: dict[str, list[dict[str, Any]]] = {cat: [] for cat in CATEGORY_ORDER}
    for item in items:
        cat = str(item.get("category") or "")
        by_cat.setdefault(cat, []).append(item)

    if lang == "zh-CN":
        heading = f"# TalyxTerminal 社区作品目录（共 {total} 件）"
        lead = (
            f"本页面由 GitHub Actions 根据 `main` 分支自动生成，与 "
            f"[TalyxTerminal]({MAIN_REPO_URL}) 客户端内「社区 → 发现」实时同步。"
        )
        nav = (
            f"[← 返回仓库首页]({BLOB_MAIN_BASE}/README.zh-CN.md) · "
            f"[English]({BLOB_CATALOG_BASE}/CATALOG.md) · **简体中文** · "
            f"[`index.json`]({BLOB_CATALOG_BASE}/index.json)"
        )
        featured_heading = "## 精选预览"
        featured_note = "> 预览图会自动跟随你的 GitHub 深色 / 浅色主题；在 TalyxTerminal 客户端内可一键导入以下全部作品。"
        col_headers = "| 作品 | 适用市场 | 作者 | 简介 | 源码 |"
        source_label = "源码"
        star_note = "<sub>★ = TalyxTerminal 社区「发现」页置顶精选作品。</sub>"
        gen_footer = f"<sub>由 CI 自动生成 · 更新时间：{generated_at}</sub>"
    else:
        heading = f"# TalyxTerminal Community Catalog ({total} Works)"
        lead = (
            f"Auto-generated by GitHub Actions from `main` and synced live with "
            f"**[TalyxTerminal]({MAIN_REPO_URL}) → Community → Discover**."
        )
        nav = (
            f"[← Back to README]({BLOB_MAIN_BASE}/README.md) · "
            f"**English** · [简体中文]({BLOB_CATALOG_BASE}/CATALOG.zh-CN.md) · "
            f"[`index.json`]({BLOB_CATALOG_BASE}/index.json)"
        )
        featured_heading = "## Featured Showcase"
        featured_note = "> Previews adapt automatically to your GitHub light / dark theme. Every item below can be imported with one click inside TalyxTerminal."
        col_headers = "| Work | Domains | Author | Summary | Source |"
        source_label = "files/"
        star_note = "<sub>★ = Featured pick in TalyxTerminal Discover.</sub>"
        gen_footer = f"<sub>Auto-generated by CI · Updated: {generated_at}</sub>"

    parts: list[str] = [heading, "", lead, "", nav, ""]

    featured_grid = _render_featured_grid(items, lang)
    if featured_grid:
        parts.extend(["---", "", featured_heading, "", featured_grid, "", featured_note, ""])

    parts.extend(["---", ""])

    ordered_cats = list(CATEGORY_ORDER) + [c for c in sorted(by_cat) if c not in CATEGORY_ORDER]
    for cat in ordered_cats:
        cat_items = _sort_category_items(by_cat.get(cat, []))
        if not cat_items:
            continue
        cat_title = CATEGORY_LABELS[lang].get(cat, cat.title())
        parts.append(f"## {cat_title} ({len(cat_items)})")
        parts.append("")
        parts.append(col_headers)
        parts.append("| --- | --- | --- | --- | --- |")
        for item in cat_items:
            loc = _pick_locale(item, lang)
            title = _esc_md(loc["title"])
            summary = _esc_md(loc["summary"])
            readme_url = f"{BLOB_MAIN_BASE}/{_pick_readme_path(item, lang)}"
            files_url = f"{TREE_MAIN_BASE}/items/{item['id']}/files"
            star = " ★" if isinstance(item.get("featured"), int) else ""
            domains = _esc_md(_format_domains(item, lang))
            author = _format_author(item)
            parts.append(
                f"| [{title}]({readme_url}){star} | {domains} | {author} | {summary} | [{source_label}]({files_url}) |"
            )
        parts.append("")

    parts.extend([star_note, "", gen_footer, ""])
    return "\n".join(parts)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render CATALOG.md and CATALOG.zh-CN.md from catalog/index.json.")
    parser.add_argument("--index", default="catalog/index.json", help="Path to generated catalog index.json.")
    parser.add_argument("--out-dir", default="catalog", help="Output directory for CATALOG.md and CATALOG.zh-CN.md.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    index_path = Path(args.index)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    (out_dir / "CATALOG.md").write_text(render_catalog(index_data, "en"), encoding="utf-8", newline="\n")
    (out_dir / "CATALOG.zh-CN.md").write_text(render_catalog(index_data, "zh-CN"), encoding="utf-8", newline="\n")
    print(f"OK: rendered CATALOG.md and CATALOG.zh-CN.md ({len(index_data.get('items') or [])} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
