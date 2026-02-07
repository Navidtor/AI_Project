#!/bin/bash
# Ultimate Tic Tac Toe - Quick Play Script
# Usage: ./play.sh [mode]
#   mode: play, watch, test, menu (default)

cd "$(dirname "$0")"

case "${1:-menu}" in
    play)
        python3 games/terminal_game.py
        ;;
    watch)
        python3 games/ai_battle.py
        ;;
    tournament)
        python3 games/ai_battle.py --tournament
        ;;
    analyze)
        python3 games/position_analyzer.py
        ;;
    test)
        python3 run_tests.py
        ;;
    quick)
        python3 run_tests.py quick
        ;;
    menu|*)
        python3 main.py
        ;;
esac
