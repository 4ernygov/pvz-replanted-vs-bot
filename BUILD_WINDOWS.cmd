@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title PvZ Replanted VS Bot v0.1.0 - Windows Build

set "PYTHONUTF8=1"
set "PIP_DISABLE_PIP_VERSION_CHECK=1"
set "HTTP_PROXY="
set "HTTPS_PROXY="
set "ALL_PROXY="
set "PIP_PROXY="

echo ============================================================
echo PvZ Replanted VS Bot v0.1.0
echo Windows build
echo ============================================================
echo.

where py >nul 2>nul
if errorlevel 1 goto no_python

py -3.12 --version >nul 2>nul
if errorlevel 1 goto no_python

if not exist ".venv\Scripts\python.exe" (
  echo [1/8] Creating the virtual environment...
  py -3.12 -m venv .venv
  if errorlevel 1 goto failed
) else (
  echo [1/8] Virtual environment already exists.
)

call ".venv\Scripts\activate.bat"
if errorlevel 1 goto failed

echo [2/8] Installing dependencies...
python -m pip --isolated install --no-cache-dir -r requirements.txt
if errorlevel 1 goto failed

echo [3/8] Checking Python syntax...
python -m py_compile PvZVSBot.py
if errorlevel 1 goto failed

echo [4/8] Running the project self-test...
python SELF_TEST.py
if errorlevel 1 goto failed

echo [5/8] Validating config.json...
python -c "import json; c=json.load(open('config.json',encoding='utf-8')); assert len(c['plants']['cards'])==6; assert len(c['zombies']['cards'])==6; print('CONFIG VALIDATION PASSED')"
if errorlevel 1 goto failed

echo [6/8] Cleaning previous build output...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "release" rmdir /s /q "release"
if exist "PvZVSBot.spec" del /q "PvZVSBot.spec"
if exist "PvZVSBot_Debug.spec" del /q "PvZVSBot_Debug.spec"
if exist "PvZVSBot_Diagnostics.spec" del /q "PvZVSBot_Diagnostics.spec"

echo [7/8] Building Windows executables...
python -m PyInstaller --noconfirm --clean --onefile --windowed --noupx --name PvZVSBot PvZVSBot.py
if errorlevel 1 goto failed
python -m PyInstaller --noconfirm --clean --onefile --console --noupx --name PvZVSBot_Debug PvZVSBot.py
if errorlevel 1 goto failed
python -m PyInstaller --noconfirm --clean --onefile --console --noupx --name PvZVSBot_Diagnostics PvZVSBot.py
if errorlevel 1 goto failed

echo [8/8] Preparing the release folder...
mkdir "release"
mkdir "release\assets"
mkdir "release\debug"
copy /y "dist\PvZVSBot.exe" "release\PvZVSBot.exe" >nul
copy /y "dist\PvZVSBot_Debug.exe" "release\PvZVSBot_Debug.exe" >nul
copy /y "dist\PvZVSBot_Diagnostics.exe" "release\PvZVSBot_Diagnostics.exe" >nul
copy /y "config.json" "release\config.json" >nul
copy /y "SELF_TEST.py" "release\SELF_TEST.py" >nul
copy /y "START_BOT.cmd" "release\START_BOT.cmd" >nul
copy /y "START_DEBUG.cmd" "release\START_DEBUG.cmd" >nul
copy /y "START_DIAGNOSTICS.cmd" "release\START_DIAGNOSTICS.cmd" >nul
copy /y "README.md" "release\README.md" >nul
copy /y "LICENSE" "release\LICENSE" >nul
copy /y "NOTICE.md" "release\NOTICE.md" >nul
copy /y "docs\USER_GUIDE.md" "release\USER_GUIDE.md" >nul
copy /y "docs\TROUBLESHOOTING.md" "release\TROUBLESHOOTING.md" >nul

echo.
echo ============================================================
echo BUILD COMPLETED
echo ============================================================
echo Main executable:
echo "%CD%\release\PvZVSBot.exe"
echo.
start "" explorer.exe "%CD%\release"
pause
exit /b 0

:no_python
echo ERROR: Python 3.12 x64 was not found.
echo Install it with:
echo winget install --exact --id Python.Python.3.12
pause
exit /b 1

:failed
echo.
echo BUILD FAILED.
echo Review the error above or run RUN_SOURCE_DEBUG.cmd.
pause
exit /b 1
