#!/usr/bin/env python3
"""
Terminal-based Ultimate Tic Tac Toe Game

Play against the AI in your terminal with a beautiful text interface.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.competition import CompetitionEngine
from ai_engine.opening_book import OpeningBookEngine
from ai_engine.win_probability import estimate_win_probability_heuristic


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


class TerminalGame:
    """Terminal-based game interface"""
    
    def __init__(self, ai_algorithm='competition', ai_time_limit=3.0, human_player='X'):
        """
        Initialize the game.
        
        Args:
            ai_algorithm: 'competition', 'mcts', 'minimax', or 'hybrid'
            ai_time_limit: Time limit for AI moves in seconds
            human_player: 'X' or 'O' (X goes first)
        """
        self.state = GameState()
        self.human_player = human_player
        self.ai_player = 'O' if human_player == 'X' else 'X'
        self.ai_time_limit = ai_time_limit
        
        # Set up AI engine
        if ai_algorithm == 'competition':
            base_engine = CompetitionEngine(time_limit=ai_time_limit, aggression=1.2)
        elif ai_algorithm == 'mcts':
            base_engine = MCTSEngine(time_limit=ai_time_limit)
        elif ai_algorithm == 'minimax':
            base_engine = MinimaxEngine(max_depth=6, time_limit=ai_time_limit)
        else:
            base_engine = HybridEngine(time_limit=ai_time_limit)
        
        # Wrap with opening book
        self.ai_engine = OpeningBookEngine(base_engine)
        self.ai_algorithm = ai_algorithm
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_board(self):
        """Print the game board with colors (Windows compatible)"""
        print()
        print(f"  {Colors.BOLD}Ultimate Tic Tac Toe{Colors.ENDC}")
        print(f"  {Colors.DIM}You: {self.human_player} | AI: {self.ai_player}{Colors.ENDC}")
        print()
        
        # Calculate probabilities
        x_prob = estimate_win_probability_heuristic(self.state, 'X')
        o_prob = 1 - x_prob
        
        human_prob = x_prob if self.human_player == 'X' else o_prob
        ai_prob = x_prob if self.ai_player == 'X' else o_prob
        
        print(f"  Win probability: You {human_prob*100:.0f}% | AI {ai_prob*100:.0f}%")
        print()
        
        # Helper to get cell display character
        def get_cell_char(big_row, big_col, local_row, local_col):
            small_winner = self.state.get_small_board_winner(big_row, big_col)
            idx = local_row * 3 + local_col
            cell = self.state.board[big_row][big_col][idx]
            
            if small_winner:
                if small_winner == 'X':
                    return f"{Colors.RED}X{Colors.ENDC}"
                else:
                    return f"{Colors.BLUE}O{Colors.ENDC}"
            elif cell == 'X':
                return f"{Colors.RED}X{Colors.ENDC}"
            elif cell == 'O':
                return f"{Colors.BLUE}O{Colors.ENDC}"
            else:
                move = Move(big_row, big_col, local_row, local_col)
                if self.state.is_valid_move(move):
                    return f"{Colors.GREEN}.{Colors.ENDC}"
                else:
                    return " "
        
        # Board separator line
        sep = "+---+---+---+"
        # Column header
        col_header = "  0   1   2  "
        
        # Print board labels
        print(f"        Board 0         Board 1         Board 2")
        print(f"      {col_header}   {col_header}   {col_header}")
        
        for big_row in range(3):
            # Print top border of this row of boards
            print(f"      {sep}   {sep}   {sep}")
            
            for local_row in range(3):
                row_parts = []
                row_parts.append(f"   {local_row}  ")
                
                for big_col in range(3):
                    c0 = get_cell_char(big_row, big_col, local_row, 0)
                    c1 = get_cell_char(big_row, big_col, local_row, 1)
                    c2 = get_cell_char(big_row, big_col, local_row, 2)
                    row_parts.append(f"| {c0} | {c1} | {c2} |")
                    if big_col < 2:
                        row_parts.append("   ")
                
                row_str = "".join(row_parts)
                
                # Add row indicator for middle row
                if local_row == 1:
                    row_str += f"   <- Row {big_row}"
                
                print(row_str)
            
            # Print bottom border
            print(f"      {sep}   {sep}   {sep}")
            
            if big_row < 2:
                print()  # Empty line between board rows
        
        # Show active board
        if self.state.active_board == (-1, -1):
            print(f"\n  {Colors.YELLOW}You can play in any board{Colors.ENDC}")
        else:
            br, bc = self.state.active_board
            print(f"\n  {Colors.YELLOW}You must play in board ({br}, {bc}){Colors.ENDC}")
        
        print()
    
    def get_human_move(self):
        """Get move from human player"""
        while True:
            print(f"  {Colors.CYAN}Enter move as: board_row board_col cell_row cell_col{Colors.ENDC}")
            print(f"  {Colors.DIM}Example: '1 1 0 0' = center board, top-left cell{Colors.ENDC}")
            print(f"  {Colors.DIM}Commands: 'hint', 'undo', 'quit'{Colors.ENDC}")
            print()
            
            user_input = input(f"  {Colors.GREEN}Your move: {Colors.ENDC}").strip().lower()
            
            if user_input == 'quit':
                return None
            
            if user_input == 'hint':
                print(f"\n  {Colors.YELLOW}Thinking...{Colors.ENDC}")
                hint = self.ai_engine.get_best_move(self.state)
                if hint:
                    print(f"  {Colors.GREEN}Suggested: {hint.big_row} {hint.big_col} {hint.local_row} {hint.local_col}{Colors.ENDC}")
                print()
                continue
            
            if user_input == 'undo':
                if len(self.state.move_history) >= 2:
                    # Undo both AI and human move
                    # Save move history before creating new state
                    old_moves = self.state.move_history[:-2]
                    self.state = GameState()
                    for move in old_moves:
                        self.state.make_move(move)
                    print(f"  {Colors.GREEN}Undone!{Colors.ENDC}")
                else:
                    print(f"  {Colors.RED}Nothing to undo!{Colors.ENDC}")
                continue
            
            try:
                parts = user_input.split()
                if len(parts) == 4:
                    br, bc, lr, lc = map(int, parts)
                elif len(parts) == 2:
                    # Short form: just cell if constrained to one board
                    lr, lc = map(int, parts)
                    if self.state.active_board != (-1, -1):
                        br, bc = self.state.active_board
                    else:
                        print(f"  {Colors.RED}Please specify board: board_row board_col cell_row cell_col{Colors.ENDC}")
                        continue
                else:
                    print(f"  {Colors.RED}Invalid format. Use: row col row col{Colors.ENDC}")
                    continue
                
                move = Move(br, bc, lr, lc)
                
                if self.state.is_valid_move(move):
                    return move
                else:
                    print(f"  {Colors.RED}Invalid move! Try again.{Colors.ENDC}")
                    print()
                    
            except ValueError:
                print(f"  {Colors.RED}Please enter numbers only.{Colors.ENDC}")
                print()
    
    def ai_move(self):
        """Get and make AI move"""
        print(f"\n  {Colors.YELLOW}AI is thinking ({self.ai_algorithm.upper()})...{Colors.ENDC}")
        
        import time
        start = time.time()
        move = self.ai_engine.get_best_move(self.state)
        elapsed = time.time() - start
        
        if move:
            stats = self.ai_engine.get_stats()
            self.state.make_move(move)
            
            print(f"  {Colors.CYAN}AI plays: ({move.big_row}, {move.big_col}) → ({move.local_row}, {move.local_col}){Colors.ENDC}")
            print(f"  {Colors.DIM}Time: {elapsed:.2f}s{Colors.ENDC}")
            
            if 'used_opening_book' in stats and stats['used_opening_book']:
                print(f"  {Colors.DIM}(from opening book){Colors.ENDC}")
    
    def play(self):
        """Main game loop"""
        self.clear_screen()
        
        print(f"""
{Colors.BOLD}{Colors.CYAN}
╔═══════════════════════════════════════════════════════════╗
║           ULTIMATE TIC TAC TOE - TERMINAL                ║
╚═══════════════════════════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print("  Select difficulty:")
        print("  [1] Easy   (1 second thinking)")
        print("  [2] Medium (3 seconds thinking)")
        print("  [3] Hard   (5 seconds thinking)")
        print()
        
        difficulty = input(f"  {Colors.GREEN}Choice [1-3]: {Colors.ENDC}").strip()
        
        time_limits = {'1': 1.0, '2': 3.0, '3': 5.0}
        self.ai_time_limit = time_limits.get(difficulty, 3.0)
        
        # Reinitialize AI with new time limit
        if self.ai_algorithm == 'competition':
            base_engine = CompetitionEngine(time_limit=self.ai_time_limit, aggression=1.2)
        elif self.ai_algorithm == 'mcts':
            base_engine = MCTSEngine(time_limit=self.ai_time_limit)
        elif self.ai_algorithm == 'minimax':
            base_engine = MinimaxEngine(max_depth=6, time_limit=self.ai_time_limit)
        else:
            base_engine = HybridEngine(time_limit=self.ai_time_limit)
        self.ai_engine = OpeningBookEngine(base_engine)
        
        print()
        print("  Do you want to go first?")
        first = input(f"  {Colors.GREEN}[y/n]: {Colors.ENDC}").strip().lower()
        
        if first != 'y':
            self.human_player = 'O'
            self.ai_player = 'X'
        
        # Game loop
        while not self.state.is_terminal():
            self.clear_screen()
            self.print_board()
            
            if self.state.current_player == self.human_player:
                move = self.get_human_move()
                if move is None:
                    print(f"\n  {Colors.YELLOW}Game aborted.{Colors.ENDC}")
                    return
                self.state.make_move(move)
            else:
                self.ai_move()
        
        # Game over
        self.clear_screen()
        self.print_board()
        
        if self.state.winner == self.human_player:
            print(f"""
{Colors.GREEN}{Colors.BOLD}
  ╔═══════════════════════════════════════╗
  ║         🎉 YOU WIN! 🎉                ║
  ║      Congratulations!                 ║
  ╚═══════════════════════════════════════╝
{Colors.ENDC}
""")
        elif self.state.winner == self.ai_player:
            print(f"""
{Colors.RED}{Colors.BOLD}
  ╔═══════════════════════════════════════╗
  ║         AI WINS!                      ║
  ║      Better luck next time!           ║
  ╚═══════════════════════════════════════╝
{Colors.ENDC}
""")
        else:
            print(f"""
{Colors.YELLOW}{Colors.BOLD}
  ╔═══════════════════════════════════════╗
  ║         IT'S A DRAW!                  ║
  ║      Well played!                     ║
  ╚═══════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print(f"  Total moves: {len(self.state.move_history)}")
        print()
        
        again = input(f"  {Colors.GREEN}Play again? [y/n]: {Colors.ENDC}").strip().lower()
        if again == 'y':
            self.state = GameState()
            self.play()


def main():
    """Entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Play Ultimate Tic Tac Toe in terminal')
    parser.add_argument('--algorithm', '-a', default='competition',
                       choices=['competition', 'mcts', 'minimax', 'hybrid'],
                       help='AI algorithm to use (competition recommended for tournaments)')
    parser.add_argument('--time', '-t', type=float, default=3.0,
                       help='AI thinking time in seconds')
    
    args = parser.parse_args()
    
    game = TerminalGame(ai_algorithm=args.algorithm, ai_time_limit=args.time)
    game.play()


if __name__ == '__main__':
    main()
