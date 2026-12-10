@echo off
title Ludo Game - Player vs Computer
cd /d "%~dp0"

echo Starting Ludo Game...
python main.py

if errorlevel 1 (
    echo.
    echo The game could not start. Check that Python is installed and available in PATH.
    pause
)
