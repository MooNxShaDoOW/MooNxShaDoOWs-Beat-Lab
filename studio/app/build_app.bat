@echo off
title Build ShaDoOWs Studio.exe
echo Builds "ShaDoOWs Studio.exe" - its own native window (no browser) - with the C# compiler that comes with
echo Windows, and puts a shortcut on your Desktop and in the Start menu. The first build fetches Microsoft's free
echo WebView2 SDK (about 10 MB, from nuget.org) once.
echo.
cd /d "%~dp0"
set CSC=%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe
if not exist "%CSC%" set CSC=%WINDIR%\Microsoft.NET\Framework\v4.0.30319\csc.exe
if not exist "%CSC%" (
  echo The Windows C# compiler wasn't found. You can still start the app with start_app.bat.
  if /i not "%1"=="nopause" pause
  exit /b 1
)
"%~dp0..\.venv\Scripts\python.exe" "%~dp0launcher\get_webview2.py"
if errorlevel 1 (
  echo Couldn't get the WebView2 SDK - check the internet and run this again.
  if /i not "%1"=="nopause" pause
  exit /b 1
)
"%CSC%" /nologo /target:winexe /optimize+ /platform:x64 /out:"ShaDoOWs Studio.exe" /win32icon:app.ico /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.dll /r:"Microsoft.Web.WebView2.Core.dll" /r:"Microsoft.Web.WebView2.WinForms.dll" "launcher\Launcher.cs"
if errorlevel 1 (
  echo Build failed - see the message above.
  if /i not "%1"=="nopause" pause
  exit /b 1
)
echo Built: %~dp0ShaDoOWs Studio.exe
echo.
rem shortcuts (Desktop + Start menu) via Windows Script Host - no PowerShell
set VBS=%TEMP%\aims_shortcut.vbs
> "%VBS%" echo Set sh = CreateObject("WScript.Shell")
>> "%VBS%" echo Set fso = CreateObject("Scripting.FileSystemObject")
>> "%VBS%" echo For Each where In Array(sh.SpecialFolders("Desktop"), sh.SpecialFolders("Programs"))
>> "%VBS%" echo   old = where ^& "\ShaDoOW's Studio.lnk"
>> "%VBS%" echo   If fso.FileExists(old) Then
>> "%VBS%" echo     If LCase(sh.CreateShortcut(old).TargetPath) = LCase("%~dp0ShaDoOWs Studio.exe") Then fso.DeleteFile old
>> "%VBS%" echo   End If
>> "%VBS%" echo   Set s = sh.CreateShortcut(where ^& "\MooNxShaDoOW's Beat Lab.lnk")
>> "%VBS%" echo   s.TargetPath = "%~dp0ShaDoOWs Studio.exe"
>> "%VBS%" echo   s.WorkingDirectory = "%~dp0"
>> "%VBS%" echo   s.IconLocation = "%~dp0app.ico"
>> "%VBS%" echo   s.Description = "MooNxShaDoOW's Beat Lab"
>> "%VBS%" echo   s.Save
>> "%VBS%" echo Next
cscript //nologo "%VBS%"
del "%VBS%" 2>nul
echo Shortcuts added to your Desktop and Start menu.
echo.
if exist "%~dp0window_profile" echo (the old browser-window profile in "window_profile" isn't used anymore - you can delete it)
echo Done. Open "MooNxShaDoOW's Beat Lab" from the Desktop.
if /i not "%1"=="nopause" pause
