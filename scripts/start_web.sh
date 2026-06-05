#!/usr/bin/env bash
# 启动 Web 界面（等价于 ./start.sh --no-open）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec bash "$ROOT/start.sh" --no-open "$@"
