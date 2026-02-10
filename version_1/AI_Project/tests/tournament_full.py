#!/usr/bin/env python3
"""
AI Tournament System - Comprehensive Algorithm Comparison

This module provides a complete tournament system for evaluating
and comparing different AI algorithms.

Usage:
    python tournament.py              # Quick tournament
    python tournament.py full         # Full tournament (more games)
    python tournament.py benchmark    # Performance benchmark
    python tournament.py timing        # Per-move timing benchmark
"""

import sys
import os
import time
import random
from dataclasses import dataclass, field
from typing import List, Dict, Callable, Optional, Tuple
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine, AdaptiveEngine


@dataclass
class EngineConfig:
    """Configuration for an AI engine"""
    name: str
    factory: Callable
    description: str = ""


@dataclass
class GameResult:
    """Result of a single game"""
    winner: Optional[str]
    moves: int
    x_time: float
    o_time: float
    x_engine: str
    o_engine: str


@dataclass
class MatchResult:
    """Result of a match between two engines"""
    engine1: str
    engine2: str
    engine1_wins: int = 0
    engine2_wins: int = 0
    draws: int = 0
    games: List[GameResult] = field(default_factory=list)
    
    @property
    def total_games(self) -> int:
        return self.engine1_wins + self.engine2_wins + self.draws
    
    @property
    def engine1_score(self) -> float:
        return self.engine1_wins + 0.5 * self.draws
    
    @property
    def engine2_score(self) -> float:
        return self.engine2_wins + 0.5 * self.draws


class RandomEngine:
    """Baseline random engine"""
    name = "Random"
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        moves = state.get_legal_moves()
        return random.choice(moves) if moves else None
    
    def get_stats(self) -> dict:
        return {}


class SmartRandomEngine:
    """Slightly smarter random for comparison"""
    name = "SmartRandom"
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        # Check for winning moves
        for move in moves:
            test = state.copy()
            test.make_move(move)
            if test.winner == state.current_player:
                return move
        
        # Prefer center
        center = [m for m in moves if (m.local_row, m.local_col) == (1, 1)]
        if center:
            return random.choice(center)
        
        # Prefer corners
        corners = [m for m in moves if (m.local_row, m.local_col) in 
                  [(0,0), (0,2), (2,0), (2,2)]]
        if corners:
            return random.choice(corners)
        
        return random.choice(moves)
    
    def get_stats(self) -> dict:
        return {}


