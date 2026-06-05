#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo ">>> L1 初始化数据库"
cd "$ROOT/enterprise-qa-data"
bash init_db.sh

echo ">>> L2+L3 运行测试"
cd "$ROOT/enterprise-qa"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt
PYTHONPATH=src .venv/bin/pytest tests/ -v --cov=src/enterprise_qa --cov-report=term-missing --cov-fail-under=88

echo ">>> L4 合规扫描"
bash "$ROOT/scripts/lint_compliance.sh"

echo ">>> L5 Smoke"
cd "$ROOT/enterprise-qa"
PYTHONPATH=src .venv/bin/python -m enterprise_qa "张三的部门是什么？"
PYTHONPATH=src .venv/bin/python -m enterprise_qa "查一下 EMP-999"

echo ">>> 全部验收通过"
