@echo off
setlocal
cd /d "%~dp0"

py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if errorlevel 1 (
    echo Python 3.10 or later is required to use this launcher.
    echo Install Python from https://www.python.org/downloads/ and try again.
    pause
    exit /b 1
)

py -3 -m kordi.web --open-browser
if errorlevel 1 (
    echo Kordi could not start. Check that data\processed.txt is present.
    pause
    exit /b 1
)

endlocal
