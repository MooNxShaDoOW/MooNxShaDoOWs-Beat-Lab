@echo off
title Uninstall MooNxShaDoOW's Beat Lab
cd /d "%~dp0"
rem Same as Windows Settings > Apps > Installed apps > MooNxShaDoOW's Beat Lab > Uninstall.
if not exist ".venv\Scripts\pythonw.exe" (
  echo The Beat Lab's Python is already gone - you can delete this folder by hand - keep the beats folder if you want your beats.
  pause
  exit /b 0
)
if exist moved.bat call moved.bat
start "" ".venv\Scripts\pythonw.exe" "%~dp0uninstall.py"
