@echo off
title MooNxShaDoOW's Beat Lab - tests
echo Runs the studio's tests: song forms, the composer, the router in 15 languages, the code rules.
echo No GPU, no internet, nothing in your beats or logs is touched. About half a minute.
echo.
cd /d "%~dp0"
set "PY=%~dp0.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -m unittest discover -s tests -v
if errorlevel 1 (
  echo.
  echo SOME TESTS FAILED - send a screenshot of this window.
) else (
  echo.
  echo ALL TESTS PASSED.
)
if /i not "%1"=="nopause" pause
