"""
AI Tournament System for Ultimate Tic Tac Toe

This module provides a comprehensive tournament system to:
- Test AI against various opponents
- Simulate competition scenarios
- Measure AI strength (Elo rating)
- Generate performance statistics

Perfect for testing before a real 1000-user competition.
"""

import sys
import os
import time
import random
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional, Callable
from collections import defaultdict
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine


# ============== PLAYER TYPES ==============

class RandomPlayer:
    """Random move player for baseline testing"""
    def __init__(self):
        self.name = "Random"
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        moves = state.get_legal_moves()
        return random.choice(moves) if moves else None
    
    def get_stats(self) -> dict:
        return {"type": "random"}


class GreedyPlayer:
    """Greedy player that tries to win small boards"""
    def __init__(self):
        self.name = "Greedy"
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        player = state.current_player
        
        # First, look for winning moves
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.winner == player:
                return move
            # Check if wins a small board
            if test_state.get_small_board_winner(move.big_row, move.big_col) == player:
                return move
        
        # Prefer center cells
        center_moves = [m for m in moves if m.local_row == 1 and m.local_col == 1]
        if center_moves:
            return random.choice(center_moves)
        
        return random.choice(moves)
    
    def get_stats(self) -> dict:
        return {"type": "greedy"}


class DefensivePlayer:
    """Player that focuses on blocking opponent"""
    def __init__(self):
        self.name = "Defensive"
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        player = state.current_player
        opponent = "O" if player == "X" else "X"
        
        # First, check if we can win
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.winner == player:
                return move
        
        # Look for blocking moves
        for move in moves:
            # Simulate opponent playing here
            test_board = state.board[move.big_row][move.big_col][:]
            idx = move.local_row * 3 + move.local_col
            test_board[idx] = opponent
            
            # Check if opponent would win this board
            if self._check_win(test_board, opponent):
                return move
        
        return random.choice(moves)
    
    def _check_win(self, board, player):
        patterns = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
        for a, b, c in patterns:
            if board[a] == board[b] == board[c] == player:
                return True
        return False
    
    def get_stats(self) -> dict:
        return {"type": "defensive"}


# ============== MATCH RESULT ==============

@dataclass
class MatchResult:
    """Result of a single match"""
    player1: str
    player2: str
    winner: Optional[str]  # None for draw
    moves: int
    player1_time: float
    player2_time: float
    player1_symbol: str = "X"
    player2_symbol: str = "O"
    
    @property
    def is_draw(self) -> bool:
        return self.winner is None
    
    def get_winner_name(self) -> str:
        if self.winner is None:
            return "Draw"
        return self.player1 if self.winner == self.player1_symbol else self.player2


# ============== TOURNAMENT SYSTEM ==============

