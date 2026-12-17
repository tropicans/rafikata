@echo off
cd /d "%~dp0"
docker compose up -d --build || goto end
echo RafiKata - http://127.0.0.1:18826
set "PY=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" set "PY=python"
echo LAN - http://10.0.42.217:18826
"%PY%" lan.py
:end
pause

