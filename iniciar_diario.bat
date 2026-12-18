@echo off
cd /d "%~dp0"
python daily_launcher.py
exit /b %errorlevel%
