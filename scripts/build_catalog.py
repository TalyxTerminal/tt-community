#!/usr/bin/env python3
"""Validate TALYX Community (`tt-community`) items, build `item.json`, and generate `catalog/index.json`.

Pure Python 3.11+ standard library only — zero external dependencies.
Aligned 100% with `host/community.py` and the `chart`, `quant`, and `market` community importers.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# ── Constants aligned 100% with host/community.py & host/catalog.py ──────────

SCHEMA_VERSION = 1
MAX_INDEX_BYTES = 4 * 1024 * 1024
MAX_ITEM_TEXT_BYTES = 512 * 1024
MAX_PREVIEW_BYTES = 4 * 1024 * 1024
MAX_RULE_SNIPPET_LEN = 300

ITEM_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,63}$")
ITEM_COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GITHUB_HANDLE_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
UPDATED_AT_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SAFE_PATH_CHARS_RE = re.compile(r"^[A-Za-z0-9_./-]+$")
SAFE_REL_PART_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
SEMVER_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
CHART_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
README_LOCALE_RE = re.compile(r"^README\.([A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)\.md$")

VALID_DOMAINS = frozenset({"universal", "us", "cn", "hktw", "crypto", "fx"})
WINDOWS_RESERVED_NAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)

PREVIEW_DARK_CANDIDATES = ("preview.webp", "preview.png", "preview.jpg", "preview.jpeg")
PREVIEW_LIGHT_CANDIDATES = (
    "preview-light.webp",
    "preview-light.png",
    "preview-light.jpg",
    "preview-light.jpeg",
)

# ── Security & module-specific constants ─────────────────────────────────────

MARKET_VALID_MODES = frozenset({"conditions", "formula", "script"})
MARKET_VALID_MARKETS = frozenset({"cn", "us", "hk", "tw", "fx", "crypto"})
MARKET_VALID_SORT_DIRS = frozenset({"asc", "desc"})
MARKET_VALID_COND_OPS = frozenset({"expr", "between", "in", "not in", ">", ">=", "<", "<=", "==", "!="})
MARKET_TEXT_FIELDS = frozenset(
    {"industry", "sector", "symbol", "name", "venue", "market", "assetclass", "asset_class"}
)

CHART_ALLOWED_EXTENSIONS = frozenset({".py", ".txt", ".md"})

QUANT_ALLOWED_KINDS = frozenset({"strategy", "signal", "allocation"})
QUANT_ALLOWED_PAYLOAD_KEYS = frozenset(
    {"kind", "name", "folder", "mode", "entry", "formula", "data", "params", "run"}
)
QUANT_FORBIDDEN_TOP_KEYS = frozenset(
    {"fromRun", "fromVersion", "fromNotebook", "copyOf", "libraryInputs", "writeAsCode"}
)
QUANT_FORBIDDEN_DATA_KEYS = frozenset(
    {"list", "listId", "freezeId", "importId", "derivedSeries", "source"}
)
QUANT_DEFAULT_ENTRIES = {
    "strategy": "strategy.py",
    "signal": "signal.py",
    "allocation": "allocation.py",
}

PRIVATE_BROKER_PREFIX_RE = re.compile(r"^(?:mt5|import|imported|local):", re.IGNORECASE)
LIB_FORMULA_REF_RE = re.compile(r"\$lib\b")
LOCAL_PATH_RE = re.compile(r"(?:^[A-Za-z]:\\|^/(?:Users|home)/)")

# Safe Markdown patterns
FORBIDDEN_MD_UNCONDITIONAL_RE = re.compile(
    r"<\s*(?:script|iframe|object|embed|img)\b|javascript\s*:|vbscript\s*:|data\s*:\s*text/html",
    re.IGNORECASE,
)
RAW_HTML_TAG_RE = re.compile(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^<>]*?)?/?>")
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(\s*([^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")

PLACEHOLDER_COMMIT = "0" * 40


class ValidationCollector:
    """Collects structured validation errors per item so every issue is reported in one pass."""

    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, item_id: str, msg: str) -> None:
        self.errors.append(f"[{item_id}] {msg}")

    def warn(self, item_id: str, msg: str) -> None:
        self.warnings.append(f"[{item_id}] {msg}")

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass(slots=True)
class BuiltItem:
    item_id: str
    item_dir: Path
    index_entry: dict[str, Any]
    item_doc: dict[str, Any]
    item_json_bytes: bytes
    meta_raw: dict[str, Any]


# ── Low-level helpers ────────────────────────────────────────────────────────


def _is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction and is_junction())


def _is_windows_reserved(segment: str) -> bool:
    upper = segment.upper()
    stem = Path(segment).stem.upper()
    return upper in WINDOWS_RESERVED_NAMES or stem in WINDOWS_RESERVED_NAMES


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _detect_bitmap_format(data: bytes) -> tuple[str, str] | None:
    """Return `(ext, media_type)` for valid PNG/JPEG/WebP headers; `None` for SVG or anything else."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png", "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg", "image/jpeg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp", "image/webp"
    return None


def _is_valid_semver(raw: Any) -> bool:
    if not isinstance(raw, str):
        return False
    cleaned = raw.strip().lstrip("vV")
    return bool(SEMVER_RE.match(cleaned))


def _is_valid_date(raw: Any) -> bool:
    if not isinstance(raw, str) or not UPDATED_AT_RE.match(raw):
        return False
    try:
        datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def _serialize_json_lf(obj: Any) -> bytes:
    text = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    return text.encode("utf-8")


