#!/usr/bin/env python3
"""
Position Analyzer - Analyze game positions and get AI suggestions
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.evaluation.heuristics import evaluate_state
from ai_engine.win_probability import (
    estimate_win_probability_heuristic,
    get_position_analysis,
    compare_moves
)


class Colors:
    """Terminal colors"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'


class PositionAnalyzer:
    """Analyze game positions"""
    
    def __init__(self):
        self.state = GameState()
        self.engine = MCTSEngine(time_limit=2.0)
    
    def clear_screen(self):
        """Clear terminal"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_board(self):
        """Print the current board"""
        print()
        
        for big_row in range(3):
            for local_row in range(3):
                row_str = "  "
                
                for big_col in range(3):
                    row_str += "│ " if big_col > 0 else ""
                    
                    small_winner = self.state.get_small_board_winner(big_row, big_col)
                    
                    for local_col in range(3):
                        idx = local_row * 3 + local_col
                        cell = self.state.board[big_row][big_col][idx]
                        
                        if small_winner:
                            if small_winner == 'X':
                                row_str += f"{Colors.RED}X{Colors.ENDC} "
                            else:
                                row_str += f"{Colors.BLUE}O{Colors.ENDC} "
                        elif cell == 'X':
                            row_str += f"{Colors.RED}X{Colors.ENDC} "
                        elif cell == 'O':
                            row_str += f"{Colors.BLUE}O{Colors.ENDC} "
                        else:
                            move = Move(big_row, big_col, local_row, local_col)
                            if self.state.is_valid_move(move):
                                row_str += f"{Colors.GREEN}·{Colors.ENDC} "
                            else:
                                row_str += "  "
                
                print(row_str)
            
            if big_row < 2:
                print("  " + "─" * 23)
        
        print()
    
    def analyze(self):
        """Analyze current position"""
        analysis = get_position_analysis(self.state)
        
        print(f"\n{Colors.BOLD}═══ Position Analysis ═══{Colors.ENDC}")
        print()
        
        if analysis['terminal']:
            if analysis['winner']:
                print(f"  Game Over: {Colors.BOLD}{analysis['winner']} wins{Colors.ENDC}")
            else:
                print(f"  Game Over: {Colors.BOLD}Draw{Colors.ENDC}")
            return
        
        print(f"  Game Phase: {Colors.CYAN}{analysis['phase'].upper()}{Colors.ENDC}")
        print(f"  Moves Played: {analysis['moves_played']}")
        print(f"  Legal Moves: {analysis['legal_moves']}")
        print(f"  Current Player: {analysis['current_player']}")
        print()
        
        print(f"  {Colors.BOLD}Board Control:{Colors.ENDC}")
        print(f"    X boards: {analysis['x_boards_won']}")
        print(f"    O boards: {analysis['o_boards_won']}")
        print(f"    Contested: {analysis['contested_boards']}")
        print()
        
        print(f"  {Colors.BOLD}Win Probability:{Colors.ENDC}")
        x_prob = analysis['x_probability']
        o_prob = analysis['o_probability']
        
        bar_width = 30
        x_bar = int(x_prob * bar_width)
        o_bar = bar_width - x_bar
        
        print(f"    X: {x_prob*100:5.1f}% {Colors.RED}{'█' * x_bar}{Colors.ENDC}"
              f"{Colors.DIM}{'░' * o_bar}{Colors.ENDC}")
        print(f"    O: {o_prob*100:5.1f}% {Colors.DIM}{'░' * x_bar}{Colors.ENDC}"
              f"{Colors.BLUE}{'█' * o_bar}{Colors.ENDC}")
        print()
        
        print(f"  {Colors.BOLD}Evaluation Scores:{Colors.ENDC}")
        print(f"    X: {analysis['x_evaluation']:+.0f}")
        print(f"    O: {analysis['o_evaluation']:+.0f}")
    
    def suggest_moves(self):
        """Suggest best moves"""
        print(f"\n{Colors.BOLD}═══ Move Suggestions ═══{Colors.ENDC}")
        print()
        
        legal_moves = self.state.get_legal_moves()
        if not legal_moves:
            print("  No legal moves available")
            return
        
        print(f"  {Colors.YELLOW}Analyzing top moves...{Colors.ENDC}")
        
        # Get AI's best move
        best_move = self.engine.get_best_move(self.state)
        
        # Compare top moves
        top_moves = legal_moves[:min(5, len(legal_moves))]
        comparison = compare_moves(self.state, top_moves)
        
        # Sort by win probability
        sorted_moves = sorted(comparison.items(), 
                             key=lambda x: x[1]['win_probability'],
                             reverse=True)
        
        print(f"\n  {Colors.BOLD}Top Move Recommendations:{Colors.ENDC}")
        print()
        print(f"  {'Rank':<6} {'Move':<20} {'Win Prob':<12}")
        print(f"  {'-'*40}")
        
        for i, (move, data) in enumerate(sorted_moves, 1):
            is_best = (move == best_move)
            marker = f"{Colors.GREEN}★{Colors.ENDC}" if is_best else " "
            
            move_str = f"({move.big_row},{move.big_col}) → ({move.local_row},{move.local_col})"
            prob = data['win_probability'] * 100
            
            print(f"  {marker}{i:<5} {move_str:<20} {prob:>6.1f}%")
        
        print()
        if best_move:
            print(f"  {Colors.GREEN}★ = AI's recommended move{Colors.ENDC}")
    
    def run(self):
        """Run the position analyzer"""
        self.clear_screen()
        
        print(f"""
{Colors.BOLD}{Colors.CYAN}
╔═══════════════════════════════════════════════════════════╗
║               POSITION ANALYZER                           ║
╚═══════════════════════════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print("  Commands:")
        print("    move <br bc lr lc>  - Make a move")
        print("    analyze             - Analyze position")
        print("    suggest             - Get move suggestions")
        print("    reset               - Reset board")
        print("    quit                - Exit")
        print()
        
        while True:
            self.print_board()
            
            if self.state.active_board == (-1, -1):
                print(f"  {Colors.DIM}Active board: Any{Colors.ENDC}")
            else:
                br, bc = self.state.active_board
                print(f"  {Colors.DIM}Active board: ({br}, {bc}){Colors.ENDC}")
            
            print(f"  Current player: {self.state.current_player}")
            print()
            
            cmd = input(f"  {Colors.GREEN}Command: {Colors.ENDC}").strip().lower()
            
            if cmd.startswith('move '):
                try:
                    parts = cmd[5:].split()
                    if len(parts) == 4:
                        br, bc, lr, lc = map(int, parts)
                        move = Move(br, bc, lr, lc)
                        if self.state.is_valid_move(move):
                            self.state.make_move(move)
                            print(f"  {Colors.GREEN}Move made!{Colors.ENDC}")
                        else:
                            print(f"  {Colors.RED}Invalid move!{Colors.ENDC}")
                    else:
                        print(f"  {Colors.RED}Format: move br bc lr lc{Colors.ENDC}")
                except ValueError:
                    print(f"  {Colors.RED}Invalid numbers{Colors.ENDC}")
            
            elif cmd == 'analyze':
                self.analyze()
                input(f"\n  {Colors.CYAN}Press Enter to continue...{Colors.ENDC}")
            
            elif cmd == 'suggest':
                self.suggest_moves()
                input(f"\n  {Colors.CYAN}Press Enter to continue...{Colors.ENDC}")
            
            elif cmd == 'reset':
                self.state = GameState()
                print(f"  {Colors.GREEN}Board reset!{Colors.ENDC}")
            
            elif cmd in ('quit', 'exit', 'q'):
                break
            
            else:
                print(f"  {Colors.RED}Unknown command. Try: move, analyze, suggest, reset, quit{Colors.ENDC}")
            
            self.clear_screen()


def main():
    """Entry point"""
    analyzer = PositionAnalyzer()
    analyzer.run()


if __name__ == '__main__':
    main()
