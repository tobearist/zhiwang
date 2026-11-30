@echo off
cd /d "%~dp0"

where python >nul 2>nul
if not errorlevel 1 (
  python "%~dp0serve.py"
  goto end
)

where py >nul 2>nul
if not errorlevel 1 (
  py -3 "%~dp0serve.py"
  goto end
)

echo.
echo   Python 3 not found.
echo   Install it from https://www.python.org/downloads/
echo   (tick "Add python.exe to PATH" during setup), then run this again.
echo.
pause

:end