def _validate_item_rel_path(item_id: str, rel_path: str, *, must_be_files: bool = False) -> str | None:
    full = f"items/{item_id}/{rel_path}"
    if not rel_path or "\\" in rel_path or rel_path.startswith("/") or rel_path.endswith("/"):
        return f"Invalid path {full!r}."
    if ".." in full or "//" in full or not SAFE_PATH_CHARS_RE.match(full):
        return f"Path {full!r} contains unsafe characters or traversal."
    prefix = f"items/{item_id}/files/" if must_be_files else f"items/{item_id}/"
    if not full.startswith(prefix) or len(full) <= len(prefix):
        return f"Path {full!r} escapes its item directory."
    for part in rel_path.split("/"):
        if not part or part in (".", "..") or not SAFE_REL_PART_RE.match(part) or _is_windows_reserved(part):
            return f"Path {full!r} contains an invalid or Windows-reserved segment {part!r}."
    return None


def _read_utf8_text(path: Path, item_id: str, label: str, col: ValidationCollector) -> tuple[bytes, str] | None:
    if _is_link_or_junction(path):
        col.error(item_id, f"{label} must not be a symlink or junction.")
        return None
    try:
        raw = path.read_bytes()
    except OSError as exc:
        col.error(item_id, f"Unable to read {label}: {exc}")
        return None
    if len(raw) > MAX_ITEM_TEXT_BYTES:
        col.error(item_id, f"{label} exceeds 512 KB limit ({len(raw)} bytes).")
        return None
    if b"\x00" in raw:
        col.error(item_id, f"{label} contains NUL bytes (binary files are not allowed).")
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        col.error(item_id, f"{label} is not valid UTF-8 text: {exc}")
        return None
    return raw, text


# ── Safe Markdown validator ──────────────────────────────────────────────────


def _strip_inline_code(line: str) -> str:
    """Remove inline backtick code spans so comparisons like `a < b` in code are not flagged as HTML."""
    return re.sub(r"`+[^`]*`+", "", line)


def _validate_safe_markdown(item_id: str, filename: str, text: str, col: ValidationCollector) -> None:
    if FORBIDDEN_MD_UNCONDITIONAL_RE.search(text):
        col.error(
            item_id,
            f"{filename} contains forbidden unsafe HTML or URI scheme (<script>, <iframe>, <img>, javascript:, etc.).",
        )
        return

    in_fence = False
    fence_marker = ""
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        stripped = raw_line.lstrip()
        if not in_fence:
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = True
                fence_marker = stripped[:3]
                continue
        else:
            if stripped.startswith(fence_marker):
                in_fence = False
                fence_marker = ""
            continue

        cleaned = _strip_inline_code(raw_line)
        if MD_IMAGE_RE.search(cleaned):
            col.error(
                item_id,
                f"{filename}:{lineno} contains a Markdown image (![](...)); remote/inline images are disallowed in Safe Markdown.",
            )
        if RAW_HTML_TAG_RE.search(cleaned):
            col.error(
                item_id,
                f"{filename}:{lineno} contains raw HTML tags; only Safe Markdown is allowed.",
            )
        for match in MD_LINK_RE.finditer(cleaned):
            href = match.group(1).strip()
            if not href.startswith("https://"):
                col.error(
                    item_id,
                    f"{filename}:{lineno} contains non-HTTPS link {href!r}; only https:// links are allowed.",
                )


# ── Zero-private-reference & module-specific validators ──────────────────────


def _scan_payload_strings_generic(
    item_id: str, value: Any, path: str, col: ValidationCollector
) -> None:
    if isinstance(value, str):
        s = value.strip()
        if PRIVATE_BROKER_PREFIX_RE.match(s):
            col.error(item_id, f"Private broker/local symbol prefix forbidden at {path}: {value!r}")
        if LOCAL_PATH_RE.search(s):
            col.error(item_id, f"Local filesystem path forbidden at {path}: {value!r}")
        return
    if isinstance(value, dict):
        for k, v in value.items():
            _scan_payload_strings_generic(item_id, v, f"{path}.{k}", col)
        return
    if isinstance(value, list):
        for idx, item in enumerate(value):
            _scan_payload_strings_generic(item_id, item, f"{path}[{idx}]", col)


def _market_condition_to_formula(cond: dict[str, Any]) -> str:
    if "value" in cond and "rhs" not in cond and "lo" not in cond and "hi" not in cond:
        raise ValueError("Screener condition must use rhs or lo/hi instead of legacy value.")
    op = str(cond.get("op") or "").strip().lower()
    field = str(cond.get("field") or "").strip()
    if not field:
        raise ValueError("Screener condition requires a non-empty field.")
    if op not in MARKET_VALID_COND_OPS:
        raise ValueError(f"Unsupported screener condition operator {op!r}.")
    if op == "expr":
        return field
    if op == "between":
        lo = cond.get("lo")
        hi = cond.get("hi")
        if lo is None or hi is None:
            raise ValueError(f"Condition {field!r} between requires both lo and hi.")
        return f"({field}).between({lo!r}, {hi!r})"
    if op in ("in", "not in"):
        rhs = cond.get("rhs")
        if isinstance(rhs, (list, tuple, set)):
            vals = ", ".join(repr(x) for x in rhs)
            return f"({field}) {op} ({vals})"
        return f"({field}) {op} {rhs!r}"
    rhs = cond.get("rhs")
    if op in (">", ">=", "<", "<=") and rhs is None:
        raise ValueError(f"Condition {field!r} {op} requires rhs.")
    rhs_str = str(rhs) if isinstance(rhs, str) and field.lower() not in MARKET_TEXT_FIELDS else repr(rhs)
    return f"({field}) {op} ({rhs_str})"


