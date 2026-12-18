@echo off
cd /d "%~dp0"
python server.py
if errorlevel 1 (
    echo.
    echo Revisa el error anterior. Si falta Playwright o Chromium, instala con:
    echo   python -m pip install -r requirements.txt
    echo   python -m playwright install chromium
    pause
)