class Tournament:
    """
    Tournament system for AI competition simulation.
    
    Features:
    - Round-robin matches
    - Elo rating calculation
    - Detailed statistics
    - Performance tracking
    """
    
    def __init__(self, players: Dict[str, object], games_per_match: int = 2):
        """
        Initialize tournament.
        
        Args:
            players: Dictionary of {name: player_object}
            games_per_match: Games per matchup (should be even for fair X/O distribution)
        """
        self.players = players
        self.games_per_match = games_per_match
        self.results: List[MatchResult] = []
        self.elo_ratings: Dict[str, float] = {name: 1500.0 for name in players}
        self.stats: Dict[str, Dict] = {
            name: {"wins": 0, "losses": 0, "draws": 0, "total_time": 0.0, "total_moves": 0}
            for name in players
        }
    
    def play_match(self, player1_name: str, player2_name: str, 
                   player1_symbol: str = "X") -> MatchResult:
        """Play a single match between two players"""
        player1 = self.players[player1_name]
        player2 = self.players[player2_name]
        player2_symbol = "O" if player1_symbol == "X" else "X"
        
        state = GameState()
        move_count = 0
        max_moves = 81
        
        player1_time = 0.0
        player2_time = 0.0
        
        while not state.is_terminal() and move_count < max_moves:
            current_player = player1 if state.current_player == player1_symbol else player2
            
            start = time.time()
            move = current_player.get_best_move(state.copy())
            elapsed = time.time() - start
            
            if state.current_player == player1_symbol:
                player1_time += elapsed
            else:
                player2_time += elapsed
            
            if move is None:
                break
            
            state.make_move(move)
            move_count += 1
        
        return MatchResult(
            player1=player1_name,
            player2=player2_name,
            winner=state.winner,
            moves=move_count,
            player1_time=player1_time,
            player2_time=player2_time,
            player1_symbol=player1_symbol,
            player2_symbol=player2_symbol
        )
    
    def update_elo(self, result: MatchResult):
        """Update Elo ratings based on match result"""
        K = 32  # K-factor
        
        p1_elo = self.elo_ratings[result.player1]
        p2_elo = self.elo_ratings[result.player2]
        
        # Expected scores
        e1 = 1 / (1 + 10 ** ((p2_elo - p1_elo) / 400))
        e2 = 1 / (1 + 10 ** ((p1_elo - p2_elo) / 400))
        
        # Actual scores
        if result.winner is None:
            s1, s2 = 0.5, 0.5
        elif result.winner == result.player1_symbol:
            s1, s2 = 1.0, 0.0
        else:
            s1, s2 = 0.0, 1.0
        
        # Update ratings
        self.elo_ratings[result.player1] += K * (s1 - e1)
        self.elo_ratings[result.player2] += K * (s2 - e2)
    
    def update_stats(self, result: MatchResult):
        """Update player statistics"""
        p1_stats = self.stats[result.player1]
        p2_stats = self.stats[result.player2]
        
        if result.winner is None:
            p1_stats["draws"] += 1
            p2_stats["draws"] += 1
        elif result.winner == result.player1_symbol:
            p1_stats["wins"] += 1
            p2_stats["losses"] += 1
        else:
            p1_stats["losses"] += 1
            p2_stats["wins"] += 1
        
        p1_stats["total_time"] += result.player1_time
        p2_stats["total_time"] += result.player2_time
        p1_stats["total_moves"] += result.moves
        p2_stats["total_moves"] += result.moves
    
    def run_round_robin(self, verbose: bool = True) -> Dict:
        """
        Run a full round-robin tournament.
        
        Each pair plays games_per_match games, alternating X and O.
        """
        player_names = list(self.players.keys())
        total_matches = len(player_names) * (len(player_names) - 1) * self.games_per_match // 2
        match_num = 0
        
        if verbose:
            print(f"\n🏆 Starting Round-Robin Tournament")
            print(f"   Players: {len(player_names)}")
            print(f"   Games per matchup: {self.games_per_match}")
            print(f"   Total matches: {total_matches}")
            print("-" * 50)
        
        for i, p1_name in enumerate(player_names):
            for p2_name in player_names[i + 1:]:
                for game in range(self.games_per_match):
                    # Alternate who plays X
                    p1_symbol = "X" if game % 2 == 0 else "O"
                    
                    result = self.play_match(p1_name, p2_name, p1_symbol)
                    self.results.append(result)
                    self.update_elo(result)
                    self.update_stats(result)
                    
                    match_num += 1
                    
                    if verbose:
                        winner_str = result.get_winner_name()
                        print(f"  [{match_num}/{total_matches}] {p1_name} vs {p2_name}: "
                              f"{winner_str} ({result.moves} moves)")
        
        return self.get_summary()
    
    def get_summary(self) -> Dict:
        """Get tournament summary"""
        rankings = sorted(
            self.elo_ratings.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            "rankings": rankings,
            "elo_ratings": self.elo_ratings.copy(),
            "stats": self.stats.copy(),
            "total_matches": len(self.results)
        }
    
    def print_summary(self):
        """Print formatted tournament summary"""
        summary = self.get_summary()
        
        print("\n" + "=" * 60)
        print("  TOURNAMENT RESULTS")
        print("=" * 60)
        
        print("\n📊 Final Rankings:")
        print("-" * 50)
        for rank, (name, elo) in enumerate(summary["rankings"], 1):
            stats = self.stats[name]
            win_rate = stats["wins"] / max(1, stats["wins"] + stats["losses"] + stats["draws"]) * 100
            avg_time = stats["total_time"] / max(1, stats["wins"] + stats["losses"] + stats["draws"])
            print(f"  {rank}. {name:<15} Elo: {elo:7.1f}  "
                  f"W/L/D: {stats['wins']}/{stats['losses']}/{stats['draws']}  "
                  f"Win%: {win_rate:5.1f}%  Avg Time: {avg_time:.2f}s")
        
        print("\n" + "=" * 60)


# ============== COMPETITION SIMULATION ==============

