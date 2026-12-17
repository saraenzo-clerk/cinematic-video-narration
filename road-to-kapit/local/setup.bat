@echo off
rem Road to Kapit local kit: installs Python, FFmpeg and the Python packages. Safe to run again.
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Installing Python...
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  set NEED_NEW=1
)
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo Installing FFmpeg...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  set NEED_NEW=1
)
if defined NEED_NEW (
  echo.
  echo Installed. Close this window, then double-click setup.bat once more to finish.
  pause
  exit /b
)
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
if not exist footage mkdir footage
if not exist out mkdir out
echo.
echo Setup done. Copy your clips into the footage folder, then run:  py clips.py
pause