def _validate_market_script_source(item_id: str, source: str, col: ValidationCollector) -> None:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        col.error(item_id, f"Screener script syntax error on line {exc.lineno or 1}: {exc.msg}")
        return

    found_header = False
    found_screen_fn = False
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "screen":
            found_screen_fn = True
        header_val_node: ast.expr | None = None
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "SCREEN":
                    header_val_node = node.value
                    break
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "SCREEN":
            header_val_node = node.value
        if header_val_node is not None:
            found_header = True
            try:
                header = ast.literal_eval(header_val_node)
            except (ValueError, SyntaxError, TypeError):
                col.error(item_id, "SCREEN header must be a static literal dict.")
                return
            if not isinstance(header, dict):
                col.error(item_id, "SCREEN header must be a dict.")
                return
            lookback = header.get("lookback_days", 260)
            if not isinstance(lookback, int) or isinstance(lookback, bool) or not (0 <= lookback <= 5000):
                col.error(item_id, "SCREEN.lookback_days must be an integer 0..5000.")
            fields = header.get("fields", [])
            if not isinstance(fields, list) or not all(isinstance(f, str) for f in fields):
                col.error(item_id, "SCREEN.fields must be a list of strings.")
            adjusted = header.get("adjusted", True)
            if not isinstance(adjusted, bool):
                col.error(item_id, "SCREEN.adjusted must be a boolean.")
            if "timeframe" in header and not isinstance(header["timeframe"], str):
                col.error(item_id, "SCREEN.timeframe must be a string.")

    if not found_header:
        col.error(item_id, "Market script screener should declare a top-level literal SCREEN = {...} header.")
    if not found_screen_fn:
        col.error(item_id, "Market script screener must define a top-level `def screen(m):` function.")


def _validate_market_item(
    item_id: str, category: str, payload: dict[str, Any], files_map: dict[str, str], col: ValidationCollector
) -> None:
    if category != "screener":
        col.error(item_id, f"Unsupported Market community category {category!r} (expected 'screener').")
        return

    mode = payload.get("mode")
    if mode not in MARKET_VALID_MODES:
        col.error(item_id, "Market screener payload.mode must be 'conditions', 'formula', or 'script'.")
        return

    scope = payload.get("scope")
    if not isinstance(scope, dict):
        col.error(item_id, "Market screener payload.scope must be an object.")
    else:
        if scope.get("kind") == "watchlist" or scope.get("watchlistId"):
            col.error(item_id, "Community screeners cannot reference a private watchlist.")
        if scope.get("kind") == "instruments" or scope.get("instruments") or scope.get("symbols"):
            col.error(item_id, "Community screeners must target a public market scope (not instruments/symbols).")
        raw_market = scope.get("market")
        if not isinstance(raw_market, str) or raw_market.strip().lower() not in MARKET_VALID_MARKETS:
            col.error(item_id, f"Unsupported or missing screener scope.market: {raw_market!r}.")

    for field_name in ("sortBy", "groupBy"):
        val = payload.get(field_name)
        if val is not None and (not isinstance(val, str) or not val.strip() or len(val) > 64):
            col.error(item_id, f"Invalid payload.{field_name}.")
    sort_dir = payload.get("sortDir")
    if sort_dir is not None and (not isinstance(sort_dir, str) or sort_dir.lower() not in MARKET_VALID_SORT_DIRS):
        col.error(item_id, "payload.sortDir must be 'asc' or 'desc'.")
    columns = payload.get("columns")
    if columns is not None:
        if (
            not isinstance(columns, list)
            or len(columns) > 50
            or any(not isinstance(c, str) or not c.strip() or len(c) > 64 for c in columns)
        ):
            col.error(item_id, "Invalid payload.columns list.")

    if mode == "conditions":
        conditions = payload.get("conditions")
        if not isinstance(conditions, list) or not conditions:
            col.error(item_id, "Conditions screener requires a non-empty payload.conditions list.")
            return
        parts: list[str] = []
        for idx, cond in enumerate(conditions):
            if not isinstance(cond, dict):
                col.error(item_id, f"payload.conditions[{idx}] must be an object.")
                return
            try:
                parts.append(_market_condition_to_formula(cond))
            except ValueError as exc:
                col.error(item_id, f"payload.conditions[{idx}]: {exc}")
                return
        compiled = " and ".join(f"({p})" for p in parts)
        try:
            ast.parse(compiled, mode="eval")
        except SyntaxError as exc:
            col.error(item_id, f"Compiled screener condition formula syntax error: {exc.msg}")
    elif mode == "formula":
        formula = payload.get("formula")
        if not isinstance(formula, str) or not formula.strip():
            col.error(item_id, "Formula screener requires a non-empty payload.formula string.")
            return
        try:
            ast.parse(formula.strip(), mode="eval")
        except SyntaxError as exc:
            col.error(item_id, f"Screener formula syntax error: {exc.msg}")
    else:  # script
        if files_map:
            if len(files_map) != 1:
                col.error(item_id, "Script screener must contain exactly one .py file under files/.")
                return
            rel_path, src = next(iter(files_map.items()))
            if Path(rel_path).suffix.lower() != ".py":
                col.error(item_id, f"Script screener file {rel_path!r} must have a .py extension.")
                return
        else:
            src = payload.get("script")
        if not isinstance(src, str) or not src.strip():
            col.error(item_id, "Script screener requires a non-empty Python script in files/ or payload.script.")
            return
        _validate_market_script_source(item_id, src, col)


def _scan_quant_strings(item_id: str, value: Any, path: str, col: ValidationCollector) -> None:
    if isinstance(value, str):
        if LIB_FORMULA_REF_RE.search(value):
            col.error(item_id, f"Quant item cannot reference private snapshot library ($lib.*) at {path}.")
        if PRIVATE_BROKER_PREFIX_RE.match(value.strip()):
            col.error(item_id, f"Quant item cannot reference private broker prefix at {path}: {value!r}")
        return
    if isinstance(value, dict):
        for k, v in value.items():
            _scan_quant_strings(item_id, v, f"{path}.{k}", col)
        return
    if isinstance(value, list):
        for idx, elem in enumerate(value):
            _scan_quant_strings(item_id, elem, f"{path}[{idx}]", col)