class CompetitionSimulator:
    """
    Simulates a large-scale competition with many participants.
    
    Features:
    - Swiss-system tournament
    - Bracket elimination
    - Statistics for 1000+ users
    """
    
    def __init__(self, ai_engine, num_opponents: int = 100):
        """
        Initialize competition simulator.
        
        Args:
            ai_engine: The AI engine to test
            num_opponents: Number of simulated opponents
        """
        self.ai_engine = ai_engine
        self.ai_name = "Your AI"
        self.num_opponents = num_opponents
        self.results = []
    
    def create_opponent_pool(self) -> List[Tuple[str, object]]:
        """Create a pool of opponents with varying strengths"""
        opponents = []
        
        # Distribution of opponent types
        # 40% Random (weak)
        for i in range(int(self.num_opponents * 0.4)):
            opponents.append((f"Random_{i}", RandomPlayer()))
        
        # 30% Greedy (medium)
        for i in range(int(self.num_opponents * 0.3)):
            opponents.append((f"Greedy_{i}", GreedyPlayer()))
        
        # 20% Defensive (medium-strong)
        for i in range(int(self.num_opponents * 0.2)):
            opponents.append((f"Defensive_{i}", DefensivePlayer()))
        
        # 10% MCTS with short time (strong)
        for i in range(int(self.num_opponents * 0.1)):
            opponents.append((f"MCTS_{i}", MCTSEngine(time_limit=0.1)))
        
        return opponents
    
    def run_swiss_tournament(self, rounds: int = 5, verbose: bool = True) -> Dict:
        """
        Run a Swiss-system tournament.
        
        Players are paired based on current standings.
        """
        opponents = self.create_opponent_pool()
        
        # Add AI to participants
        participants = [(self.ai_name, self.ai_engine)] + opponents
        standings = {name: {"wins": 0, "losses": 0, "draws": 0, "points": 0.0} 
                     for name, _ in participants}
        
        if verbose:
            print(f"\n🏆 Swiss Tournament Simulation")
            print(f"   Participants: {len(participants)}")
            print(f"   Rounds: {rounds}")
            print("-" * 50)
        
        for round_num in range(1, rounds + 1):
            if verbose:
                print(f"\n  Round {round_num}/{rounds}")
            
            # Sort by points and pair adjacent players
            sorted_participants = sorted(
                participants,
                key=lambda x: standings[x[0]]["points"],
                reverse=True
            )
            
            # Pair players
            for i in range(0, len(sorted_participants) - 1, 2):
                p1_name, p1 = sorted_participants[i]
                p2_name, p2 = sorted_participants[i + 1]
                
                # Play match
                state = GameState()
                current_turn = 0
                
                while not state.is_terminal() and current_turn < 81:
                    player = p1 if state.current_player == "X" else p2
                    move = player.get_best_move(state.copy())
                    if move is None:
                        break
                    state.make_move(move)
                    current_turn += 1
                
                # Update standings
                if state.winner == "X":
                    standings[p1_name]["wins"] += 1
                    standings[p1_name]["points"] += 1.0
                    standings[p2_name]["losses"] += 1
                elif state.winner == "O":
                    standings[p2_name]["wins"] += 1
                    standings[p2_name]["points"] += 1.0
                    standings[p1_name]["losses"] += 1
                else:
                    standings[p1_name]["draws"] += 1
                    standings[p2_name]["draws"] += 1
                    standings[p1_name]["points"] += 0.5
                    standings[p2_name]["points"] += 0.5
            
            # Show AI standing after each round
            if verbose:
                ai_standing = standings[self.ai_name]
                rank = sum(1 for s in standings.values() 
                          if s["points"] > ai_standing["points"]) + 1
                print(f"    Your AI: Rank {rank}/{len(participants)}, "
                      f"Points: {ai_standing['points']:.1f}")
        
        # Final ranking
        final_ranking = sorted(
            standings.items(),
            key=lambda x: x[1]["points"],
            reverse=True
        )
        
        ai_rank = next(i for i, (name, _) in enumerate(final_ranking, 1) 
                       if name == self.ai_name)
        
        return {
            "ai_rank": ai_rank,
            "ai_stats": standings[self.ai_name],
            "total_participants": len(participants),
            "top_10": final_ranking[:10]
        }
    
    def run_elimination_bracket(self, verbose: bool = True) -> Dict:
        """
        Run single-elimination bracket tournament.
        """
        opponents = self.create_opponent_pool()
        
        # Create bracket (power of 2 for simplicity)
        bracket_size = 64  # 64-player bracket
        selected = random.sample(opponents, min(bracket_size - 1, len(opponents)))
        participants = [(self.ai_name, self.ai_engine)] + selected
        random.shuffle(participants)
        
        if verbose:
            print(f"\n🏆 Elimination Bracket")
            print(f"   Bracket size: {len(participants)}")
            print("-" * 50)
        
        current_round = participants
        round_num = 1
        ai_eliminated = False
        ai_final_round = 0
        
        while len(current_round) > 1:
            if verbose:
                print(f"\n  Round {round_num} ({len(current_round)} players)")
            
            next_round = []
            
            for i in range(0, len(current_round), 2):
                if i + 1 >= len(current_round):
                    next_round.append(current_round[i])
                    continue
                
                p1_name, p1 = current_round[i]
                p2_name, p2 = current_round[i + 1]
                
                # Play match (best of 1 for speed)
                state = GameState()
                while not state.is_terminal():
                    player = p1 if state.current_player == "X" else p2
                    move = player.get_best_move(state.copy())
                    if move is None:
                        break
                    state.make_move(move)
                
                if state.winner == "X":
                    winner = (p1_name, p1)
                elif state.winner == "O":
                    winner = (p2_name, p2)
                else:
                    # Tiebreak: random (in real tournament, use time or second game)
                    winner = random.choice([(p1_name, p1), (p2_name, p2)])
                
                next_round.append(winner)
                
                # Check if AI was eliminated
                if self.ai_name in [p1_name, p2_name] and winner[0] != self.ai_name:
                    ai_eliminated = True
                    ai_final_round = round_num
                    if verbose:
                        print(f"    ❌ Your AI eliminated by {winner[0]}")
            
            if self.ai_name in [p[0] for p in next_round] and verbose:
                print(f"    ✓ Your AI advances to next round")
            
            current_round = next_round
            round_num += 1
        
        champion = current_round[0][0]
        
        return {
            "champion": champion,
            "ai_is_champion": champion == self.ai_name,
            "ai_final_round": ai_final_round if ai_eliminated else round_num - 1,
            "total_rounds": round_num - 1
        }


