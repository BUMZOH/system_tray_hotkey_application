@echo off

REM Launcher for .pyw applications
REM Runs the application without a persistent console window

REM Move current directory
cd /d "%~dp0"

REM Run application without console
start "" ".venv\Scripts\pythonw.exe" main.pyw