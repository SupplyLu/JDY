@echo off
setlocal
set "PROJECT_ROOT=%~dp0"

echo === JDY 一键启动 ===
echo 项目目录: %PROJECT_ROOT%

REM 停止占用端口的进程
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ports = @(8000, 5173); foreach($port in $ports){ $pids = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique; foreach($id in $pids){ Stop-Process -Id $id -Force -ErrorAction SilentlyContinue } }"

REM 启动后端
start "JDY Backend" cmd /k "cd /d "%PROJECT_ROOT%" && .venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000"

REM 等待后端启动
timeout /t 3 /nobreak >nul

REM 启动前端
start "JDY Frontend" cmd /k "cd /d "%PROJECT_ROOT%frontend" && if not exist node_modules (call npm install) && call npm run dev"

REM 等待前端启动
timeout /t 5 /nobreak >nul

echo.
echo 已启动：
echo   后端: http://localhost:8000
echo   前端: http://localhost:5173
echo   API文档: http://localhost:8000/docs
echo.
echo 可直接双击本脚本再次使用。
pause
