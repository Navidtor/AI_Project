#!/usr/bin/env python3
"""
AI Battle Mode - Watch AI vs AI games with visualization
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.competition import CompetitionEngine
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


class AIBattle:
    """Watch two AIs play against each other"""
    
    def __init__(self, x_algorithm='mcts', o_algorithm='minimax', 
                 time_limit=1.0, delay=0.5):
        """
        Initialize AI battle.
        
        Args:
            x_algorithm: Algorithm for X player
            o_algorithm: Algorithm for O player
            time_limit: Time limit per move
            delay: Delay between moves for visualization
        """
        self.state = GameState()
        self.delay = delay
        self.time_limit = time_limit
        
        # Create engines
        self.engines = {
            'X': self._create_engine(x_algorithm, time_limit),
            'O': self._create_engine(o_algorithm, time_limit)
        }
        self.algorithm_names = {
            'X': x_algorithm.upper(),
            'O': o_algorithm.upper()
        }
    
    def _create_engine(self, algorithm, time_limit):
        """Create an AI engine"""
        if algorithm == 'competition':
            return CompetitionEngine(time_limit=time_limit, aggression=1.2)
        elif algorithm == 'mcts':
            return MCTSEngine(time_limit=time_limit)
        elif algorithm == 'minimax':
            return MinimaxEngine(max_depth=6, time_limit=time_limit)
        else:
            return HybridEngine(time_limit=time_limit)
    
    def clear_screen(self):
        """Clear terminal"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_board(self, last_move=None):
        """Print the game board with proper alignment"""
        print()
        print(f"  {Colors.BOLD}AI Battle{Colors.ENDC}")
        print(f"  {Colors.RED}X: {self.algorithm_names['X']}{Colors.ENDC} vs "
              f"{Colors.BLUE}O: {self.algorithm_names['O']}{Colors.ENDC}")
        print()
        
        # Win probabilities
        x_prob = estimate_win_probability_heuristic(self.state, 'X')
        bar_width = 40
        x_bar = int(x_prob * bar_width)
        o_bar = bar_width - x_bar
        
        print(f"  X {Colors.RED}{'#' * x_bar}{Colors.ENDC}"
              f"{Colors.BLUE}{'#' * o_bar}{Colors.ENDC} O")
        print(f"    {x_prob*100:.0f}%{' ' * (bar_width - 8)}{(1-x_prob)*100:.0f}%")
        print()
        
        # Helper to get cell character
        def get_cell(big_row, big_col, local_row, local_col):
            small_winner = self.state.get_small_board_winner(big_row, big_col)
            idx = local_row * 3 + local_col
            cell = self.state.board[big_row][big_col][idx]
            
            is_last = (last_move and 
                      last_move.big_row == big_row and 
                      last_move.big_col == big_col and
                      last_move.local_row == local_row and 
                      last_move.local_col == local_col)
            
            if small_winner:
                if small_winner == 'X':
                    return f"{Colors.RED}X{Colors.ENDC}"
                else:
                    return f"{Colors.BLUE}O{Colors.ENDC}"
            elif cell == 'X':
                if is_last:
                    return f"{Colors.BOLD}{Colors.RED}X{Colors.ENDC}"
                else:
                    return f"{Colors.RED}X{Colors.ENDC}"
            elif cell == 'O':
                if is_last:
                    return f"{Colors.BOLD}{Colors.BLUE}O{Colors.ENDC}"
                else:
                    return f"{Colors.BLUE}O{Colors.ENDC}"
            else:
                return "."
        
        # Board separator and column header
        sep = "+---+---+---+"
        col_header = "  0   1   2  "
        
        # Print board labels
        print(f"        Board 0         Board 1         Board 2")
        print(f"      {col_header}   {col_header}   {col_header}")
        
        for big_row in range(3):
            print(f"      {sep}   {sep}   {sep}")
            
            for local_row in range(3):
                row_parts = [f"   {local_row}  "]
                
                for big_col in range(3):
                    c0 = get_cell(big_row, big_col, local_row, 0)
                    c1 = get_cell(big_row, big_col, local_row, 1)
                    c2 = get_cell(big_row, big_col, local_row, 2)
                    row_parts.append(f"| {c0} | {c1} | {c2} |")
                    if big_col < 2:
                        row_parts.append("   ")
                
                print("".join(row_parts))
            
            print(f"      {sep}   {sep}   {sep}")
            
            if big_row < 2:
                print()
        
        print()
        print(f"  Move: {len(self.state.move_history)} | "
              f"Current: {self.state.current_player}")
        
        if last_move:
            print(f"  Last: Board({last_move.big_row},{last_move.big_col}) "
                  f"Cell({last_move.local_row},{last_move.local_col})")
        print()
    
    def watch(self):
        """Watch the AI battle"""
        self.clear_screen()
        
        print(f"""
{Colors.BOLD}{Colors.CYAN}
╔═══════════════════════════════════════════════════════════╗
║                   AI BATTLE MODE                          ║
╚═══════════════════════════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print("  Configure AI players:")
        print()
        print("  X player algorithm:")
        print("  [1] Competition (RECOMMENDED)")
        print("  [2] MCTS")
        print("  [3] Minimax")
        print("  [4] Hybrid")
        
        x_choice = input(f"\n  {Colors.GREEN}X algorithm [1-4]: {Colors.ENDC}").strip()
        x_algo = {'1': 'competition', '2': 'mcts', '3': 'minimax', '4': 'hybrid'}.get(x_choice, 'competition')
        
        print()
        print("  O player algorithm:")
        print("  [1] Competition (RECOMMENDED)")
        print("  [2] MCTS")
        print("  [3] Minimax")
        print("  [4] Hybrid")
        
        o_choice = input(f"\n  {Colors.GREEN}O algorithm [1-4]: {Colors.ENDC}").strip()
        o_algo = {'1': 'competition', '2': 'mcts', '3': 'minimax', '4': 'hybrid'}.get(o_choice, 'mcts')
        
        speed = input(f"\n  {Colors.GREEN}Speed (1=slow, 2=medium, 3=fast) [1-3]: {Colors.ENDC}").strip()
        delay = {'1': 1.5, '2': 0.8, '3': 0.3}.get(speed, 0.8)
        
        # Reinitialize with chosen settings
        self.engines = {
            'X': self._create_engine(x_algo, self.time_limit),
            'O': self._create_engine(o_algo, self.time_limit)
        }
        self.algorithm_names = {'X': x_algo.upper(), 'O': o_algo.upper()}
        self.delay = delay
        self.state = GameState()
        
        print(f"\n  {Colors.YELLOW}Starting battle...{Colors.ENDC}")
        time.sleep(1)
        
        last_move = None
        
        while not self.state.is_terminal():
            self.clear_screen()
            self.print_board(last_move)
            
            current = self.state.current_player
            print(f"  {Colors.YELLOW}{self.algorithm_names[current]} thinking...{Colors.ENDC}")
            
            engine = self.engines[current]
            move = engine.get_best_move(self.state)
            
            if move:
                self.state.make_move(move)
                last_move = move
            else:
                break
            
            time.sleep(self.delay)
        
        # Game over
        self.clear_screen()
        self.print_board(last_move)
        
        if self.state.winner:
            winner_algo = self.algorithm_names[self.state.winner]
            color = Colors.RED if self.state.winner == 'X' else Colors.BLUE
            print(f"""
{color}{Colors.BOLD}
  ╔═══════════════════════════════════════╗
  ║         {self.state.winner} ({winner_algo}) WINS!         
  ╚═══════════════════════════════════════╝
{Colors.ENDC}
""")
        else:
            print(f"""
{Colors.YELLOW}{Colors.BOLD}
  ╔═══════════════════════════════════════╗
  ║              DRAW!                    ║
  ╚═══════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print(f"  Game lasted {len(self.state.move_history)} moves")
        print()


class AITournament:
    """Run a tournament between multiple AI algorithms"""
    
    def __init__(self, time_limit=0.5, games_per_match=4):
        self.time_limit = time_limit
        self.games_per_match = games_per_match
        self.algorithms = ['competition', 'mcts', 'minimax', 'hybrid']
    
    def run(self):
        """Run the tournament"""
        os.system('clear' if os.name == 'posix' else 'cls')
        
        print(f"""
{Colors.BOLD}{Colors.CYAN}
╔═══════════════════════════════════════════════════════════╗
║                   AI TOURNAMENT                           ║
╚═══════════════════════════════════════════════════════════╝
{Colors.ENDC}
""")
        
        print("  Algorithms: Competition, MCTS, Minimax, Hybrid")
        print(f"  Games per matchup: {self.games_per_match}")
        print(f"  Time per move: {self.time_limit}s")
        print()
        
        input(f"  {Colors.GREEN}Press Enter to start...{Colors.ENDC}")
        print()
        
        # Results tracking
        results = {algo: {'wins': 0, 'losses': 0, 'draws': 0} for algo in self.algorithms}
        
        total_matches = len(self.algorithms) * (len(self.algorithms) - 1) * self.games_per_match
        match_num = 0
        
        for algo1 in self.algorithms:
            for algo2 in self.algorithms:
                if algo1 == algo2:
                    continue
                
                for game in range(self.games_per_match):
                    match_num += 1
                    
                    print(f"  [{match_num}/{total_matches}] "
                          f"{algo1.upper()} vs {algo2.upper()} (Game {game+1})...", end=' ')
                    
                    # Play game
                    winner = self._play_game(algo1, algo2)
                    
                    if winner == 'X':
                        results[algo1]['wins'] += 1
                        results[algo2]['losses'] += 1
                        print(f"{Colors.GREEN}{algo1.upper()} wins{Colors.ENDC}")
                    elif winner == 'O':
                        results[algo2]['wins'] += 1
                        results[algo1]['losses'] += 1
                        print(f"{Colors.GREEN}{algo2.upper()} wins{Colors.ENDC}")
                    else:
                        results[algo1]['draws'] += 1
                        results[algo2]['draws'] += 1
                        print(f"{Colors.YELLOW}Draw{Colors.ENDC}")
        
        # Print results
        print()
        print(f"{Colors.BOLD}═══════════════════════════════════════════════════════{Colors.ENDC}")
        print(f"{Colors.BOLD}                    TOURNAMENT RESULTS{Colors.ENDC}")
        print(f"{Colors.BOLD}═══════════════════════════════════════════════════════{Colors.ENDC}")
        print()
        print(f"  {'Algorithm':<12} {'Wins':>8} {'Losses':>8} {'Draws':>8} {'Win Rate':>10}")
        print(f"  {'-'*48}")
        
        sorted_algos = sorted(self.algorithms, 
                             key=lambda a: results[a]['wins'], 
                             reverse=True)
        
        for algo in sorted_algos:
            r = results[algo]
            total = r['wins'] + r['losses'] + r['draws']
            win_rate = r['wins'] / total * 100 if total > 0 else 0
            
            print(f"  {algo.upper():<12} {r['wins']:>8} {r['losses']:>8} "
                  f"{r['draws']:>8} {win_rate:>9.1f}%")
        
        print()
        print(f"  {Colors.GREEN}Champion: {sorted_algos[0].upper()}{Colors.ENDC}")
        print()
    
    def _play_game(self, x_algo, o_algo):
        """Play a single game and return winner"""
        state = GameState()
        
        engines = {
            'X': self._create_engine(x_algo),
            'O': self._create_engine(o_algo)
        }
        
        while not state.is_terminal():
            current = state.current_player
            engine = engines[current]
            
            move = engine.get_best_move(state)
            if move is None:
                break
            
            state.make_move(move)
        
        return state.winner
    
    def _create_engine(self, algorithm):
        """Create an AI engine"""
        if algorithm == 'competition':
            return CompetitionEngine(time_limit=self.time_limit, aggression=1.2)
        elif algorithm == 'mcts':
            return MCTSEngine(time_limit=self.time_limit)
        elif algorithm == 'minimax':
            return MinimaxEngine(max_depth=6, time_limit=self.time_limit)
        else:
            return HybridEngine(time_limit=self.time_limit)


def main():
    """Entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Watch AI battle')
    parser.add_argument('--tournament', '-t', action='store_true',
                       help='Run tournament mode')
    
    args = parser.parse_args()
    
    if args.tournament:
        tournament = AITournament()
        tournament.run()
    else:
        battle = AIBattle()
        battle.watch()


if __name__ == '__main__':
    main()
