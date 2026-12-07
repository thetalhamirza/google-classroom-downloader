@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %errorlevel% equ 0 (
    set "PYTHON=py -3"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python 3 was not found.
        echo Install Python 3.10 or newer from https://python.org/downloads/windows/
        echo Select "Add Python to PATH" during installation.
        exit /b 1
    )
    set "PYTHON=python"
)

%PYTHON% -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    exit /b 1
)

echo Creating the private Python environment...
%PYTHON% -m venv .venv
if errorlevel 1 exit /b %errorlevel%

echo Installing Google Classroom Downloader...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 exit /b %errorlevel%
".venv\Scripts\python.exe" -m pip install -e .
if errorlevel 1 exit /b %errorlevel%

echo.
echo Setup complete.
echo Next: create credentials.json using the README instructions, then run run.bat
exit /b 0
