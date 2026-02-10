"""
Performance Profiling Tests for Ultimate Tic Tac Toe AI

This module provides detailed performance analysis:
- Algorithm benchmarking
- Iteration rate profiling
- Time complexity analysis
- Win rate statistics
- Head-to-head comparisons

Use this to optimize your AI for competition.
"""

import sys
import os
import time
import random
from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.competition import CompetitionEngine


# ============== BENCHMARK CONFIGURATION ==============

@dataclass
class BenchmarkResult:
    """Result of a benchmark run"""
    algorithm: str
    time_limit: float
    iterations_per_sec: float
    avg_move_time: float
    min_move_time: float
    max_move_time: float
    total_moves: int
    wins_vs_random: int
    games_played: int


# ============== ALGORITHM BENCHMARKING ==============

def benchmark_mcts_iterations():
    """Benchmark MCTS iterations per second at different time limits"""
    print("\n📊 MCTS Iterations Benchmark")
    print("-" * 60)
    
    time_limits = [0.5, 1.0, 2.0]  # Reduced for speed
    results = []
    
    for limit in time_limits:
        engine = MCTSEngine(time_limit=limit)
        state = GameState()
        
        start = time.time()
        move = engine.get_best_move(state)
        elapsed = time.time() - start
        
        iters_per_sec = engine.iterations / elapsed
        
        results.append({
            "time_limit": limit,
            "iterations": engine.iterations,
            "actual_time": elapsed,
            "iters_per_sec": iters_per_sec
        })
        
        print(f"  {limit}s limit: {engine.iterations:,} iterations "
              f"({iters_per_sec:.0f}/sec), Move: {move}")
    
    # Calculate scaling efficiency
    base_rate = results[0]["iters_per_sec"]
    print(f"\n  Base rate (0.5s): {base_rate:.0f} iter/sec")
    
    for r in results[1:]:
        efficiency = r["iters_per_sec"] / base_rate * 100
        print(f"  {r['time_limit']}s efficiency: {efficiency:.1f}%")
    
    print("  ✓ MCTS iterations benchmark complete")
    return results


def benchmark_minimax_depth():
    """Benchmark Minimax at different depths"""
    print("\n📊 Minimax Depth Benchmark")
    print("-" * 60)
    
    depths = [2, 3, 4, 5, 6]
    results = []
    
    for depth in depths:
        engine = MinimaxEngine(max_depth=depth, time_limit=5.0)
        state = GameState()
        
        # Make a few moves to create mid-game position
        for _ in range(5):
            moves = state.get_legal_moves()
            if moves:
                state.make_move(random.choice(moves))
        
        if state.is_terminal():
            state = GameState()
        
        start = time.time()
        move = engine.get_best_move(state.copy())
        elapsed = time.time() - start
        
        results.append({
            "depth": depth,
            "nodes": engine.nodes_searched,
            "time": elapsed,
            "nodes_per_sec": engine.nodes_searched / elapsed if elapsed > 0 else 0
        })
        
        print(f"  Depth {depth}: {engine.nodes_searched:,} nodes in {elapsed:.2f}s "
              f"({engine.nodes_searched / elapsed:.0f}/sec)")
    
    print("  ✓ Minimax depth benchmark complete")
    return results


def benchmark_algorithm_comparison():
    """Compare all algorithms head-to-head"""
    print("\n📊 Algorithm Comparison Benchmark")
    print("-" * 60)
    
    time_limit = 1.0
    engines = {
        "MCTS": MCTSEngine(time_limit=time_limit),
        "Minimax": MinimaxEngine(max_depth=6, time_limit=time_limit),
        "Hybrid": HybridEngine(time_limit=time_limit),
    }
    
    results = {}
    
    for name, engine in engines.items():
        state = GameState()
        times = []
        
        # Test on fresh board
        start = time.time()
        move1 = engine.get_best_move(state.copy())
        times.append(time.time() - start)
        
        # Test on mid-game position
        mid_state = state.copy()
        for _ in range(10):
            moves = mid_state.get_legal_moves()
            if moves:
                mid_state.make_move(random.choice(moves))
        
        if not mid_state.is_terminal():
            start = time.time()
            move2 = engine.get_best_move(mid_state.copy())
            times.append(time.time() - start)
        
        stats = engine.get_stats()
        results[name] = {
            "avg_time": sum(times) / len(times),
            "stats": stats
        }
        
        print(f"  {name}:")
        print(f"    Avg time: {results[name]['avg_time']:.3f}s")
        print(f"    Stats: {stats}")
    
    print("  ✓ Algorithm comparison complete")
    return results


