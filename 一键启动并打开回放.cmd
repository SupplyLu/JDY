@echo off
setlocal
set "ROOT=%~dp0"
set "WORKTREE=%ROOT%.worktrees\feature-algorithm-playback"
set "FRONTEND=%WORKTREE%\frontend"

echo === JDY 一键启动演示 ===

if not exist "%WORKTREE%" (
  echo 错误: 找不到工作树目录 %WORKTREE%
  pause
  exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ports = @(8000,3000,5173); foreach($port in $ports){ $pids = Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique; foreach($id in $pids){ Stop-Process -Id $id -Force -ErrorAction SilentlyContinue } }"

start "JDY Backend" cmd /k "cd /d ""%WORKTREE%"" && python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak >nul
start "JDY Frontend" cmd /k "cd /d ""%FRONTEND%"" && if not exist node_modules (call npm install) && call npm run dev"
timeout /t 6 /nobreak >nul
start "" "http://127.0.0.1:3000/playback"

echo 已启动：
echo   后端: http://localhost:8000
echo   前端: http://127.0.0.1:3000
echo   回放页: http://127.0.0.1:3000/playback
echo.
echo 可直接双击本脚本再次使用。
