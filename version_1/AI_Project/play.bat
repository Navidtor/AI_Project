@echo off
REM Ultimate Tic Tac Toe - Quick Play Script for Windows
REM Usage: play.bat [mode]
REM   mode: play, watch, test, menu (default)

cd /d "%~dp0"

if "%1"=="play" (
    python games/terminal_game.py
) else if "%1"=="watch" (
    python games/ai_battle.py
) else if "%1"=="tournament" (
    python games/ai_battle.py --tournament
) else if "%1"=="analyze" (
    python games/position_analyzer.py
) else if "%1"=="test" (
    python run_tests.py
) else if "%1"=="quick" (
    python run_tests.py quick
) else (
    python main.py
)
