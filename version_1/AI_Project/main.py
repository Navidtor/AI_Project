#!/usr/bin/env python3
"""
Ultimate Tic Tac Toe AI - Main Launcher
========================================

A user-friendly interface to run all features of the AI project.

Usage:
    python main.py              # Interactive menu
    python main.py --help       # Show help
    python main.py play         # Play against AI
    python main.py watch        # Watch AI vs AI
    python main.py test         # Run tests
    python main.py benchmark    # Run benchmarks
"""

import sys
import os
import argparse
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


# =============================================================================
# Terminal Colors and Formatting
# =============================================================================

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    
    @classmethod
    def disable(cls):
        """Disable colors for non-supporting terminals"""
        cls.HEADER = cls.BLUE = cls.CYAN = cls.GREEN = ''
        cls.YELLOW = cls.RED = cls.ENDC = cls.BOLD = cls.UNDERLINE = ''


def print_header(text):
    """Print a styled header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}  {text}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.ENDC}\n")


def print_success(text):
    """Print success message"""
    print(f"{Colors.GREEN}✓ {text}{Colors.ENDC}")


def print_error(text):
    """Print error message"""
    print(f"{Colors.RED}✗ {text}{Colors.ENDC}")


def print_info(text):
    """Print info message"""
    print(f"{Colors.BLUE}ℹ {text}{Colors.ENDC}")


def print_warning(text):
    """Print warning message"""
    print(f"{Colors.YELLOW}⚠ {text}{Colors.ENDC}")


# =============================================================================
# Banner and Menu
# =============================================================================

BANNER = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║     ██╗   ██╗██╗  ████████╗██╗███╗   ███╗ █████╗ ████████╗   ║
║     ██║   ██║██║  ╚══██╔══╝██║████╗ ████║██╔══██╗╚══██╔══╝   ║
║     ██║   ██║██║     ██║   ██║██╔████╔██║███████║   ██║      ║
║     ██║   ██║██║     ██║   ██║██║╚██╔╝██║██╔══██║   ██║      ║
║     ╚██████╔╝███████╗██║   ██║██║ ╚═╝ ██║██║  ██║   ██║      ║
║      ╚═════╝ ╚══════╝╚═╝   ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝      ║
║                                                               ║
║              ████████╗██╗ ██████╗                            ║
║              ╚══██╔══╝██║██╔════╝                            ║
║                 ██║   ██║██║                                 ║
║                 ██║   ██║██║                                 ║
║                 ██║   ██║╚██████╗                            ║
║                 ╚═╝   ╚═╝ ╚═════╝                            ║
║                                                               ║
║           ████████╗ █████╗  ██████╗████████╗ ██████╗ ███████╗║
║           ╚══██╔══╝██╔══██╗██╔════╝╚══██╔══╝██╔═══██╗██╔════╝║
║              ██║   ███████║██║        ██║   ██║   ██║█████╗  ║
║              ██║   ██╔══██║██║        ██║   ██║   ██║██╔══╝  ║
║              ██║   ██║  ██║╚██████╗   ██║   ╚██████╔╝███████╗║
║              ╚═╝   ╚═╝  ╚═╝ ╚═════╝   ╚═╝    ╚═════╝ ╚══════╝║
║                                                               ║
║                    🤖 AI Edition v1.2 🤖                      ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""


MENU = """
┌─────────────────────────────────────────────────────────────┐
│                      MAIN MENU                              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   [1] 🎮  Play against AI (Terminal)                       │
│   [2] 🖥️   Play with Graphics (Pygame)                      │
│   [3] 👀  Watch AI vs AI                                    │
│   [4] 🏆  Run AI Tournament                                 │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   [5] 🧪  Run Tests                                         │
│   [6] 📊  Run Benchmarks                                    │
│   [7] 📈  Analyze Position                                  │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   [8] 🌐  Start Online Server                               │
│   [9] 🔗  Connect as AI Client                              │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   [h] ❓  Help                                              │
│   [q] 🚪  Quit                                              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
"""


def show_banner():
    """Display the game banner"""
    print(Colors.CYAN + BANNER + Colors.ENDC)


def show_menu():
    """Display the main menu"""
    print(Colors.YELLOW + MENU + Colors.ENDC)


# =============================================================================
# Game Functions
# =============================================================================

def play_terminal():
    """Play against AI in terminal mode"""
    from games.terminal_game import TerminalGame
    game = TerminalGame()
    game.play()


def play_pygame():
    """Play with Pygame graphics"""
    print_info("Starting Pygame interface...")
    try:
        from OfflineCode.ultimate_tic_tac_toe import main as pygame_main
        pygame_main()
    except ImportError as e:
        print_error(f"Pygame not available: {e}")
        print_info("Install with: pip install pygame")
    except Exception as e:
        print_error(f"Error: {e}")


def watch_ai_game():
    """Watch AI vs AI game"""
    from games.ai_battle import AIBattle
    battle = AIBattle()
    battle.watch()


def run_tournament():
    """Run AI tournament"""
    from games.ai_battle import AITournament
    tournament = AITournament()
    tournament.run()


def run_tests():
    """Run test suite"""
    print_header("Running Tests")
    
    print("""
