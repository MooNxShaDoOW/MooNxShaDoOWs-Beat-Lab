@echo off
title MooNxShaDoOW's Beat Lab - Setup
cd /d "%~dp0"
rem Opens the setup window. The first time it gets the small tools the window needs (uv + Python, about 1 minute).
if exist ".venv\Scripts\pythonw.exe" goto gui
echo ==========================================================================
echo   MooNxShaDoOW's Beat Lab - Setup
echo   Getting ready (about a minute) - the setup window opens next.
echo ==========================================================================
set "NVSMI=nvidia-smi"
where nvidia-smi >nul 2>nul || set "NVSMI=%WINDIR%\System32\nvidia-smi.exe"
"%NVSMI%" >nul 2>nul
if errorlevel 1 (
  echo.
  echo No NVIDIA graphics card or driver was found.
  echo MooNxShaDoOW's Beat Lab needs an NVIDIA GPU - its AI ears and the vocal separator run on it.
  echo If you have one, install the driver from nvidia.com/drivers and run Setup again.
  pause
  exit /b 1
)
echo "%~dp0" | find /i "\AppData\Local\Temp\" >nul
if not errorlevel 1 (
  echo.
  echo This is running from inside the zip file. Right-click the zip, choose Extract All, then run Setup
  echo from the extracted folder.
  pause
  exit /b 1
)
if not exist "%SystemRoot%\System32\curl.exe" goto oldwin
if not exist "%SystemRoot%\System32\tar.exe" goto oldwin
if not exist runtime mkdir runtime
rem tar -m: Windows' tar can fail on restoring file dates although the files are fine - so success is judged
rem by uv.exe being there, not by tar's exit code
if not exist "runtime\uv.exe" (
  "%SystemRoot%\System32\curl.exe" -L --fail --retry 3 --silent --show-error -o "runtime\uv.zip" "https://github.com/astral-sh/uv/releases/download/0.14.0/uv-x86_64-pc-windows-msvc.zip"
  if errorlevel 1 goto net
  "%SystemRoot%\System32\certutil.exe" -hashfile "runtime\uv.zip" SHA256 | "%SystemRoot%\System32\findstr.exe" /i /c:"4599e5fcab7f4eb1c1524c2ead0a95f825971b5d32015cdc22477193b4b7e27f" >nul
  if errorlevel 1 goto wrongfile
  "%SystemRoot%\System32\tar.exe" -m -xf "runtime\uv.zip" -C runtime
  if not exist "runtime\uv.exe" goto net
  del "runtime\uv.zip"
)
rem Python is unpacked with a folder link (a junction) - FAT32 / exFAT drives (USB disks, some external drives) can't make
rem those, so on such a drive Python goes to this user's AppData instead (the rest still installs here)
set "PYDIR=%~dp0runtime\uv_python"
set "NOJUNCTION="
if exist "runtime\_jtest" rmdir "runtime\_jtest"
mklink /J "runtime\_jtest" "runtime" >nul 2>nul
if not exist "runtime\_jtest" set "NOJUNCTION=1"
if exist "runtime\_jtest" rmdir "runtime\_jtest"
if defined NOJUNCTION set "PYDIR=%LOCALAPPDATA%\MooNxShaDoOWsBeatLab\uv_python"
if defined NOJUNCTION echo   This drive is FAT32 / exFAT - Python goes to %LOCALAPPDATA%\MooNxShaDoOWsBeatLab instead.
if defined NOJUNCTION echo FAT32 or exFAT drive - Python is in AppData\Local\MooNxShaDoOWsBeatLab\uv_python>"runtime\python_dir.txt"
if not defined NOJUNCTION if exist "runtime\python_dir.txt" del "runtime\python_dir.txt"
set "UV_PYTHON_INSTALL_DIR=%PYDIR%"
set "UV_CACHE_DIR=%~dp0runtime\uv_cache"
set "UV_NATIVE_TLS=1"
set "UV_LINK_MODE=copy"
"runtime\uv.exe" venv .venv --python 3.11
if errorlevel 1 goto net
:gui
".venv\Scripts\python.exe" -c "import tkinter" >nul 2>nul
if errorlevel 1 (
  echo The setup window can't open on this PC - using the text installer instead.
  ".venv\Scripts\python.exe" install.py
  pause
  exit /b 0
)
start "" ".venv\Scripts\pythonw.exe" "%~dp0setup_gui.py"
exit /b 0
:oldwin
echo.
echo This Windows is missing curl and tar - they come with Windows 10 version 1803 or newer and Windows 11.
echo Update Windows (Settings, Windows Update), then double-click Setup again.
pause
exit /b 1
:wrongfile
del "runtime\uv.zip" >nul 2>nul
echo.
echo The downloaded setup tool is not the expected file (its SHA-256 fingerprint is different), so nothing of it was used.
echo Usually the download was damaged: double-click Setup.bat again. If it keeps happening, please report it on GitHub.
pause
exit /b 1
:net
echo.
echo Couldn't download - check the internet connection and double-click Setup.bat again.
pause
exit /b 1
