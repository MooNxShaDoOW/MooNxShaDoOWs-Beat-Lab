@echo off
rem Starts the app without the .exe (same thing, with a console window - handy if something goes wrong).
cd /d "%~dp0.."
if exist moved.bat call moved.bat
start "" "http://127.0.0.1:8765/"
".venv\Scripts\python.exe" "%~dp0studio_app.py" --port=8765
pause
