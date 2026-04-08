#!/bin/bash
# JDY 一键启动脚本 (Linux/macOS)

PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "=== JDY 一键启动 ==="
echo "项目目录: $PROJECT_ROOT"

# 启动后端（后台运行）
cd "$PROJECT_ROOT"
"$PROJECT_ROOT/.venv/bin/python" -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "后端 PID: $BACKEND_PID"

# 等待后端启动
sleep 3

# 启动前端（后台运行）
cd "$PROJECT_ROOT/frontend"
if [ ! -d "node_modules" ]; then
  echo "安装前端依赖..."
  npm install
fi
npm run dev &
FRONTEND_PID=$!
echo "前端 PID: $FRONTEND_PID"

echo ""
echo "已启动："
echo "  后端: http://localhost:8000"
echo "  前端: http://localhost:5173"
echo "  API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止所有服务"

# 等待用户中断
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait
