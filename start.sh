#!/usr/bin/env bash
# 一键启动：初始化环境 + 启动 Web 测试界面
#
# 用法:
#   ./start.sh              # 启动 Web，macOS 自动打开浏览器
#   ./start.sh --port 9000    # 指定端口
#   ./start.sh --no-open      # 不自动打开浏览器
#   ./start.sh --verify       # 启动前先跑 pytest
#   ./start.sh --force        # 端口占用时强制重启
#
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=scripts/lib/setup.sh
source "$ROOT/scripts/lib/setup.sh"

PORT=8765
OPEN_BROWSER=1
RUN_VERIFY=0
FORCE_RESTART=0

usage() {
  sed -n '2,9p' "$0" | sed 's/^# \?//'
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help) usage ;;
    -p|--port) PORT="$2"; shift 2 ;;
    --no-open) OPEN_BROWSER=0; shift ;;
    --verify) RUN_VERIFY=1; shift ;;
    --force) FORCE_RESTART=1; shift ;;
    *) echo "未知参数: $1（使用 --help 查看帮助）" >&2; exit 1 ;;
  esac
done

port_pids() {
  lsof -i ":${PORT}" -sTCP:LISTEN -t 2>/dev/null || true
}

server_healthy() {
  curl -sf "http://127.0.0.1:${PORT}/api/health" >/dev/null 2>&1
}

stop_port_listeners() {
  local pids
  pids=$(port_pids)
  if [[ -n "$pids" ]]; then
    echo ">>> 停止占用 ${PORT} 端口的进程: ${pids//$'\n'/ }"
    kill $pids 2>/dev/null || true
    sleep 0.5
    pids=$(port_pids)
    if [[ -n "$pids" ]]; then
      kill -9 $pids 2>/dev/null || true
      sleep 0.3
    fi
  fi
}

ensure_port_available() {
  local pids
  pids=$(port_pids)
  [[ -z "$pids" ]] && return 0

  URL="http://127.0.0.1:${PORT}"

  if server_healthy; then
    if [[ "$FORCE_RESTART" -eq 1 ]]; then
      echo ">>> 检测到已有服务，--force 重启中…"
      stop_port_listeners
      return 0
    fi
    echo ""
    echo "  ✓ 服务已在运行: ${URL}"
    echo "  （若要重启请加 --force）"
    echo ""
    if [[ "$OPEN_BROWSER" -eq 1 ]] && command -v open &>/dev/null; then
      open "$URL" || true
    fi
    exit 0
  fi

  if [[ "$FORCE_RESTART" -eq 1 ]]; then
    echo ">>> 端口 ${PORT} 被占用，--force 清理中…"
    stop_port_listeners
    return 0
  fi

  echo "错误：端口 ${PORT} 已被占用（PID: ${pids//$'\n'/ }），且不是本服务。" >&2
  echo "  解决：./start.sh --force   或   ./start.sh --port 9000" >&2
  exit 1
}

setup_all

if [[ "$RUN_VERIFY" -eq 1 ]]; then
  echo ">>> [可选] 运行测试"
  cd "$SETUP_APP"
  PYTHONPATH=src "$SETUP_VENV/bin/pytest" tests/ -q --cov-fail-under=88
fi

ensure_port_available

echo ">>> [3/3] 启动 Web 服务"
URL="http://127.0.0.1:${PORT}"
echo ""
echo "  企业智能问答助手"
echo "  ─────────────────────────────"
echo "  访问地址: ${URL}"
echo "  固定日期: 2026-03-27"
echo "  停止服务: Ctrl+C"
echo ""

cd "$SETUP_APP"
export PYTHONPATH=src

if [[ "$OPEN_BROWSER" -eq 1 ]] && command -v open &>/dev/null; then
  ("$SETUP_VENV/bin/python" -m enterprise_qa.web --host 127.0.0.1 --port "$PORT" &
   SERVER_PID=$!
   sleep 1.2
   if kill -0 "$SERVER_PID" 2>/dev/null; then
     open "$URL" || true
     echo ">>> 已在浏览器打开 ${URL}"
     echo ""
     wait "$SERVER_PID"
   else
     wait "$SERVER_PID" || true
     exit 1
   fi)
else
  exec "$SETUP_VENV/bin/python" -m enterprise_qa.web --host 127.0.0.1 --port "$PORT"
fi