# ============== WIN RATE ANALYSIS ==============

class RandomPlayer:
    """Random player for benchmarking"""
    def get_best_move(self, state):
        moves = state.get_legal_moves()
        return random.choice(moves) if moves else None


class GreedyPlayer:
    """Greedy player that seeks small board wins"""
    def get_best_move(self, state):
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        player = state.current_player
        
        # Look for winning moves
        for move in moves:
            test = state.copy()
            test.make_move(move)
            if test.get_small_board_winner(move.big_row, move.big_col) == player:
                return move
        
        # Prefer center
        center_moves = [m for m in moves if m.local_row == 1 and m.local_col == 1]
        if center_moves:
            return center_moves[0]
        
        return random.choice(moves)


def test_win_rate_vs_random(games: int = 5):
    """Test win rate against random player (quick version)"""
    print(f"\n🏆 Win Rate vs Random ({games} games)")
    print("-" * 60)
    
    # Just test MCTS for speed
    engine = MCTSEngine(time_limit=0.1)
    random_player = RandomPlayer()
    
    wins = 0
    losses = 0
    draws = 0
    
    for game in range(games):
        state = GameState()
        ai_symbol = "X" if game % 2 == 0 else "O"
        
        while not state.is_terminal():
            if state.current_player == ai_symbol:
                move = engine.get_best_move(state.copy())
            else:
                move = random_player.get_best_move(state)
            
            if move is None:
                break
            state.make_move(move)
        
        if state.winner == ai_symbol:
            wins += 1
        elif state.winner is not None:
            losses += 1
        else:
            draws += 1
    
    win_rate = wins / games * 100
    print(f"  MCTS: {wins}W / {losses}L / {draws}D ({win_rate:.1f}% win rate)")
    
    print("  ✓ Win rate analysis complete")


def test_win_rate_vs_greedy(games: int = 3):
    """Test win rate against greedy player (quick version)"""
    print(f"\n🏆 Win Rate vs Greedy ({games} games)")
    print("-" * 60)
    
    ai = MCTSEngine(time_limit=0.1)
    greedy = GreedyPlayer()
    
    wins = 0
    losses = 0
    draws = 0
    
    for game in range(games):
        state = GameState()
        ai_symbol = "X" if game % 2 == 0 else "O"
        
        while not state.is_terminal():
            if state.current_player == ai_symbol:
                move = ai.get_best_move(state.copy())
            else:
                move = greedy.get_best_move(state)
            
            if move is None:
                break
            state.make_move(move)
        
        if state.winner == ai_symbol:
            wins += 1
        elif state.winner is not None:
            losses += 1
        else:
            draws += 1
    
    win_rate = wins / games * 100
    print(f"  MCTS vs Greedy: {wins}W / {losses}L / {draws}D ({win_rate:.1f}% win rate)")
    print("  ✓ Greedy comparison complete")


