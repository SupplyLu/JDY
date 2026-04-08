@echo off
setlocal
set "PROJECT_ROOT=%~dp0"
set "FRONTEND_DIR=%PROJECT_ROOT%frontend"

echo === JDY 前端启动 ===
echo 前端目录: %FRONTEND_DIR%

if not exist "%FRONTEND_DIR%\package.json" (
  echo 错误: frontend 目录不存在
  pause
  exit /b 1
)

REM 停止占用 5173 端口的进程
powershell -NoProfile -ExecutionPolicy Bypass -Command "$pids = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique; foreach($id in $pids){ Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }"

cd /d "%FRONTEND_DIR%"
if not exist node_modules (
  echo node_modules 不存在，先安装依赖...
  call npm install
)
call npm run dev
