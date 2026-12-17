@echo off
rem Double-click for the full video, or run from a terminal with options, e.g.  render --preview
cd /d "%~dp0"
py build.py %*
pause