Select test suite:
  [1] Quick tests (fast)
  [2] Core tests
  [3] Advanced tests
  [4] Full test suite (slow)
  [b] Back to menu
""")
    
    choice = input("Choice: ").strip().lower()
    
    if choice == '1':
        os.system("python run_tests.py quick")
    elif choice == '2':
        os.system("python run_tests.py")
    elif choice == '3':
        os.system("python run_tests.py advanced")
    elif choice == '4':
        os.system("python run_tests.py full")
    elif choice == 'b':
        return
    else:
        print_error("Invalid choice")


def run_benchmarks():
    """Run performance benchmarks"""
    print_header("Running Benchmarks")
    os.system("python run_tests.py performance")


def analyze_position():
    """Analyze a position"""
    from games.position_analyzer import PositionAnalyzer
    analyzer = PositionAnalyzer()
    analyzer.run()


def start_server():
    """Start online server"""
    print_header("Starting Online Server")
    print_info("Server will start on localhost:5555")
    print_warning("Press Ctrl+C to stop the server")
    print()
    
    try:
        from OnlineCode.server import main as server_main
        server_main()
    except KeyboardInterrupt:
        print_info("Server stopped")
    except Exception as e:
        print_error(f"Error: {e}")


def connect_client():
    """Connect as AI client"""
    print_header("AI Client Connection")
    
    print("""
Select AI algorithm:
  [1] Competition Mode - ⭐ BEST FOR TOURNAMENTS (wins tiebreakers)
  [2] Enhanced MCTS (MCTS + RAVE)
  [3] Standard MCTS
  [4] Minimax with Alpha-Beta Pruning
  [5] Hybrid (MCTS + Minimax)
  [b] Back to menu
""")
    
    choice = input("Choice: ").strip()
    
    algo_map = {
        '1': 'competition',
        '2': 'enhanced', 
        '3': 'mcts', 
        '4': 'minimax', 
        '5': 'hybrid'
    }
    
    if choice in algo_map:
        algo = algo_map[choice]
        print_info(f"Connecting with {algo.upper()} algorithm...")
        if algo == 'competition':
            print_info("Competition mode: optimized for speed and decisive wins")
        os.system(f"python OnlineCode/client_ai_smart.py --algorithm {algo}")
    elif choice.lower() == 'b':
        return
    else:
        print_error("Invalid choice")


def show_help():
    """Show help information"""
    print_header("Help")
    
    help_text = """
ULTIMATE TIC TAC TOE - HELP
============================

GAME RULES:
-----------
• The game is played on a 3×3 grid of 3×3 Tic-Tac-Toe boards
• Win a small board by getting 3 in a row
• Win the game by winning 3 small boards in a row

