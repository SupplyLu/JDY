#!/bin/bash
# JDY 后端启动脚本 (Linux/macOS)

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV_PYTHON="$PROJECT_ROOT/.venv/bin/python"

echo "=== JDY 后端启动 ==="
echo "项目目录: $PROJECT_ROOT"

if [ ! -f "$VENV_PYTHON" ]; then
  echo "错误: 虚拟环境不存在，请先运行 python install.py"
  exit 1
fi

cd "$PROJECT_ROOT"
"$VENV_PYTHON" -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