def _validate_quant_item(
    item_id: str, category: str, payload: dict[str, Any], files_map: dict[str, str], col: ValidationCollector
) -> None:
    if category == "notebook" or payload.get("kind") == "notebook":
        col.error(item_id, "Notebooks cannot be published as community items.")
        return
    if category not in QUANT_ALLOWED_KINDS:
        col.error(item_id, f"Unsupported Quant community category {category!r}.")
        return
    if payload.get("kind") is not None and payload.get("kind") != category:
        col.error(item_id, f"payload.kind ({payload.get('kind')!r}) does not match category ({category!r}).")

    for forbidden in QUANT_FORBIDDEN_TOP_KEYS:
        if payload.get(forbidden) is not None:
            col.error(item_id, f"Quant payload cannot include private reference field {forbidden!r}.")
    unknown = set(payload) - QUANT_ALLOWED_PAYLOAD_KEYS
    if unknown:
        col.error(item_id, f"Quant payload contains unsupported field(s): {', '.join(sorted(unknown))}.")

    data = payload.get("data")
    if data is not None:
        if not isinstance(data, dict):
            col.error(item_id, "Quant payload.data must be an object.")
        else:
            for forbidden in QUANT_FORBIDDEN_DATA_KEYS:
                if data.get(forbidden) is not None:
                    col.error(item_id, f"Quant payload.data cannot include private field {forbidden!r}.")
            candidates = data.get("candidates")
            if isinstance(candidates, dict):
                for forbidden in QUANT_FORBIDDEN_DATA_KEYS:
                    if candidates.get(forbidden) is not None:
                        col.error(item_id, f"Quant payload.data.candidates cannot include private field {forbidden!r}.")

    params = payload.get("params")
    if params is not None:
        if not isinstance(params, dict):
            col.error(item_id, "Quant payload.params must be an object.")
        else:
            fs = params.get("featureSet")
            if isinstance(fs, str) and fs.strip().lower() == "library":
                col.error(item_id, "Quant payload.params.featureSet cannot be 'library'.")
            for list_key in ("pool", "inputs"):
                seq = params.get(list_key)
                if isinstance(seq, list):
                    for idx, entry in enumerate(seq):
                        if not isinstance(entry, dict):
                            continue
                        for forbidden in ("strategyObjectId", "versionId"):
                            if entry.get(forbidden) is not None:
                                col.error(
                                    item_id,
                                    f"Quant payload.params.{list_key}[{idx}] cannot include {forbidden!r}.",
                                )
            for nested in ("signal", "allocation"):
                sub = params.get(nested)
                if isinstance(sub, dict):
                    for forbidden in ("versionId", "objectId"):
                        if sub.get(forbidden) is not None:
                            col.error(item_id, f"Quant payload.params.{nested} cannot include {forbidden!r}.")

    _scan_quant_strings(item_id, payload, "payload", col)

    mode = payload.get("mode")
    needs_code_entry = category == "strategy" or mode == "code"
    entry = payload.get("entry")
    effective_entry = entry or QUANT_DEFAULT_ENTRIES.get(category) if needs_code_entry else entry
    if effective_entry is not None and (needs_code_entry or files_map):
        if not isinstance(effective_entry, str) or effective_entry not in files_map:
            col.error(
                item_id,
                f"Quant item requires entry file {effective_entry!r} under files/.",
            )


def _validate_chart_item(
    item_id: str, category: str, payload: dict[str, Any], files_map: dict[str, str], col: ValidationCollector
) -> None:
    if category != "indicator":
        col.error(item_id, f"Unsupported Chart community category {category!r} (expected 'indicator').")
        return
    raw_slug = payload.get("slug") if isinstance(payload.get("slug"), str) and payload.get("slug").strip() else item_id
    slug = raw_slug.strip().lower().replace("-", "_")
    if not slug or not CHART_SLUG_RE.match(slug) or _is_windows_reserved(slug):
        col.error(item_id, f"Invalid Chart indicator slug {raw_slug!r}.")
    if not files_map:
        col.error(item_id, "Chart indicator must contain at least one source file under files/.")
        return
    for rel_path in files_map:
        ext = Path(rel_path).suffix.lower()
        if ext not in CHART_ALLOWED_EXTENSIONS:
            col.error(item_id, f"Chart indicator file {rel_path!r} has unsupported extension {ext!r}.")
    is_folder = payload.get("layout") == "folder" or len(files_map) > 1 or any("/" in p for p in files_map)
    if is_folder:
        if "main.py" not in files_map:
            col.error(item_id, "Multi-file Chart indicator package must contain files/main.py.")
    else:
        only_path = next(iter(files_map))
        if Path(only_path).suffix.lower() != ".py":
            col.error(item_id, "Single-file Chart indicator package must contain a .py file.")


# ── Git commit lookup ────────────────────────────────────────────────────────


def _git_item_commit(repo_root: Path, item_rel: str) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "log", "-1", "--format=%H", "--", item_rel],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            check=False,
        )
    except OSError:
        return None
    if proc.returncode != 0:
        return None
    sha = proc.stdout.strip()
    return sha if ITEM_COMMIT_RE.match(sha) else None


# ── Per-item discovery, validation, and build ────────────────────────────────


def _discover_preview(
    item_id: str, item_dir: Path, candidates: tuple[str, ...], label: str, col: ValidationCollector
) -> dict[str, Any] | None:
    found: list[Path] = []
    for name in candidates:
        p = item_dir / name
        if p.exists() or _is_link_or_junction(p):
            found.append(p)
    # Also detect forbidden SVG files explicitly
    svg_name = "preview.svg" if label == "preview" else "preview-light.svg"
    if (item_dir / svg_name).exists():
        col.error(item_id, f"{svg_name} is not allowed; previews must be PNG, JPEG, or WebP bitmaps.")
    if len(found) > 1:
        col.error(item_id, f"Multiple {label} files found ({', '.join(p.name for p in found)}); keep only one.")
        return None
    if not found:
        return None
    path = found[0]
    if _is_link_or_junction(path) or not path.is_file():
        col.error(item_id, f"{path.name} must be a regular file (no symlinks).")
        return None
    try:
        data = path.read_bytes()
    except OSError as exc:
        col.error(item_id, f"Unable to read {path.name}: {exc}")
        return None
    if len(data) == 0 or len(data) > MAX_PREVIEW_BYTES:
        col.error(item_id, f"{path.name} size ({len(data)} bytes) must be between 1 byte and 4 MiB.")
        return None
    if _detect_bitmap_format(data) is None:
        col.error(item_id, f"{path.name} does not have a valid PNG, JPEG, or WebP bitmap header (SVG is forbidden).")
        return None
    return {
        "path": f"items/{item_id}/{path.name}",
        "sha256": _sha256_hex(data),
        "size": len(data),
    }