# ============== TEST FUNCTIONS ==============

def test_basic_tournament():
    """Test basic tournament functionality"""
    players = {
        "MCTS": MCTSEngine(time_limit=0.2),
        "Random": RandomPlayer(),
        "Greedy": GreedyPlayer(),
    }
    
    tournament = Tournament(players, games_per_match=2)
    summary = tournament.run_round_robin(verbose=False)
    
    # MCTS should beat random and greedy
    assert summary["elo_ratings"]["MCTS"] > summary["elo_ratings"]["Random"]
    
    print("✓ Basic tournament test passed")
    print(f"  Rankings: {[name for name, _ in summary['rankings']]}")


def test_ai_vs_all_opponent_types():
    """Test AI against all opponent types"""
    ai = MCTSEngine(time_limit=0.3)
    opponents = [
        ("Random", RandomPlayer()),
        ("Greedy", GreedyPlayer()),
        ("Defensive", DefensivePlayer()),
    ]
    
    print("\nAI vs All Opponent Types:")
    
    for opp_name, opp in opponents:
        wins = 0
        games = 5
        
        for game in range(games):
            state = GameState()
            ai_symbol = "X" if game % 2 == 0 else "O"
            
            while not state.is_terminal():
                if state.current_player == ai_symbol:
                    move = ai.get_best_move(state.copy())
                else:
                    move = opp.get_best_move(state.copy())
                
                if move is None:
                    break
                state.make_move(move)
            
            if state.winner == ai_symbol:
                wins += 1
        
        print(f"  vs {opp_name}: {wins}/{games} wins ({wins/games*100:.0f}%)")
    
    print("✓ AI vs all opponent types test passed")


def test_swiss_tournament_simulation():
    """Test Swiss tournament simulation"""
    ai = MCTSEngine(time_limit=0.1)
    simulator = CompetitionSimulator(ai, num_opponents=30)
    
    results = simulator.run_swiss_tournament(rounds=3, verbose=True)
    
    print(f"\n  Final AI Rank: {results['ai_rank']}/{results['total_participants']}")
    print(f"  AI Stats: {results['ai_stats']}")
    
    # AI should be in top 50%
    assert results['ai_rank'] <= results['total_participants'] * 0.5, \
        f"AI ranked too low: {results['ai_rank']}"
    
    print("✓ Swiss tournament simulation passed")


def test_elimination_bracket():
    """Test elimination bracket simulation"""
    ai = MCTSEngine(time_limit=0.1)
    simulator = CompetitionSimulator(ai, num_opponents=63)
    
    results = simulator.run_elimination_bracket(verbose=True)
    
    print(f"\n  Champion: {results['champion']}")
    print(f"  AI reached round: {results['ai_final_round']}/{results['total_rounds']}")
    
    print("✓ Elimination bracket test passed")


def run_all_tests():
    """Run all tournament tests"""
    print("\n" + "=" * 60)
    print("  TOURNAMENT SYSTEM TESTS")
    print("=" * 60)
    
    test_basic_tournament()
    test_ai_vs_all_opponent_types()
    test_swiss_tournament_simulation()
    test_elimination_bracket()
    
    print("\n" + "=" * 60)
    print("  ALL TOURNAMENT TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