def test_ai_vs_ai(games: int = 2):
    """Test different AI configurations against each other (quick version)"""
    print(f"\n🤖 AI vs AI Comparison ({games} games)")
    print("-" * 60)
    
    # Just one matchup for speed
    engine1 = MCTSEngine(time_limit=0.1)
    engine2 = MCTSEngine(time_limit=0.05)
    
    wins1, wins2, draws = 0, 0, 0
    
    for game in range(games):
        state = GameState()
        e1_symbol = "X" if game % 2 == 0 else "O"
        
        while not state.is_terminal():
            if state.current_player == e1_symbol:
                move = engine1.get_best_move(state.copy())
            else:
                move = engine2.get_best_move(state.copy())
            
            if move is None:
                break
            state.make_move(move)
        
        if state.winner == e1_symbol:
            wins1 += 1
        elif state.winner is not None:
            wins2 += 1
        else:
            draws += 1
    
    print(f"  MCTS(0.1s) vs MCTS(0.05s): {wins1} - {wins2} - {draws} (W-L-D)")
    print("  ✓ AI vs AI comparison complete")


# ============== TIME PROFILING ==============

def profile_game_phases():
    """Profile AI performance across game phases"""
    print("\n⏱ Game Phase Profiling")
    print("-" * 60)
    
    engine = MCTSEngine(time_limit=0.5)
    
    phases = {
        "Opening (0-10 moves)": [],
        "Mid-game (11-30 moves)": [],
        "Late-game (31+ moves)": []
    }
    
    for trial in range(10):
        state = GameState()
        move_count = 0
        
        while not state.is_terminal() and move_count < 60:
            start = time.time()
            move = engine.get_best_move(state.copy())
            elapsed = time.time() - start
            
            if move_count <= 10:
                phases["Opening (0-10 moves)"].append(elapsed)
            elif move_count <= 30:
                phases["Mid-game (11-30 moves)"].append(elapsed)
            else:
                phases["Late-game (31+ moves)"].append(elapsed)
            
            if move is None:
                break
            state.make_move(move)
            move_count += 1
    
    for phase, times in phases.items():
        if times:
            avg = sum(times) / len(times)
            max_t = max(times)
            print(f"  {phase}:")
            print(f"    Avg: {avg:.3f}s, Max: {max_t:.3f}s, Samples: {len(times)}")
    
    print("  ✓ Game phase profiling complete")


def profile_board_complexity():
    """Profile AI performance based on board complexity"""
    print("\n⏱ Board Complexity Profiling")
    print("-" * 60)
    
    engine = MCTSEngine(time_limit=0.3)
    
    complexity_levels = {
        "Empty board": GameState(),
        "Few moves": None,
        "Many options": None,
        "Constrained": None,
    }
    
    # Few moves (mid-game with constraint)
    state = GameState()
    for _ in range(15):
        moves = state.get_legal_moves()
        if moves:
            state.make_move(random.choice(moves))
    complexity_levels["Few moves"] = state.copy() if not state.is_terminal() else GameState()
    
    # Many options (free choice)
    state = GameState()
    state.active_board = (-1, -1)
    complexity_levels["Many options"] = state
    
    # Constrained (single board)
    state = GameState()
    state.active_board = (1, 1)
    complexity_levels["Constrained"] = state
    
    for name, state in complexity_levels.items():
        if state is None or state.is_terminal():
            continue
        
        legal_moves = len(state.get_legal_moves())
        
        times = []
        for _ in range(5):
            start = time.time()
            move = engine.get_best_move(state.copy())
            times.append(time.time() - start)
        
        avg = sum(times) / len(times)
        print(f"  {name} ({legal_moves} legal moves):")
        print(f"    Avg time: {avg:.3f}s, Iterations: {engine.iterations}")
    
    print("  ✓ Board complexity profiling complete")


# ============== DETAILED STATISTICS ==============