def _discover_readmes(
    item_id: str, item_dir: Path, default_locale: str, col: ValidationCollector
) -> tuple[dict[str, dict[str, Any]], int]:
    readmes: dict[str, dict[str, Any]] = {}
    max_readme_size = 0

    for entry in sorted(item_dir.iterdir(), key=lambda p: p.name):
        if _is_link_or_junction(entry):
            col.error(item_id, f"Symlink/junction forbidden inside item directory: {entry.name}")
            continue
        if not entry.is_file():
            continue
        m = README_LOCALE_RE.match(entry.name)
        if m:
            loc = m.group(1)
        elif entry.name == "README.md":
            loc = default_locale
        else:
            continue

        if loc in readmes:
            col.error(item_id, f"Duplicate README for locale {loc!r} ({entry.name}).")
            continue
        res = _read_utf8_text(entry, item_id, entry.name, col)
        if res is None:
            continue
        raw, text = res
        _validate_safe_markdown(item_id, entry.name, text, col)
        max_readme_size = max(max_readme_size, len(raw))
        readmes[loc] = {
            "path": f"items/{item_id}/{entry.name}",
            "sha256": _sha256_hex(raw),
            "size": len(raw),
        }

    if not readmes:
        col.error(item_id, "Item must include at least one README (e.g., README.en.md).")
    elif default_locale and default_locale not in readmes:
        col.error(item_id, f"Missing README for defaultLocale {default_locale!r} (expected README.{default_locale}.md).")

    return dict(sorted(readmes.items())), max_readme_size


def _discover_files(
    item_id: str, item_dir: Path, col: ValidationCollector
) -> tuple[list[dict[str, Any]], dict[str, str], int]:
    files_dir = item_dir / "files"
    file_refs: list[dict[str, Any]] = []
    files_map: dict[str, str] = {}
    total_files_bytes = 0

    if not files_dir.exists() and not _is_link_or_junction(files_dir):
        return file_refs, files_map, 0
    if _is_link_or_junction(files_dir) or not files_dir.is_dir():
        col.error(item_id, "items/<id>/files must be a regular directory (no symlinks).")
        return file_refs, files_map, 0

    collected: list[tuple[str, Path]] = []
    for root, dirs, filenames in os.walk(files_dir, followlinks=False):
        root_path = Path(root)
        dirs.sort()
        for dname in list(dirs):
            dpath = root_path / dname
            if _is_link_or_junction(dpath):
                col.error(item_id, f"Symlink/junction directory forbidden: files/{dpath.relative_to(files_dir).as_posix()}")
                dirs.remove(dname)
            elif dname == "__pycache__":
                col.error(item_id, f"Forbidden cache directory inside files/: {dpath.relative_to(files_dir).as_posix()}")
                dirs.remove(dname)
        for fname in sorted(filenames):
            fpath = root_path / fname
            rel_posix = fpath.relative_to(files_dir).as_posix()
            if _is_link_or_junction(fpath):
                col.error(item_id, f"Symlink/junction file forbidden: files/{rel_posix}")
                continue
            path_err = _validate_item_rel_path(item_id, f"files/{rel_posix}", must_be_files=True)
            if path_err:
                col.error(item_id, path_err)
                continue
            collected.append((rel_posix, fpath))

    collected.sort(key=lambda pair: pair[0])
    for rel_posix, fpath in collected:
        res = _read_utf8_text(fpath, item_id, f"files/{rel_posix}", col)
        if res is None:
            continue
        raw, text = res
        if fpath.suffix.lower() == ".py":
            try:
                ast.parse(text, filename=rel_posix)
            except SyntaxError as exc:
                col.error(
                    item_id,
                    f"Python syntax error in files/{rel_posix}:{exc.lineno or 1}: {exc.msg}",
                )
        total_files_bytes += len(raw)
        files_map[rel_posix] = text
        file_refs.append({
            "path": f"items/{item_id}/files/{rel_posix}",
            "sha256": _sha256_hex(raw),
            "size": len(raw),
        })

    return file_refs, files_map, total_files_bytes


