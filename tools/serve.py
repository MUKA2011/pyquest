#!/usr/bin/env python3
"""Serve the PyQuest static site locally.

Usage:
    python tools/serve.py                 # opens http://127.0.0.1:8765/
    python tools/serve.py --port 9000
    python tools/serve.py --no-open

The Pyodide runtime is loaded from ./vendor, so no internet connection is
needed.  A local HTTP server is required because browsers refuse to load
WebAssembly and ES modules from file:// URLs.
"""
from __future__ import annotations

import argparse
import errno
import functools
import http.server
import os
import pathlib
import sys
import threading
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parents[1]

MIME_OVERRIDES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".wasm": "application/wasm",
    ".zip": "application/zip",
    ".svg": "image/svg+xml",
    ".md": "text/markdown; charset=utf-8",
    ".py": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
}


class PyQuestHTTPServer(http.server.ThreadingHTTPServer):
    # The stdlib default (SO_REUSEADDR) lets two servers bind the same port on
    # Windows, which makes the port fallback silently collide. Turn it off so
    # the launcher can reliably move to the next free port.
    allow_reuse_address = False
    allow_reuse_port = False
    daemon_threads = True


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        **MIME_OVERRIDES,
    }

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def log_message(self, fmt: str, *args: object) -> None:
        if getattr(self.server, "verbose", False):
            super().log_message(fmt, *args)


def main() -> int:
    parser = argparse.ArgumentParser(description="PyQuest local static server")
    parser.add_argument("--port", type=int, default=8765, help="preferred port (default: 8765)")
    parser.add_argument("--no-open", action="store_true", help="do not open the browser automatically")
    parser.add_argument("--verbose", action="store_true", help="log every HTTP request")
    args = parser.parse_args()

    host = "127.0.0.1"
    port = args.port
    server = None
    while port < args.port + 50:
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        try:
            server = PyQuestHTTPServer((host, port), handler)
            server.verbose = args.verbose
            break
        except OSError as exc:
            if exc.errno not in (errno.EADDRINUSE, errno.EACCES, 10048, 10013):
                raise
            port += 1

    if server is None:
        print("没有找到可用的本地端口，请关闭占用端口的程序后重试。", file=sys.stderr)
        return 1

    url = f"http://{host}:{port}/"
    print("", flush=True)
    print("  PyQuest · Python 百关闯关", flush=True)
    print("  ────────────────────────────────────────────", flush=True)
    print(f"  本地地址：{url}", flush=True)
    print("  离线运行：Python 引擎和关卡数据都来自本文件夹。", flush=True)
    print("  结束服务：在此窗口按 Ctrl + C。", flush=True)
    print("", flush=True)

    no_open = args.no_open or bool(os.environ.get("PYQUEST_NO_OPEN"))
    if not no_open:
        threading.Timer(0.35, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  服务已停止。")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