def generate_detailed_stats(games: int = 30):
    """Generate comprehensive statistics for the AI"""
    print(f"\n📈 Detailed Statistics ({games} games)")
    print("-" * 60)
    
    engine = MCTSEngine(time_limit=0.3)
    opponent = RandomPlayer()
    
    stats = {
        "games_won": 0,
        "games_lost": 0,
        "games_drawn": 0,
        "total_moves": 0,
        "total_time": 0.0,
        "move_times": [],
        "game_lengths": [],
        "boards_won_per_game": [],
        "winning_margin": [],
    }
    
    for game in range(games):
        state = GameState()
        ai_symbol = "X" if game % 2 == 0 else "O"
        opponent_symbol = "O" if ai_symbol == "X" else "X"
        game_moves = 0
        game_time = 0.0
        
        while not state.is_terminal():
            if state.current_player == ai_symbol:
                start = time.time()
                move = engine.get_best_move(state.copy())
                elapsed = time.time() - start
                stats["move_times"].append(elapsed)
                game_time += elapsed
            else:
                move = opponent.get_best_move(state)
            
            if move is None:
                break
            state.make_move(move)
            game_moves += 1
        
        stats["game_lengths"].append(game_moves)
        stats["total_moves"] += game_moves
        stats["total_time"] += game_time
        
        # Count boards won
        ai_boards = 0
        opp_boards = 0
        for br in range(3):
            for bc in range(3):
                winner = state.get_small_board_winner(br, bc)
                if winner == ai_symbol:
                    ai_boards += 1
                elif winner == opponent_symbol:
                    opp_boards += 1
        
        stats["boards_won_per_game"].append(ai_boards)
        stats["winning_margin"].append(ai_boards - opp_boards)
        
        if state.winner == ai_symbol:
            stats["games_won"] += 1
        elif state.winner is not None:
            stats["games_lost"] += 1
        else:
            stats["games_drawn"] += 1
    
    # Calculate aggregates
    win_rate = stats["games_won"] / games * 100
    avg_move_time = sum(stats["move_times"]) / len(stats["move_times"])
    avg_game_length = sum(stats["game_lengths"]) / len(stats["game_lengths"])
    avg_boards_won = sum(stats["boards_won_per_game"]) / len(stats["boards_won_per_game"])
    avg_margin = sum(stats["winning_margin"]) / len(stats["winning_margin"])
    
    print(f"  Win Rate: {win_rate:.1f}% ({stats['games_won']}W/{stats['games_lost']}L/{stats['games_drawn']}D)")
    print(f"  Avg Move Time: {avg_move_time:.4f}s")
    print(f"  Avg Game Length: {avg_game_length:.1f} moves")
    print(f"  Avg Boards Won: {avg_boards_won:.1f}")
    print(f"  Avg Margin: {avg_margin:+.1f} boards")
    print(f"  Max Move Time: {max(stats['move_times']):.4f}s")
    print(f"  Min Move Time: {min(stats['move_times']):.4f}s")
    
    print("  ✓ Detailed statistics complete")
    return stats


# ============== COMPETITION READINESS CHECK ==============