class Tournament:
    """
    Complete tournament system for AI evaluation.
    
    Features:
    - Round-robin tournament
    - ELO rating calculation
    - Detailed statistics
    - Performance tracking
    """
    
    def __init__(self, engines: List[EngineConfig], games_per_match: int = 4):
        """
        Initialize tournament.
        
        Args:
            engines: List of engine configurations
            games_per_match: Number of games per match (should be even)
        """
        self.engines = engines
        self.games_per_match = games_per_match
        self.results: Dict[Tuple[str, str], MatchResult] = {}
        self.elo_ratings: Dict[str, float] = {e.name: 1500 for e in engines}
        self.stats: Dict[str, Dict] = defaultdict(lambda: {
            'wins': 0, 'losses': 0, 'draws': 0, 
            'total_time': 0.0, 'games_played': 0
        })
    
    def play_game(self, engine_x_config: EngineConfig, 
                  engine_o_config: EngineConfig,
                  verbose: bool = False) -> GameResult:
        """Play a single game between two engines."""
        engine_x = engine_x_config.factory()
        engine_o = engine_o_config.factory()
        
        state = GameState()
        x_time = 0.0
        o_time = 0.0
        move_count = 0
        
        while not state.is_terminal() and move_count < 81:
            engine = engine_x if state.current_player == "X" else engine_o
            
            start = time.time()
            move = engine.get_best_move(state)
            elapsed = time.time() - start
            
            if state.current_player == "X":
                x_time += elapsed
            else:
                o_time += elapsed
            
            if move is None:
                break
            
            if verbose:
                print(f"  {state.current_player}: {move} ({elapsed:.2f}s)")
            
            state.make_move(move)
            move_count += 1
        
        return GameResult(
            winner=state.winner,
            moves=move_count,
            x_time=x_time,
            o_time=o_time,
            x_engine=engine_x_config.name,
            o_engine=engine_o_config.name
        )
    
    def play_match(self, engine1: EngineConfig, engine2: EngineConfig,
                   verbose: bool = False) -> MatchResult:
        """
        Play a match between two engines.
        Alternates who plays X.
        """
        result = MatchResult(engine1.name, engine2.name)
        
        for game_num in range(self.games_per_match):
            # Alternate who plays X
            if game_num % 2 == 0:
                x_config, o_config = engine1, engine2
            else:
                x_config, o_config = engine2, engine1
            
            if verbose:
                print(f"  Game {game_num + 1}: {x_config.name} (X) vs {o_config.name} (O)")
            
            game_result = self.play_game(x_config, o_config, verbose=False)
            result.games.append(game_result)
            
            # Update match result
            if game_result.winner == "X":
                if x_config == engine1:
                    result.engine1_wins += 1
                else:
                    result.engine2_wins += 1
            elif game_result.winner == "O":
                if o_config == engine1:
                    result.engine1_wins += 1
                else:
                    result.engine2_wins += 1
            else:
                result.draws += 1
            
            # Update stats
            self._update_stats(game_result, x_config.name, o_config.name)
        
        return result
    
    def _update_stats(self, result: GameResult, x_name: str, o_name: str):
        """Update running statistics."""
        self.stats[x_name]['total_time'] += result.x_time
        self.stats[o_name]['total_time'] += result.o_time
        self.stats[x_name]['games_played'] += 1
        self.stats[o_name]['games_played'] += 1
        
        if result.winner == "X":
            self.stats[x_name]['wins'] += 1
            self.stats[o_name]['losses'] += 1
        elif result.winner == "O":
            self.stats[o_name]['wins'] += 1
            self.stats[x_name]['losses'] += 1
        else:
            self.stats[x_name]['draws'] += 1
            self.stats[o_name]['draws'] += 1
    
    def update_elo(self, winner: str, loser: str, draw: bool = False):
        """Update ELO ratings after a game."""
        K = 32  # K-factor
        
        # Expected scores
        exp_winner = 1 / (1 + 10 ** ((self.elo_ratings[loser] - self.elo_ratings[winner]) / 400))
        exp_loser = 1 - exp_winner
        
        if draw:
            actual_winner = 0.5
            actual_loser = 0.5
        else:
            actual_winner = 1.0
            actual_loser = 0.0
        
        self.elo_ratings[winner] += K * (actual_winner - exp_winner)
        self.elo_ratings[loser] += K * (actual_loser - exp_loser)
    
    def run_round_robin(self, verbose: bool = True) -> Dict[str, int]:
        """
        Run a round-robin tournament.
        Each engine plays against every other engine.
        """
        if verbose:
            print("\n" + "=" * 70)
            print("  ULTIMATE TIC TAC TOE - AI TOURNAMENT")
            print("=" * 70)
            print(f"\nParticipants ({len(self.engines)}):")
            for e in self.engines:
                print(f"  • {e.name}: {e.description}")
            print(f"\nGames per match: {self.games_per_match}")
            print("-" * 70)
        
        scores = {e.name: 0 for e in self.engines}
        total_matches = len(self.engines) * (len(self.engines) - 1) // 2
        match_num = 0
        
        for i, engine1 in enumerate(self.engines):
            for engine2 in self.engines[i+1:]:
                match_num += 1
                
                if verbose:
                    print(f"\nMatch {match_num}/{total_matches}: {engine1.name} vs {engine2.name}")
                
                result = self.play_match(engine1, engine2, verbose=verbose)
                self.results[(engine1.name, engine2.name)] = result
                
                # Update scores (1 point per win, 0.5 per draw)
                scores[engine1.name] += result.engine1_wins
                scores[engine2.name] += result.engine2_wins
                scores[engine1.name] += 0.5 * result.draws
                scores[engine2.name] += 0.5 * result.draws
                
                # Update ELO
                for game in result.games:
                    if game.winner == "X":
                        self.update_elo(game.x_engine, game.o_engine)
                    elif game.winner == "O":
                        self.update_elo(game.o_engine, game.x_engine)
                    else:
                        self.update_elo(game.x_engine, game.o_engine, draw=True)
                
                if verbose:
                    print(f"  Result: {engine1.name} {result.engine1_wins} - "
                          f"{result.engine2_wins} {engine2.name} "
                          f"({result.draws} draws)")
        
        return scores
    
    def print_standings(self, scores: Dict[str, float]):
        """Print final tournament standings."""
        print("\n" + "=" * 70)
        print("  FINAL STANDINGS")
        print("=" * 70)
        
        sorted_engines = sorted(scores.items(), key=lambda x: (-x[1], -self.elo_ratings[x[0]]))
        
        print(f"\n{'Rank':<6}{'Engine':<20}{'Score':<10}{'W-L-D':<15}{'ELO':<10}{'Avg Time':<10}")
        print("-" * 70)
        
        for rank, (name, score) in enumerate(sorted_engines, 1):
            s = self.stats[name]
            wld = f"{s['wins']}-{s['losses']}-{s['draws']}"
            elo = int(self.elo_ratings[name])
            avg_time = s['total_time'] / max(s['games_played'], 1)
            
            medal = ""
            if rank == 1:
                medal = "🥇 "
            elif rank == 2:
                medal = "🥈 "
            elif rank == 3:
                medal = "🥉 "
            
            print(f"{medal}{rank:<4}{name:<20}{score:<10.1f}{wld:<15}{elo:<10}{avg_time:<10.2f}s")
        
        print("-" * 70)
    
    def print_head_to_head(self):
        """Print head-to-head results matrix."""
        print("\n" + "=" * 70)
        print("  HEAD-TO-HEAD RESULTS")
        print("=" * 70 + "\n")
        
        names = [e.name for e in self.engines]
        
        # Header
        print(f"{'':15}", end="")
        for name in names:
            print(f"{name[:8]:>10}", end="")
        print()
        print("-" * (15 + 10 * len(names)))
        
        # Matrix
        for name1 in names:
            print(f"{name1[:14]:15}", end="")
            for name2 in names:
                if name1 == name2:
                    print(f"{'---':>10}", end="")
                else:
                    key = (name1, name2) if (name1, name2) in self.results else (name2, name1)
                    if key in self.results:
                        r = self.results[key]
                        if key[0] == name1:
                            score = f"{r.engine1_wins}-{r.engine2_wins}"
                        else:
                            score = f"{r.engine2_wins}-{r.engine1_wins}"
                        print(f"{score:>10}", end="")
                    else:
                        print(f"{'N/A':>10}", end="")
            print()
    
    def print_detailed_stats(self):
        """Print detailed statistics for each engine."""
        print("\n" + "=" * 70)
        print("  DETAILED STATISTICS")
        print("=" * 70)
        
        for engine in self.engines:
            s = self.stats[engine.name]
            total = s['wins'] + s['losses'] + s['draws']
            if total == 0:
                continue
            
            print(f"\n{engine.name}:")
            print(f"  Games Played: {total}")
            print(f"  Win Rate: {100 * s['wins'] / total:.1f}%")
            print(f"  Draw Rate: {100 * s['draws'] / total:.1f}%")
            print(f"  Total Time: {s['total_time']:.2f}s")
            print(f"  Avg Time/Game: {s['total_time'] / total:.2f}s")
            print(f"  Final ELO: {int(self.elo_ratings[engine.name])}")


