#!/usr/bin/env bash
# 公共环境初始化：数据库 + venv + 依赖
set -euo pipefail

setup_root() {
  SETUP_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
  SETUP_DATA="$SETUP_ROOT/enterprise-qa-data"
  SETUP_APP="$SETUP_ROOT/enterprise-qa"
  SETUP_VENV="$SETUP_APP/.venv"
}

setup_require_python() {
  if ! command -v python3 &>/dev/null; then
    echo "错误：未找到 python3，请先安装 Python 3.10+" >&2
    exit 1
  fi
}

setup_database() {
  echo ">>> [1/3] 初始化数据库"
  cd "$SETUP_DATA"
  chmod +x init_db.sh
  bash init_db.sh
}

setup_venv() {
  echo ">>> [2/3] 准备 Python 环境"
  cd "$SETUP_APP"
  if [[ ! -d "$SETUP_VENV" ]]; then
    python3 -m venv "$SETUP_VENV"
    echo "    已创建虚拟环境 .venv"
  fi
  "$SETUP_VENV/bin/pip" install -q -r requirements.txt
  export PYTHONPATH=src
}

setup_all() {
  setup_root
  setup_require_python
  setup_database
  setup_venv
}