def competition_readiness_check():
    """Comprehensive check for competition readiness using CompetitionEngine"""
    print("\n" + "=" * 60)
    print("  🏁 COMPETITION READINESS CHECK")
    print("=" * 60)
    print("  Using CompetitionEngine (optimized for tournaments)")
    
    checks = []
    
    # Check 1: Time limit compliance
    print("\n1. Time Limit Compliance (5s limit)")
    engine = CompetitionEngine(time_limit=5.0, aggression=1.2)
    state = GameState()
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    time_ok = elapsed < 5.5
    checks.append(("Time limit", time_ok, f"{elapsed:.2f}s"))
    print(f"   {'✓' if time_ok else '✗'} Move completed in {elapsed:.2f}s")
    
    # Check 2: Move validity
    print("\n2. Move Validity")
    valid = state.is_valid_move(move)
    checks.append(("Move validity", valid, str(move)))
    print(f"   {'✓' if valid else '✗'} Move is valid: {move}")
    
    # Check 3: Win rate vs random
    print("\n3. Win Rate vs Random (minimum 80%)")
    random_player = RandomPlayer()
    wins = 0
    games = 20
    
    for g in range(games):
        state = GameState()
        ai_symbol = "X" if g % 2 == 0 else "O"
        
        while not state.is_terminal():
            if state.current_player == ai_symbol:
                move = CompetitionEngine(time_limit=0.2, aggression=1.2).get_best_move(state.copy())
            else:
                move = random_player.get_best_move(state)
            if move is None:
                break
            state.make_move(move)
        
        if state.winner == ai_symbol:
            wins += 1
    
    win_rate = wins / games * 100
    win_ok = win_rate >= 80
    checks.append(("Win rate", win_ok, f"{win_rate:.0f}%"))
    print(f"   {'✓' if win_ok else '✗'} Win rate: {win_rate:.0f}%")
    
    # Check 4: Consistency
    print("\n4. Consistency (no crashes in 30 games)")
    crashes = 0
    for _ in range(30):
        try:
            state = GameState()
            for _ in range(random.randint(0, 20)):
                moves = state.get_legal_moves()
                if moves:
                    state.make_move(random.choice(moves))
            
            if not state.is_terminal():
                move = CompetitionEngine(time_limit=0.1).get_best_move(state.copy())
        except:
            crashes += 1
    
    stable = crashes == 0
    checks.append(("Stability", stable, f"{crashes} crashes"))
    print(f"   {'✓' if stable else '✗'} Stability: {crashes} crashes")
    
    # Check 5: Edge cases
    print("\n5. Edge Case Handling")
    edge_cases_ok = True
    
    # Single move available
    state = GameState()
    for br in range(3):
        for bc in range(3):
            state.board[br][bc] = ["X", "O", "X", "O", "X", "O", "O", "X", "O"]
            state._small_board_cache[br][bc] = NOT_COMPUTED
    state.board[1][1][4] = ""
    state._small_board_cache[1][1] = NOT_COMPUTED
    
    move = MCTSEngine(time_limit=0.1).get_best_move(state.copy())
    if move is None or not state.is_valid_move(move):
        edge_cases_ok = False
    
    checks.append(("Edge cases", edge_cases_ok, "Handled"))
    print(f"   {'✓' if edge_cases_ok else '✗'} Edge cases handled")
    
    # Summary
    print("\n" + "-" * 60)
    all_passed = all(check[1] for check in checks)
    
    print("  SUMMARY:")
    for name, passed, detail in checks:
        print(f"    {'✓' if passed else '✗'} {name}: {detail}")
    
    print("\n" + "=" * 60)
    if all_passed:
        print("  ✅ ALL CHECKS PASSED - READY FOR COMPETITION!")
    else:
        print("  ⚠️ SOME CHECKS FAILED - REVIEW BEFORE COMPETITION")
    print("=" * 60 + "\n")
    
    return all_passed


# ============== RUN ALL TESTS ==============

def run_all_tests():
    """Run all performance tests (optimized for speed)"""
    print("\n" + "=" * 60)
    print("  PERFORMANCE PROFILING TESTS")
    print("=" * 60)
    
    print("\n" + "=" * 40)
    print("  ALGORITHM BENCHMARKS")
    print("=" * 40)
    benchmark_mcts_iterations()
    benchmark_algorithm_comparison()
    
    print("\n" + "=" * 40)
    print("  WIN RATE ANALYSIS")
    print("=" * 40)
    test_win_rate_vs_random(games=3)  # Reduced
    test_win_rate_vs_greedy(games=2)  # Reduced
    test_ai_vs_ai(games=1)  # Reduced
    
    print("\n" + "=" * 40)
    print("  COMPETITION READINESS")
    print("=" * 40)
    competition_readiness_check()
    
    print("\n" + "=" * 40)
    print("  PER-MOVE TIMING")
    print("=" * 40)
    from tests.benchmark import PerformanceBenchmark
    timing_bench = PerformanceBenchmark()
    timing_bench.benchmark_move_timing(time_limit=0.5, num_games=1)
    
    print("\n" + "=" * 60)
    print("  ALL PERFORMANCE TESTS COMPLETE! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
