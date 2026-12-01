@echo off
setlocal
title Build The Great Horse Race
cd /d "%~dp0"

echo.
echo ==========================================
echo       BUILDING THE GREAT HORSE RACE
echo ==========================================
echo.

set "PYTHON_CMD="
py -3 --version >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=py -3"

if not defined PYTHON_CMD (
    python --version >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
    echo Python 3 was not found.
    echo Install Python 3 and enable the Python Launcher or Add Python to PATH.
    echo Download: https://www.python.org/downloads/
    pause
    exit /b 1
)

%PYTHON_CMD% --version
echo.
echo Installing build dependencies...
%PYTHON_CMD% -m pip install --upgrade -r requirements-build.txt
if errorlevel 1 (
    echo Could not install build dependencies. Check your internet connection.
    pause
    exit /b 1
)

echo.
echo Creating the custom Derby app icon...
%PYTHON_CMD% make_icon.py
if errorlevel 1 (
    echo Icon creation failed.
    pause
    exit /b 1
)

echo.
echo Building the Windows application...
%PYTHON_CMD% -m PyInstaller --noconfirm --clean --onefile --windowed --icon=derby_icon.ico --add-data "assets;assets" --name "The Great Horse Race - v1.0.0 Alpha" horse_race.py
if errorlevel 1 (
    echo.
    echo Build failed. Review the error messages above.
    pause
    exit /b 1
)

echo.
echo ==========================================
echo BUILD COMPLETE!
echo Your EXE is in the dist folder:
echo "%~dp0dist\The Great Horse Race - v1.0.0 Alpha.exe"
echo ==========================================
pause
