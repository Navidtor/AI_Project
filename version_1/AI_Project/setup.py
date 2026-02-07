#!/usr/bin/env python3
"""
Ultimate Tic Tac Toe AI - Setup Script

This script checks and installs dependencies, verifies the installation,
and helps users get started with the project.

Usage:
    python setup.py              # Full setup
    python setup.py --check      # Check only, don't install
    python setup.py --test       # Setup and run quick test
"""

import sys
import os
import subprocess
import argparse

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

if not sys.stdout.isatty():
    Colors.GREEN = Colors.YELLOW = Colors.RED = Colors.CYAN = Colors.BOLD = Colors.END = ''


def print_step(num, total, text):
    """Print a step indicator"""
    print(f"\n{Colors.BOLD}[{num}/{total}] {text}{Colors.END}")


def print_ok(text):
    print(f"  {Colors.GREEN}✓{Colors.END} {text}")


def print_fail(text):
    print(f"  {Colors.RED}✗{Colors.END} {text}")


def print_warn(text):
    print(f"  {Colors.YELLOW}⚠{Colors.END} {text}")


def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print_ok(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_fail(f"Python {version.major}.{version.minor} (need 3.8+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    try:
        __import__(import_name)
        return True
    except ImportError:
        return False


def install_package(package_name):
    """Install a package using pip"""
    try:
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', package_name, '-q'
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False


def check_dependencies(install=True):
    """Check and optionally install dependencies"""
    packages = [
        ('pygame', 'pygame', 'pygame>=2.6.0'),
    ]
    
    all_ok = True
    
    for name, import_name, pip_name in packages:
        if check_package(name, import_name):
            print_ok(f"{name}")
        else:
            if install:
                print_warn(f"{name} not found - installing...")
                if install_package(pip_name):
                    print_ok(f"{name} installed successfully")
                else:
                    print_fail(f"Failed to install {name}")
                    all_ok = False
            else:
                print_fail(f"{name} not installed")
                all_ok = False
    
    return all_ok


def check_project_structure():
    """Verify project structure is correct"""
    required_dirs = [
        'ai_engine',
        'ai_engine/algorithms',
        'ai_engine/evaluation',
        'ai_engine/utils',
        'OnlineCode',
        'OfflineCode',
        'tests',
    ]
    
    required_files = [
        'ai_engine/__init__.py',
        'ai_engine/algorithms/mcts.py',
        'ai_engine/algorithms/minimax.py',
        'ai_engine/algorithms/hybrid.py',
        'ai_engine/algorithms/competition.py',
        'ai_engine/evaluation/heuristics.py',
        'ai_engine/utils/game_state.py',
        'ai_engine/utils/move_generator.py',
        'OnlineCode/server.py',
        'OnlineCode/client_human.py',
        'OnlineCode/client_ai_smart.py',
        'OfflineCode/ultimate_tic_tac_toe.py',
        'run_tests.py',
    ]
    
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    all_ok = True
    
    for dir_path in required_dirs:
        full_path = os.path.join(project_root, dir_path)
        if os.path.isdir(full_path):
            print_ok(f"Directory: {dir_path}/")
        else:
            print_fail(f"Missing directory: {dir_path}/")
            all_ok = False
    
    for file_path in required_files:
        full_path = os.path.join(project_root, file_path)
        if os.path.isfile(full_path):
            print_ok(f"File: {file_path}")
        else:
            print_fail(f"Missing file: {file_path}")
            all_ok = False
    
    return all_ok


def verify_ai_engine():
    """Verify AI engine works correctly"""
    try:
        from ai_engine.utils.game_state import GameState
        from ai_engine.algorithms.mcts import MCTSEngine
        from ai_engine.algorithms.minimax import MinimaxEngine
        from ai_engine.algorithms.hybrid import HybridEngine
        from ai_engine.algorithms.competition import CompetitionEngine
        
        # Test basic functionality
        state = GameState()
        
        # Quick Competition engine test (recommended for tournaments)
        competition = CompetitionEngine(time_limit=0.1, aggression=1.2)
        move = competition.get_best_move(state)
        if move is None:
            print_fail("Competition engine failed to return a move")
            return False
        print_ok("Competition engine working (recommended for tournaments)")
        
        # Quick MCTS test
        mcts = MCTSEngine(time_limit=0.1)
        move = mcts.get_best_move(state)
        if move is None:
            print_fail("MCTS failed to return a move")
            return False
        print_ok("MCTS engine working")
        
        # Quick Minimax test
        minimax = MinimaxEngine(max_depth=3, time_limit=0.1)
        move = minimax.get_best_move(state)
        if move is None:
            print_fail("Minimax failed to return a move")
            return False
        print_ok("Minimax engine working")
        
        # Quick Hybrid test
        hybrid = HybridEngine(time_limit=0.1)
        move = hybrid.get_best_move(state)
        if move is None:
            print_fail("Hybrid failed to return a move")
            return False
        print_ok("Hybrid engine working")
        
        return True
        
    except Exception as e:
        print_fail(f"AI engine error: {e}")
        return False


def run_quick_test():
    """Run quick test suite"""
    try:
        result = subprocess.run(
            [sys.executable, 'run_tests.py', 'quick'],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print_ok("Quick tests passed")
            return True
        else:
            print_fail("Some tests failed")
            if result.stdout:
                print(result.stdout[-500:])  # Last 500 chars
            return False
            
    except Exception as e:
        print_fail(f"Test error: {e}")
        return False


def show_next_steps():
    """Show next steps after successful setup"""
    print(f"""
{Colors.BOLD}{Colors.CYAN}╔════════════════════════════════════════════════════════════╗
║                    Setup Complete! 🎉                       ║
╚════════════════════════════════════════════════════════════╝{Colors.END}

{Colors.BOLD}Next Steps:{Colors.END}

  1. {Colors.GREEN}Start the Interactive Menu:{Colors.END}
     $ python main.py

  2. {Colors.GREEN}Play Against AI:{Colors.END}
     Terminal 1: $ python OnlineCode/server.py
     Terminal 2: $ python OnlineCode/client_human.py
     Terminal 3: $ python OnlineCode/client_ai_smart.py

  3. {Colors.GREEN}Run Tests:{Colors.END}
     $ python run_tests.py          # All tests
     $ python run_tests.py quick    # Quick tests

  4. {Colors.GREEN}Watch AI Demo:{Colors.END}
     $ python main.py demo

{Colors.BOLD}Documentation:{Colors.END}
  - PROJECT_README.md   - Full project documentation
  - QUICKSTART.md       - Quick start guide
  - python main.py help - Interactive help

{Colors.CYAN}Enjoy playing Ultimate Tic Tac Toe! 🎮{Colors.END}
""")


def main():
    """Main setup function"""
    parser = argparse.ArgumentParser(description='Setup Ultimate Tic Tac Toe AI')
    parser.add_argument('--check', action='store_true', 
                        help='Check only, do not install')
    parser.add_argument('--test', action='store_true',
                        help='Run quick test after setup')
    parser.add_argument('--quiet', '-q', action='store_true',
                        help='Minimal output')
    args = parser.parse_args()
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print(f"""
{Colors.BOLD}{Colors.CYAN}╔════════════════════════════════════════════════════════════╗
║         Ultimate Tic Tac Toe AI - Setup                     ║
╚════════════════════════════════════════════════════════════╝{Colors.END}
""")
    
    total_steps = 5 if args.test else 4
    current_step = 0
    all_ok = True
    
    # Step 1: Check Python version
    current_step += 1
    print_step(current_step, total_steps, "Checking Python version...")
    if not check_python_version():
        print_fail("Please install Python 3.8 or higher")
        return 1
    
    # Step 2: Check/install dependencies
    current_step += 1
    print_step(current_step, total_steps, "Checking dependencies...")
    if not check_dependencies(install=not args.check):
        print_warn("Some dependencies are missing")
        if args.check:
            print(f"\n  Run: pip install -r req.txt")
        all_ok = False
    
    # Step 3: Check project structure
    current_step += 1
    print_step(current_step, total_steps, "Checking project structure...")
    if not check_project_structure():
        print_warn("Some project files are missing")
        all_ok = False
    
    # Step 4: Verify AI engine
    current_step += 1
    print_step(current_step, total_steps, "Verifying AI engine...")
    if not verify_ai_engine():
        print_warn("AI engine verification failed")
        all_ok = False
    
    # Step 5: Run quick test (optional)
    if args.test:
        current_step += 1
        print_step(current_step, total_steps, "Running quick tests...")
        if not run_quick_test():
            all_ok = False
    
    # Summary
    print("\n" + "="*60)
    if all_ok:
        print(f"{Colors.GREEN}{Colors.BOLD}✓ All checks passed!{Colors.END}")
        if not args.quiet:
            show_next_steps()
        return 0
    else:
        print(f"{Colors.YELLOW}{Colors.BOLD}⚠ Setup completed with warnings{Colors.END}")
        print("  Some features may not work correctly.")
        if not args.quiet:
            show_next_steps()
        return 1


if __name__ == "__main__":
    sys.exit(main())
