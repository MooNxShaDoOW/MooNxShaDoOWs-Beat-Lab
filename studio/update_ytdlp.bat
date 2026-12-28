@echo off
title Update the YouTube downloader (yt-dlp)
echo Updating yt-dlp (YouTube changes often; old versions stop downloading) ...
echo.
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
set "UV=%~dp0runtime\uv.exe"
if not exist "%UV%" set "UV=%USERPROFILE%\.local\bin\uv.exe"
rem the studio's Python was made with uv (no pip inside): uv updates it
if exist "%UV%" (
  "%UV%" pip install --upgrade-package yt-dlp --upgrade-package yt-dlp-ejs "yt-dlp[default]" --python "%PY%"
  if not errorlevel 1 goto ok
)
rem no uv: give the environment its own pip once, then update
"%PY%" -m pip --version >nul 2>&1 || "%PY%" -m ensurepip --upgrade
"%PY%" -m pip install --upgrade "yt-dlp[default]"
if errorlevel 1 goto fail
:ok
echo.
"%PY%" -m yt_dlp --version
echo yt-dlp is up to date.
pause
exit /b 0
:fail
echo.
echo Update failed. Send a screenshot of this window to Claude.
pause
exit /b 1
