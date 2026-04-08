#!/bin/bash
# JDY 前端启动脚本 (Linux/macOS)

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo "=== JDY 前端启动 ==="
echo "前端目录: $FRONTEND_DIR"

if [ ! -f "$FRONTEND_DIR/package.json" ]; then
  echo "错误: frontend 目录不存在"
  exit 1
fi

cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
  echo "node_modules 不存在，先安装依赖..."
  npm install
fi
npm run dev