def _validate_and_build_item(
    repo_root: Path,
    item_dir: Path,
    *,
    item_commit_mode: str,
    min_platform_override: str | None,
    require_previews: bool,
    validate_only: bool,
    write_items_only: bool,
    allow_missing_item_json: bool,
    col: ValidationCollector,
) -> BuiltItem | None:
    folder_id = item_dir.name
    if not ITEM_ID_RE.match(folder_id):
        col.error(folder_id, "Item folder name must match ^[a-z0-9][a-z0-9-]{1,63}$.")
        return None
    if _is_link_or_junction(item_dir):
        col.error(folder_id, "Item directory must not be a symlink or junction.")
        return None

    meta_path = item_dir / "meta.json"
    if not meta_path.is_file():
        col.error(folder_id, "Missing meta.json.")
        return None
    meta_res = _read_utf8_text(meta_path, folder_id, "meta.json", col)
    if meta_res is None:
        return None
    try:
        meta = json.loads(meta_res[1])
    except ValueError as exc:
        col.error(folder_id, f"meta.json is not valid JSON: {exc}")
        return None
    if not isinstance(meta, dict):
        col.error(folder_id, "meta.json root must be a JSON object.")
        return None

    # ── Core index fields ────────────────────────────────────────────────────
    item_id = meta.get("id")
    if item_id != folder_id:
        col.error(folder_id, f"meta.json id ({item_id!r}) must match folder name ({folder_id!r}).")
        item_id = folder_id

    module_id = meta.get("module")
    category = meta.get("category")
    if not isinstance(module_id, str) or not module_id.strip():
        col.error(item_id, "meta.json is missing a non-empty 'module'.")
    if not isinstance(category, str) or not category.strip():
        col.error(item_id, "meta.json is missing a non-empty 'category'.")

    official = meta.get("official")
    if not isinstance(official, bool):
        col.error(item_id, "meta.json 'official' must be a boolean.")

    featured = meta.get("featured")
    if featured is not None and (not isinstance(featured, int) or isinstance(featured, bool) or featured < 0):
        col.error(item_id, "meta.json 'featured' must be null or a non-negative integer.")

    version = meta.get("version")
    if not _is_valid_semver(version):
        col.error(item_id, f"meta.json 'version' is not valid SemVer: {version!r}.")

    raw_min_platform = meta.get("minPlatformVersion")
    if not _is_valid_semver(raw_min_platform):
        col.error(item_id, f"meta.json 'minPlatformVersion' is not valid SemVer: {raw_min_platform!r}.")
    effective_min_platform = min_platform_override if min_platform_override is not None else raw_min_platform

    license_id = meta.get("license")
    if not isinstance(license_id, str) or not license_id.strip():
        col.error(item_id, "meta.json is missing a non-empty SPDX 'license'.")

    author = meta.get("author")
    author_clean: dict[str, str] = {"name": "", "github": ""}
    if not isinstance(author, dict):
        col.error(item_id, "meta.json 'author' must be an object with 'name' and 'github'.")
    else:
        a_name = author.get("name")
        a_gh = author.get("github")
        if not isinstance(a_name, str) or not a_name.strip():
            col.error(item_id, "meta.json 'author.name' must be a non-empty string.")
        if not isinstance(a_gh, str) or not GITHUB_HANDLE_RE.match(a_gh):
            col.error(item_id, f"meta.json 'author.github' is not a valid GitHub handle: {a_gh!r}.")
        else:
            author_clean = {"name": a_name.strip() if isinstance(a_name, str) else "", "github": a_gh}

    domains = meta.get("domains")
    if (
        not isinstance(domains, list)
        or not domains
        or any(not isinstance(d, str) or d not in VALID_DOMAINS for d in domains)
    ):
        col.error(item_id, f"meta.json 'domains' must be a non-empty list of {sorted(VALID_DOMAINS)}.")
    elif len(set(domains)) != len(domains):
        col.error(item_id, "meta.json 'domains' must not contain duplicates.")

    tags = meta.get("tags")
    if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
        col.error(item_id, "meta.json 'tags' must be a list of non-empty strings.")

    updated_at = meta.get("updatedAt")
    if not _is_valid_date(updated_at):
        col.error(item_id, f"meta.json 'updatedAt' must be a valid YYYY-MM-DD date: {updated_at!r}.")

    default_locale = meta.get("defaultLocale")
    locales_raw = meta.get("locales")
    locales_clean: dict[str, dict[str, str]] = {}
    if not isinstance(default_locale, str) or not default_locale.strip():
        col.error(item_id, "meta.json 'defaultLocale' must be a non-empty string.")
        default_locale = ""
    if not isinstance(locales_raw, dict) or not locales_raw:
        col.error(item_id, "meta.json 'locales' must be a non-empty object.")
    else:
        for loc_key, loc_val in locales_raw.items():
            if (
                not isinstance(loc_key, str)
                or not loc_key.strip()
                or not isinstance(loc_val, dict)
                or not isinstance(loc_val.get("title"), str)
                or not loc_val["title"].strip()
                or not isinstance(loc_val.get("summary"), str)
            ):
                col.error(item_id, f"meta.json 'locales.{loc_key}' must have non-empty 'title' and string 'summary'.")
            else:
                locales_clean[loc_key] = {"title": loc_val["title"], "summary": loc_val["summary"]}
        if default_locale and default_locale not in locales_clean:
            col.error(item_id, f"meta.json defaultLocale {default_locale!r} is missing from locales.")

    rule_snippet = meta.get("ruleSnippet")
    if rule_snippet is not None:
        if not isinstance(rule_snippet, str) or len(rule_snippet) > MAX_RULE_SNIPPET_LEN:
            col.error(item_id, f"meta.json 'ruleSnippet' must be a string <= {MAX_RULE_SNIPPET_LEN} characters.")

    # ── Detail fields (for item.json) ────────────────────────────────────────
    data_reqs = meta.get("dataRequirements", {})
    if not isinstance(data_reqs, dict) or any(
        not isinstance(k, str) or not isinstance(v, str) for k, v in data_reqs.items()
    ):
        col.error(item_id, "meta.json 'dataRequirements' must be an object mapping locale -> string.")
        data_reqs = {}

    extra_packages = meta.get("extraPackages", [])
    if not isinstance(extra_packages, list) or any(
        not isinstance(pkg, str) or not pkg.strip() for pkg in extra_packages
    ):
        col.error(item_id, "meta.json 'extraPackages' must be a list of non-empty strings.")
        extra_packages = []

    payload = meta.get("payload", {})
    if not isinstance(payload, dict):
        col.error(item_id, "meta.json 'payload' must be an object.")
        payload = {}

    methodology = meta.get("methodology")
    if methodology is not None:
        if not isinstance(methodology, dict):
            col.error(item_id, "meta.json 'methodology' must be null or an object.")
        else:
            for loc_key, meth in methodology.items():
                if not isinstance(loc_key, str) or not isinstance(meth, dict):
                    col.error(item_id, f"meta.json 'methodology.{loc_key}' must be an object.")
                    continue
                for req_k in ("universe", "period", "timeframe", "costs", "source"):
                    if not isinstance(meth.get(req_k), str):
                        col.error(item_id, f"meta.json 'methodology.{loc_key}.{req_k}' must be a string.")

    params = meta.get("params")
    if params is not None:
        if not isinstance(params, dict):
            col.error(item_id, "meta.json 'params' must be null or an object.")
        else:
            for loc_key, plist in params.items():
                if not isinstance(loc_key, str) or not isinstance(plist, list):
                    col.error(item_id, f"meta.json 'params.{loc_key}' must be a list.")
                    continue
                for idx, p_entry in enumerate(plist):
                    if not isinstance(p_entry, dict) or not all(
                        isinstance(p_entry.get(k), str) for k in ("name", "default", "description")
                    ):
                        col.error(
                            item_id,
                            f"meta.json 'params.{loc_key}[{idx}]' must have string name, default, and description.",
                        )

    # ── Files, READMEs, previews ─────────────────────────────────────────────
    readmes, max_readme_bytes = _discover_readmes(item_id, item_dir, default_locale, col)
    file_refs, files_map, total_files_bytes = _discover_files(item_id, item_dir, col)
    preview_ref = _discover_preview(item_id, item_dir, PREVIEW_DARK_CANDIDATES, "preview", col)
    preview_light_ref = _discover_preview(item_id, item_dir, PREVIEW_LIGHT_CANDIDATES, "previewLight", col)

    if require_previews and category != "screener":
        if preview_ref is None:
            col.error(item_id, "Missing dark preview bitmap (expected preview.webp).")
        if preview_light_ref is None:
            col.error(item_id, "Missing light preview bitmap (expected preview-light.webp).")

    # ── Zero-private-reference & module-specific checks ──────────────────────
    _scan_payload_strings_generic(item_id, payload, "payload", col)
    if module_id == "market":
        _validate_market_item(item_id, str(category or ""), payload, files_map, col)
    elif module_id == "quant":
        _validate_quant_item(item_id, str(category or ""), payload, files_map, col)
    elif module_id == "chart":
        _validate_chart_item(item_id, str(category or ""), payload, files_map, col)

    # ── Assemble canonical item.json ─────────────────────────────────────────
    item_doc: dict[str, Any] = {
        "id": item_id,
        "module": module_id,
        "category": category,
        "version": version,
        "dataRequirements": dict(data_reqs),
        "extraPackages": [p.strip() for p in extra_packages],
        "payload": payload,
        "files": file_refs,
    }
    if methodology is not None:
        item_doc["methodology"] = methodology
    if params is not None:
        item_doc["params"] = params

    item_json_bytes = _serialize_json_lf(item_doc)
    if len(item_json_bytes) > MAX_ITEM_TEXT_BYTES:
        col.error(item_id, f"Generated item.json exceeds 512 KB ({len(item_json_bytes)} bytes).")
    worst_bundle_bytes = len(item_json_bytes) + max_readme_bytes + total_files_bytes
    if worst_bundle_bytes > MAX_ITEM_TEXT_BYTES:
        col.error(
            item_id,
            f"Combined text bundle (item.json + README + files) is {worst_bundle_bytes} bytes, exceeding 512 KB limit.",
        )

    # In validate-only or no-write-items mode, verify committed item.json matches canonical output.
    if validate_only and not allow_missing_item_json:
        item_json_path = item_dir / "item.json"
        if not item_json_path.is_file():
            col.error(
                item_id,
                "Missing items/<id>/item.json; run 'python scripts/build_catalog.py --write-items-only' and commit it.",
            )
        else:
            existing = item_json_path.read_bytes()
            if existing != item_json_bytes:
                col.error(
                    item_id,
                    "items/<id>/item.json is out of date; run 'python scripts/build_catalog.py --write-items-only' and commit it.",
                )

    # ── Resolve itemCommit ───────────────────────────────────────────────────
    if item_commit_mode == "git":
        try:
            item_rel = item_dir.relative_to(repo_root).as_posix()
        except ValueError:
            item_rel = None
        resolved_commit = _git_item_commit(repo_root, item_rel) if item_rel is not None else None
        if resolved_commit is None:
            if validate_only or write_items_only:
                resolved_commit = PLACEHOLDER_COMMIT
                col.warn(
                    item_id,
                    "No git commit found for item directory; using placeholder commit for validation.",
                )
            else:
                col.error(
                    item_id,
                    f"Unable to determine git commit for {item_rel or str(item_dir)!r}. "
                    "Initialize/commit in git or pass --item-commit <40-hex> for local builds.",
                )
                resolved_commit = PLACEHOLDER_COMMIT
    else:
        resolved_commit = item_commit_mode

    detail_ref = {
        "path": f"items/{item_id}/item.json",
        "sha256": _sha256_hex(item_json_bytes),
        "size": len(item_json_bytes),
    }

    index_entry: dict[str, Any] = {
        "id": item_id,
        "module": module_id,
        "category": category,
        "official": official,
        "featured": featured,
        "version": version,
        "license": license_id,
        "minPlatformVersion": effective_min_platform,
        "author": author_clean,
        "domains": list(domains) if isinstance(domains, list) else [],
        "tags": list(tags) if isinstance(tags, list) else [],
        "updatedAt": updated_at,
        "defaultLocale": default_locale,
        "locales": locales_clean,
        "itemCommit": resolved_commit,
        "detail": detail_ref,
        "readmes": readmes,
        "preview": preview_ref,
        "previewLight": preview_light_ref,
        "ruleSnippet": rule_snippet,
    }

    return BuiltItem(
        item_id=item_id,
        item_dir=item_dir,
        index_entry=index_entry,
        item_doc=item_doc,
        item_json_bytes=item_json_bytes,
        meta_raw=meta,
    )


