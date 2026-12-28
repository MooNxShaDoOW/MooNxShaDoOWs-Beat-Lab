@echo off
rem The folder was moved or renamed after Setup: Python's starters still point at the old place. moved.py puts them right
rem (nothing is downloaded or deleted). Does nothing when all is well.
cd /d "%~dp0"
if not exist ".venv\pyvenv.cfg" exit /b 0
".venv\Scripts\python.exe" -c "" >nul 2>nul
if not errorlevel 1 exit /b 0
for /d %%P in ("runtime\uv_python\cpython-3.11.*") do if exist "%%~P\python.exe" "%%~P\python.exe" -I moved.py
exit /b 0