def create_standard_engines(time_limit: float = 0.3) -> List[EngineConfig]:
    """Create standard set of engines for tournament."""
    return [
        EngineConfig(
            name="MCTS",
            factory=lambda t=time_limit: MCTSEngine(time_limit=t, use_smart_simulation=True),
            description="Monte Carlo Tree Search with smart simulation"
        ),
        EngineConfig(
            name="SmartRandom",
            factory=SmartRandomEngine,
            description="Heuristic random baseline"
        ),
        EngineConfig(
            name="Random",
            factory=RandomEngine,
            description="Pure random baseline"
        ),
    ]


def create_full_engines(time_limit: float = 0.5) -> List[EngineConfig]:
    """Create full set of engines for comprehensive tournament."""
    return [
        EngineConfig(
            name="MCTS",
            factory=lambda t=time_limit: MCTSEngine(time_limit=t, use_smart_simulation=True),
            description="Monte Carlo Tree Search with smart simulation"
        ),
        EngineConfig(
            name="Minimax",
            factory=lambda t=time_limit: MinimaxEngine(max_depth=4, time_limit=t),
            description="Minimax with Alpha-Beta pruning"
        ),
        EngineConfig(
            name="Hybrid",
            factory=lambda t=time_limit: HybridEngine(time_limit=t),
            description="MCTS + Minimax hybrid"
        ),
        EngineConfig(
            name="SmartRandom",
            factory=SmartRandomEngine,
            description="Heuristic random baseline"
        ),
        EngineConfig(
            name="Random",
            factory=RandomEngine,
            description="Pure random baseline"
        ),
    ]


