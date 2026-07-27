@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" (
  echo Run BUILD_WINDOWS.cmd first.
  pause
  exit /b 1
)
call ".venv\Scripts\activate.bat"
python PvZVSBot.py
if errorlevel 1 pause
