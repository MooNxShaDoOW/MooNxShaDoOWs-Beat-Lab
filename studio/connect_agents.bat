@echo off
title MooNxShaDoOW's Beat Lab - connect AI apps
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" "%~dp0connect_agents.py" %*
echo.
pause
