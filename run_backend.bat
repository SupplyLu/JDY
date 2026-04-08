@echo off
setlocal
set "PROJECT_ROOT=%~dp0"
set "VENV_PYTHON=%PROJECT_ROOT%.venv\Scripts\python.exe"

echo === JDY 后端启动 ===
echo 项目目录: %PROJECT_ROOT%

if not exist "%VENV_PYTHON%" (
  echo 错误: 虚拟环境不存在，请先运行 install.py
  pause
  exit /b 1
)

REM 停止占用 8000 端口的进程
powershell -NoProfile -ExecutionPolicy Bypass -Command "$pids = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique; foreach($id in $pids){ Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }"

cd /d "%PROJECT_ROOT%"
"%VENV_PYTHON%" -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
