@echo off
setlocal
cd /d "%~dp0"
title VoiceDesk - local voice editor
echo VoiceDesk for Windows 10/11 x64
echo Keep this window open while you use the editor.
if exist ".venv\Scripts\python.exe" goto setup
py -3.12 -c "import sys; assert sys.maxsize > 2**32" >nul 2>&1
if not errorlevel 1 goto pylauncher
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" goto localpython
echo.
echo Python 3.12 is required. This will use Microsoft WinGet to install it for your account.
choice /M "Install Python 3.12"
if errorlevel 2 goto needpython
winget install -e --id Python.Python.3.12 --scope user --source winget
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" goto localpython
goto needpython
:localpython
"%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv
if errorlevel 1 goto failed
goto setup
:pylauncher
py -3.12 -m venv .venv
if errorlevel 1 goto failed
:setup
set "PY=.venv\Scripts\python.exe"
if exist ".venv\core.ok" goto speech
echo Installing the audio processor. Allow a few minutes.
"%PY%" -m pip install --only-binary=:all: -r core.txt
if errorlevel 1 goto failed
echo ready>.venv\core.ok
:speech
if exist ".venv\speech.ok" goto start
echo Installing English voices and transcription. Polish works even if this step fails.
"%PY%" -m pip install --only-binary=:all: -r extra.txt
if errorlevel 1 goto start
echo ready>.venv\speech.ok
:start
"%PY%" app.py
if errorlevel 1 goto failed
exit /b 0
:needpython
echo Install Python 3.12 x64 with the Python launcher, then double-click Start VoiceDesk again.
echo https://www.python.org/downloads/release/python-31210/
pause
exit /b 1
:failed
echo Could not start. Check your connection and read START HERE.txt.
pause
exit /b 1
