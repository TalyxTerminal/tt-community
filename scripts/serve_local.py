#!/usr/bin/env python3
"""Local loopback HTTP server for previewing `tt-community` directly inside TALYX.

Serves:
  - GET/HEAD /catalog/index.json              -> local `catalog/index.json` (with ETag & 304)
  - GET/HEAD /<40-hex-commit>/items/<relpath> -> local `items/<relpath>`    (with ETag & 304)

Usage:
  python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000
  python scripts/serve_local.py
  # Then start TALYX with:
  #   TALYX_COMMUNITY_FEED=http://127.0.0.1:18987
"""

from __future__ import annotations

import argparse
import hashlib
import mimetypes
import re
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

COMMIT_ITEM_PATH_RE = re.compile(r"^/([0-9a-f]{40})/items/([A-Za-z0-9_./-]+)$")
ALLOWED_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost"})

CONTENT_TYPES = {
    ".json": "application/json; charset=utf-8",
    ".md": "text/markdown; charset=utf-8",
    ".py": "text/x-python; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".webp": "image/webp",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


def _is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction and is_junction())


def _etag_matches(header_value: str | None, current_etag: str) -> bool:
    if not header_value:
        return False
    for raw_part in header_value.split(","):
        token = raw_part.strip()
        if token == "*":
            return True
        if token.startswith("W/"):
            token = token[2:].strip()
        if token == current_etag:
            return True
    return False


def _content_type_for(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in CONTENT_TYPES:
        return CONTENT_TYPES[ext]
    guessed, _ = mimetypes.guess_type(path.name)
    return guessed or "application/octet-stream"


def make_handler(repo_root: Path, index_path: Path) -> type[BaseHTTPRequestHandler]:
    items_root = (repo_root / "items").resolve()

    class CommunityLocalHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def _resolve_target(self) -> Path | None:
            parsed = urlsplit(self.path)
            raw_path = unquote(parsed.path)
            if raw_path == "/catalog/index.json":
                return index_path if index_path.is_file() else None
            match = COMMIT_ITEM_PATH_RE.match(raw_path)
            if not match:
                return None
            rel = match.group(2)
            if "\\" in rel or ".." in rel.split("/") or "//" in rel or rel.startswith("/") or rel.endswith("/"):
                return None
            cur = items_root
            for part in rel.split("/"):
                if not part or part in (".", ".."):
                    return None
                cur = cur / part
                if _is_link_or_junction(cur):
                    return None
            resolved = cur.resolve()
            if not resolved.is_relative_to(items_root) or not resolved.is_file():
                return None
            return resolved

        def _serve(self, *, send_body: bool) -> None:
            target = self._resolve_target()
            if target is None:
                body = b"Not Found\n"
                self.send_response(HTTPStatus.NOT_FOUND)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if send_body:
                    self.wfile.write(body)
                return

            try:
                data = target.read_bytes()
            except OSError:
                body = b"Internal Server Error\n"
                self.send_response(HTTPStatus.INTERNAL_SERVER_ERROR)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                if send_body:
                    self.wfile.write(body)
                return

            etag = f'"{hashlib.sha256(data).hexdigest()[:32]}"'
            if _etag_matches(self.headers.get("If-None-Match"), etag):
                self.send_response(HTTPStatus.NOT_MODIFIED)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return

            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", _content_type_for(target))
            self.send_header("Content-Length", str(len(data)))
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            if send_body:
                self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            self._serve(send_body=True)

        def do_HEAD(self) -> None:  # noqa: N802
            self._serve(send_body=False)

        def log_message(self, format: str, *args: object) -> None:
            sys.stderr.write(f"[tt-community] {self.address_string()} - {format % args}\n")

    return CommunityLocalHandler


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve local tt-community catalog for TALYX.")
    parser.add_argument("--host", default="127.0.0.1", help="Loopback bind host (127.0.0.1 or localhost).")
    parser.add_argument("--port", type=int, default=18987, help="Port to listen on (default: 18987).")
    parser.add_argument(
        "--index",
        default="catalog/index.json",
        help="Path to local built index.json (default: catalog/index.json).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.host not in ALLOWED_LOOPBACK_HOSTS:
        print(
            f"Error: --host must be 127.0.0.1 or localhost (TALYX_COMMUNITY_FEED only accepts loopback; got {args.host!r}).",
            file=sys.stderr,
        )
        return 2
    if not (1 <= args.port <= 65535):
        print(f"Error: --port must be 1..65535 (got {args.port}).", file=sys.stderr)
        return 2

    repo_root = Path(__file__).resolve().parent.parent
    index_path = Path(args.index)
    if not index_path.is_absolute():
        index_path = repo_root / index_path
    if not index_path.is_file():
        print(
            f"Error: catalog index not found at {index_path}.\n"
            "Run `python scripts/build_catalog.py --item-commit 0000000000000000000000000000000000000000` first.",
            file=sys.stderr,
        )
        return 1

    handler_cls = make_handler(repo_root, index_path.resolve())
    server = ThreadingHTTPServer((args.host, args.port), handler_cls)
    base_url = f"http://{args.host}:{args.port}"
    print(f"Serving tt-community catalog at {base_url}")
    print(f"  Index: {index_path.resolve()}")
    print(f"  TALYX: TALYX_COMMUNITY_FEED={base_url}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