def _now_iso_utc() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate TALYX Community items, build items/<id>/item.json, and generate catalog/index.json."
    )
    parser.add_argument(
        "--validate-only",
        "--check",
        dest="validate_only",
        action="store_true",
        help="Validate all items without writing any files (also checks item.json freshness).",
    )
    parser.add_argument(
        "--write-items-only",
        action="store_true",
        help="Validate and write items/<id>/item.json without generating catalog/index.json.",
    )
    parser.add_argument(
        "--no-write-items",
        action="store_true",
        help="Do not rewrite items/<id>/item.json; verify committed item.json matches canonical bytes before writing index.json.",
    )
    parser.add_argument(
        "--allow-missing-item-json",
        action="store_true",
        help="With --validate-only, allow items/<id>/item.json to be absent or stale.",
    )
    parser.add_argument(
        "--item-commit",
        default="git",
        help="Commit SHA strategy: 'git' (default, per-item `git log -1`) or an explicit 40-hex commit SHA.",
    )
    parser.add_argument(
        "--min-platform",
        default=None,
        help="Optional SemVer version overriding minPlatformVersion across all items in the generated catalog.",
    )
    parser.add_argument(
        "--sync-meta",
        action="store_true",
        help="With --min-platform (and not --validate-only), also write the new minPlatformVersion into each items/<id>/meta.json.",
    )
    parser.add_argument(
        "--out-index",
        default="catalog/index.json",
        help="Output path for generated index.json (default: catalog/index.json).",
    )
    parser.add_argument(
        "--items-dir",
        default="items",
        help="Directory containing item folders (default: items).",
    )
    parser.add_argument(
        "--only",
        action="append",
        default=None,
        help="Optional item id to include (repeatable). Useful for validating or building a subset of items.",
    )
    parser.add_argument(
        "--require-previews",
        action="store_true",
        help="Require both preview (dark) and preview-light (light) bitmaps for every non-screener item.",
    )
    parser.add_argument(
        "--generated-at",
        default=None,
        help="Optional ISO-8601 UTC timestamp for index.json generatedAt.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    repo_root = Path(__file__).resolve().parent.parent

    if args.validate_only and args.write_items_only:
        print("Error: --validate-only and --write-items-only cannot be combined.", file=sys.stderr)
        return 2
    if args.write_items_only and args.no_write_items:
        print("Error: --write-items-only and --no-write-items cannot be combined.", file=sys.stderr)
        return 2
    if args.item_commit != "git" and not ITEM_COMMIT_RE.match(args.item_commit):
        print(
            f"Error: --item-commit must be 'git' or a 40-character lowercase hex SHA (got {args.item_commit!r}).",
            file=sys.stderr,
        )
        return 2
    if args.min_platform is not None and not _is_valid_semver(args.min_platform):
        print(f"Error: --min-platform is not a valid SemVer string: {args.min_platform!r}.", file=sys.stderr)
        return 2

    items_dir = Path(args.items_dir)
    if not items_dir.is_absolute():
        items_dir = repo_root / items_dir
    if not items_dir.is_dir():
        print(f"Error: items directory not found: {items_dir}", file=sys.stderr)
        return 1

    item_dirs = sorted(
        (p for p in items_dir.iterdir() if p.is_dir() and not p.name.startswith(".")),
        key=lambda p: p.name,
    )
    if args.only:
        wanted = set(args.only)
        found_names = {p.name for p in item_dirs}
        missing = sorted(wanted - found_names)
        if missing:
            print(f"Error: requested --only item(s) not found: {', '.join(missing)}", file=sys.stderr)
            return 1
        item_dirs = [p for p in item_dirs if p.name in wanted]
    if not item_dirs:
        print(f"Error: no item directories found under {items_dir}", file=sys.stderr)
        return 1

    col = ValidationCollector()
    built_items: list[BuiltItem] = []
    seen_ids: set[str] = set()

    for item_dir in item_dirs:
        built = _validate_and_build_item(
            repo_root,
            item_dir,
            item_commit_mode=args.item_commit,
            min_platform_override=args.min_platform,
            require_previews=args.require_previews,
            validate_only=args.validate_only or args.no_write_items,
            write_items_only=args.write_items_only,
            allow_missing_item_json=args.allow_missing_item_json and not args.no_write_items,
            col=col,
        )
        if built is not None:
            if built.item_id in seen_ids:
                col.error(built.item_id, "Duplicate item id.")
            else:
                seen_ids.add(built.item_id)
                built_items.append(built)

    generated_at = args.generated_at or _now_iso_utc()
    index_obj = {
        "schemaVersion": SCHEMA_VERSION,
        "generatedAt": generated_at,
        "items": [b.index_entry for b in built_items],
    }
    index_bytes = _serialize_json_lf(index_obj)
    if len(index_bytes) > MAX_INDEX_BYTES:
        col.error("_catalog", f"Generated index.json exceeds 4 MiB limit ({len(index_bytes)} bytes).")

    for warn in col.warnings:
        print(f"WARN  {warn}", file=sys.stderr)

    if not col.ok:
        for err in col.errors:
            print(f"ERROR {err}", file=sys.stderr)
        print(f"\nValidation failed with {len(col.errors)} error(s) across {len(item_dirs)} item(s).", file=sys.stderr)
        return 1

    if args.validate_only:
        print(f"OK: validated {len(built_items)} item(s) ({len(index_bytes)} bytes index).")
        return 0

    if not args.no_write_items:
        for b in built_items:
            if args.min_platform is not None and args.sync_meta:
                updated_meta = dict(b.meta_raw)
                updated_meta["minPlatformVersion"] = args.min_platform
                (b.item_dir / "meta.json").write_bytes(_serialize_json_lf(updated_meta))
            (b.item_dir / "item.json").write_bytes(b.item_json_bytes)

    if args.write_items_only:
        print(f"OK: wrote item.json for {len(built_items)} item(s).")
        return 0

    out_index = Path(args.out_index)
    if not out_index.is_absolute():
        out_index = repo_root / out_index
    out_index.parent.mkdir(parents=True, exist_ok=True)
    out_index.write_bytes(index_bytes)

    suffix = ""
    if args.min_platform is not None and not args.sync_meta:
        suffix = f" (minPlatformVersion overridden to {args.min_platform}; pass --sync-meta to update meta.json)"
    print(f"OK: built {len(built_items)} item(s) -> {out_index} ({len(index_bytes)} bytes){suffix}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
