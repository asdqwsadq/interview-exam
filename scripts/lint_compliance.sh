#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/enterprise-qa/src"

echo "=== 检查 SQL 拼接 ==="
if rg -n 'f["'\''"].*SELECT|\.format\(.*SELECT' "$SRC" 2>/dev/null; then
  echo "FAIL: 发现可能的 SQL 拼接"
  exit 1
fi

echo "=== 检查 Named Query 注册 ==="
if ! rg -q 'QUERIES' "$SRC/enterprise_qa/db/queries.py"; then
  echo "FAIL: 缺少 Named Query 注册"
  exit 1
fi

echo "=== OK ==="
