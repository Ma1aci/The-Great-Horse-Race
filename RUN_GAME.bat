@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_CMD="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=py -3"

if not defined PYTHON_CMD (
    python --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    echo Python 3 was not found.
    echo Install Python 3 from https://www.python.org/downloads/
    echo During installation, enable Add Python to PATH.
    pause
    exit /b 1
)

%PYTHON_CMD% -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo Installing the required Pillow package...
    %PYTHON_CMD% -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Could not install the game dependency.
        pause
        exit /b 1
    )
)

%PYTHON_CMD% horse_race.py
if errorlevel 1 (
    echo.
    echo The game could not start. Review the error above.
    pause
)