def quick_tournament():
    """Run a quick tournament with fewer games."""
    print("\n🎮 QUICK TOURNAMENT")
    engines = create_standard_engines(time_limit=0.15)
    tournament = Tournament(engines, games_per_match=2)
    scores = tournament.run_round_robin(verbose=True)
    tournament.print_standings(scores)
    tournament.print_head_to_head()
    return tournament


def full_tournament():
    """Run a comprehensive tournament."""
    print("\n🏆 FULL TOURNAMENT")
    engines = create_full_engines(time_limit=0.3)
    tournament = Tournament(engines, games_per_match=4)
    scores = tournament.run_round_robin(verbose=True)
    tournament.print_standings(scores)
    tournament.print_head_to_head()
    tournament.print_detailed_stats()
    return tournament


def benchmark_engines():
    """Benchmark engine performance."""
    print("\n⚡ PERFORMANCE BENCHMARK")
    print("=" * 70)
    
    engines = [
        ("MCTS 0.5s", lambda: MCTSEngine(time_limit=0.5)),
        ("MCTS 1.0s", lambda: MCTSEngine(time_limit=1.0)),
        ("MCTS 2.0s", lambda: MCTSEngine(time_limit=2.0)),
        ("Minimax D4", lambda: MinimaxEngine(max_depth=4, time_limit=2.0)),
        ("Minimax D6", lambda: MinimaxEngine(max_depth=6, time_limit=2.0)),
        ("Hybrid 1.0s", lambda: HybridEngine(time_limit=1.0)),
    ]
    
    state = GameState()
    
    print(f"\n{'Engine':<20}{'Time':<12}{'Iterations':<15}{'Move':<25}")
    print("-" * 70)
    
    for name, factory in engines:
        engine = factory()
        
        start = time.time()
        move = engine.get_best_move(state)
        elapsed = time.time() - start
        
        stats = engine.get_stats()
        iterations = stats.get('iterations', stats.get('nodes_searched', 'N/A'))
        
        print(f"{name:<20}{elapsed:<12.3f}{str(iterations):<15}{str(move):<25}")
    
    print("-" * 70)
    print("\n✓ Benchmark complete")


def main():
    """Main entry point."""
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    if "full" in args:
        full_tournament()
    elif "benchmark" in args:
        benchmark_engines()
    elif "timing" in args:
        from tests.benchmark import PerformanceBenchmark
        bench = PerformanceBenchmark()
        bench.benchmark_move_timing()
    else:
        quick_tournament()


if __name__ == "__main__":
    main()
