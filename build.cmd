@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python build.py
) else (
  py -3 build.py
)
if errorlevel 1 (pause & exit /b 1)
start "" "dist"