SPECIAL RULE:
• Your move determines which board your opponent plays in
• If you play in cell (row, col), opponent must play in board (row, col)
• If that board is won/full, opponent can play anywhere

AI ALGORITHMS:
--------------
• Competition: Best for tournaments, wins tiebreakers (RECOMMENDED)
• Enhanced MCTS: Strong play with RAVE optimization
• MCTS: Good for complex positions, uses random simulations
• Minimax: Best for tactical endgames, uses evaluation function  
• Hybrid: Combines MCTS + Minimax, adapts based on game phase

CONTROLS (Terminal Game):
-------------------------
• Enter moves as: board_row board_col cell_row cell_col
• Example: "1 1 0 0" plays in center board, top-left cell
• Type "hint" for AI suggestion
• Type "quit" to exit

CONTROLS (Pygame):
------------------
• Click on valid cells to make moves
• Valid cells are highlighted

BENCHMARKS:
-----------
• Run per-move timing benchmark: python run_tests.py timing
• Measures avg/total/std-dev thinking time per algorithm
• Algorithms: Competition, MCTS, Minimax, Hybrid

ONLINE PLAY:
------------
1. Start the server (option 8)
2. Connect as client (option 9)
3. Or connect with: python OnlineCode/client_human.py

Press Enter to continue...
"""
    print(help_text)
    input()


# =============================================================================
# Main Loop
# =============================================================================

def interactive_menu():
    """Run the interactive menu"""
    while True:
        os.system('clear' if os.name == 'posix' else 'cls')
        show_banner()
        show_menu()
        
        choice = input(f"{Colors.GREEN}Enter your choice: {Colors.ENDC}").strip().lower()
        
        if choice == '1':
            play_terminal()
        elif choice == '2':
            play_pygame()
        elif choice == '3':
            watch_ai_game()
        elif choice == '4':
            run_tournament()
        elif choice == '5':
            run_tests()
        elif choice == '6':
            run_benchmarks()
        elif choice == '7':
            analyze_position()
        elif choice == '8':
            start_server()
        elif choice == '9':
            connect_client()
        elif choice == 'h':
            show_help()
        elif choice in ('q', 'quit', 'exit'):
            print_info("Thanks for playing! Goodbye! 👋")
            break
        else:
            print_error("Invalid choice. Please try again.")
            time.sleep(1)
        
        if choice not in ('q', 'quit', 'exit'):
            input(f"\n{Colors.CYAN}Press Enter to continue...{Colors.ENDC}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Ultimate Tic Tac Toe AI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py              Interactive menu
  python main.py play         Play against AI (terminal)
  python main.py pygame       Play with graphics
  python main.py watch        Watch AI vs AI
  python main.py test         Run tests
  python main.py benchmark    Run benchmarks
        """
    )
    
    parser.add_argument('command', nargs='?', default='menu',
                       choices=['menu', 'play', 'pygame', 'watch', 'tournament',
                               'test', 'benchmark', 'analyze', 'server', 'client'],
                       help='Command to run')
    
    parser.add_argument('--no-color', action='store_true',
                       help='Disable colored output')
    
    parser.add_argument('--algorithm', '-a', default='competition',
                       choices=['competition', 'mcts', 'minimax', 'hybrid'],
                       help='AI algorithm for play mode (competition recommended)')
    
    args = parser.parse_args()
    
    # Disable colors if requested or not supported
    if args.no_color or not sys.stdout.isatty():
        Colors.disable()
    
    # Route to appropriate function
    if args.command == 'menu':
        interactive_menu()
    elif args.command == 'play':
        play_terminal()
    elif args.command == 'pygame':
        play_pygame()
    elif args.command == 'watch':
        watch_ai_game()
    elif args.command == 'tournament':
        run_tournament()
    elif args.command == 'test':
        run_tests()
    elif args.command == 'benchmark':
        run_benchmarks()
    elif args.command == 'analyze':
        analyze_position()
    elif args.command == 'server':
        start_server()
    elif args.command == 'client':
        connect_client()


if __name__ == '__main__':
    main()
