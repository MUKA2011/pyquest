#!/usr/bin/env bash
# Start the PyQuest local server (macOS / Linux). Windows users: double-click
# 启动网页.bat (or start.bat).
set -euo pipefail
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  exec python3 tools/serve.py "$@"
fi
if command -v python >/dev/null 2>&1; then
  exec python tools/serve.py "$@"
fi
if command -v node >/dev/null 2>&1; then
  exec node tools/serve.mjs "$@"
fi

echo "未找到 Python 3 或 Node.js。请安装其中一个，或使用任意本地静态 HTTP 服务器打开本目录。" >&2
exit 1
