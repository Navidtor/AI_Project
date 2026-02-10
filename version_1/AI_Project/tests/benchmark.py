#!/usr/bin/env python3
"""
Performance Benchmark Suite

Comprehensive benchmarking of AI engine performance including:
- Iteration throughput
- Time management accuracy
- Memory efficiency
- Decision quality metrics
- Per-move timing (total, average, std dev per algorithm)
"""

import sys
import os
import time
import random
import gc
from typing import List, Dict, Tuple
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.competition import CompetitionEngine


@dataclass
class BenchmarkResult:
    """Stores benchmark results for an engine."""
    engine_name: str
    time_limit: float
    actual_time: float
    iterations: int
    iterations_per_second: float
    move_quality_score: float = 0.0


class PerformanceBenchmark:
    """Comprehensive performance benchmarking."""
    
    def __init__(self):
        self.results: List[BenchmarkResult] = []
    
    def benchmark_mcts_throughput(self, time_limits: List[float] = [0.5, 1.0, 2.0, 5.0]):
        """
        Benchmark MCTS iteration throughput at different time limits.
        """
        print("\n" + "=" * 60)
        print("  MCTS THROUGHPUT BENCHMARK")
        print("=" * 60)
        
        state = GameState()
        
        print(f"\n{'Time Limit':<15}{'Iterations':<15}{'Iter/Sec':<15}{'Move':<20}")
        print("-" * 60)
        
        for time_limit in time_limits:
            engine = MCTSEngine(time_limit=time_limit)
            
            start = time.time()
            move = engine.get_best_move(state)
            elapsed = time.time() - start
            
            iters = engine.iterations
            ips = iters / elapsed if elapsed > 0 else 0
            
            result = BenchmarkResult(
                engine_name="MCTS",
                time_limit=time_limit,
                actual_time=elapsed,
                iterations=iters,
                iterations_per_second=ips
            )
            self.results.append(result)
            
            print(f"{time_limit:<15.1f}{iters:<15}{ips:<15.0f}{str(move):<20}")
        
        print("-" * 60)
    
    def benchmark_minimax_depth(self, depths: List[int] = [2, 3, 4, 5, 6]):
        """
        Benchmark Minimax at different search depths.
        """
        print("\n" + "=" * 60)
        print("  MINIMAX DEPTH BENCHMARK")
        print("=" * 60)
        
        state = GameState()
        
        print(f"\n{'Depth':<10}{'Nodes':<15}{'Time':<12}{'Nodes/Sec':<15}{'Move':<20}")
        print("-" * 60)
        
        for depth in depths:
            engine = MinimaxEngine(max_depth=depth, time_limit=30.0)  # High limit
            
            start = time.time()
            move = engine.get_best_move(state)
            elapsed = time.time() - start
            
            nodes = engine.nodes_searched
            nps = nodes / elapsed if elapsed > 0 else 0
            
            print(f"{depth:<10}{nodes:<15}{elapsed:<12.3f}{nps:<15.0f}{str(move):<20}")
            
            # Don't go too deep if it's taking too long
            if elapsed > 5:
                print("  (stopping - too slow)")
                break
        
        print("-" * 60)
    
    def benchmark_time_accuracy(self, samples: int = 10):
        """
        Test how accurately engines respect time limits.
        """
        print("\n" + "=" * 60)
        print("  TIME ACCURACY BENCHMARK")
        print("=" * 60)
        
        time_limit = 1.0
        
        engines = [
            ("MCTS", lambda: MCTSEngine(time_limit=time_limit)),
            ("Minimax", lambda: MinimaxEngine(max_depth=10, time_limit=time_limit)),
            ("Hybrid", lambda: HybridEngine(time_limit=time_limit)),
        ]
        
        print(f"\nTarget time: {time_limit}s")
        print(f"Samples: {samples}")
        print(f"\n{'Engine':<15}{'Min':<10}{'Max':<10}{'Avg':<10}{'StdDev':<10}{'Accuracy':<10}")
        print("-" * 60)
        
        for name, factory in engines:
            times = []
            
            for _ in range(samples):
                state = GameState()
                # Randomize position slightly
                for _ in range(random.randint(0, 5)):
                    moves = state.get_legal_moves()
                    if moves:
                        state.make_move(random.choice(moves))
                
                if state.is_terminal():
                    continue
                
                engine = factory()
                start = time.time()
                engine.get_best_move(state)
                elapsed = time.time() - start
                times.append(elapsed)
            
            if times:
                min_t = min(times)
                max_t = max(times)
                avg_t = sum(times) / len(times)
                variance = sum((t - avg_t) ** 2 for t in times) / len(times)
                std_dev = variance ** 0.5
                accuracy = 100 * (1 - abs(avg_t - time_limit) / time_limit)
                
                print(f"{name:<15}{min_t:<10.3f}{max_t:<10.3f}{avg_t:<10.3f}"
                      f"{std_dev:<10.3f}{accuracy:<10.1f}%")
        
        print("-" * 60)
    
    def benchmark_position_variety(self):
        """
        Benchmark performance across different game positions.
        """
        print("\n" + "=" * 60)
        print("  POSITION VARIETY BENCHMARK")
        print("=" * 60)
        
        positions = [
            ("Opening", 0),
            ("Early-Mid", 10),
            ("Mid-Game", 25),
            ("Late-Mid", 40),
            ("End-Game", 55),
        ]
        
        print(f"\n{'Position':<15}{'MCTS Iter':<15}{'MCTS Time':<12}{'MM Nodes':<15}{'MM Time':<12}")
        print("-" * 70)
        
        for name, moves in positions:
            state = GameState()
            
            # Make random moves to reach position
            for _ in range(moves):
                legal = state.get_legal_moves()
                if not legal or state.is_terminal():
                    break
                state.make_move(random.choice(legal))
            
            if state.is_terminal():
                print(f"{name:<15}{'(game ended)':^50}")
                continue
            
            # Test MCTS
            mcts = MCTSEngine(time_limit=0.5)
            mcts_start = time.time()
            mcts.get_best_move(state.copy())
            mcts_time = time.time() - mcts_start
            
            # Test Minimax
            mm = MinimaxEngine(max_depth=5, time_limit=0.5)
            mm_start = time.time()
            mm.get_best_move(state.copy())
            mm_time = time.time() - mm_start
            
            print(f"{name:<15}{mcts.iterations:<15}{mcts_time:<12.3f}"
                  f"{mm.nodes_searched:<15}{mm_time:<12.3f}")
        
        print("-" * 70)
    
    def benchmark_memory(self):
        """
        Basic memory usage test.
        """
        print("\n" + "=" * 60)
        print("  MEMORY BENCHMARK")
        print("=" * 60)
        
        # Force garbage collection
        gc.collect()
        
        # Create many states
        print("\nCreating 1000 game states...")
        states = []
        for i in range(1000):
            state = GameState()
            for _ in range(i % 30):
                moves = state.get_legal_moves()
                if moves:
                    state.make_move(random.choice(moves))
            states.append(state)
        
        print("✓ Created 1000 states")
        
        # Clear
        states.clear()
        gc.collect()
        
        # Run engines
        print("\nRunning 50 MCTS searches...")
        for _ in range(50):
            state = GameState()
            engine = MCTSEngine(time_limit=0.1)
            engine.get_best_move(state)
        
        gc.collect()
        print("✓ Completed 50 searches")
        
        print("\n✓ Memory benchmark passed (no crashes)")
    
    def benchmark_move_timing(self, time_limit: float = 1.0, num_games: int = 1):
        """
        Play full games for each algorithm and measure per-move thinking time.
        Prints total, average, min, max, and standard deviation per algorithm.
        """
        print("\n" + "=" * 70)
        print("  PER-MOVE TIMING BENCHMARK")
        print("=" * 70)
        print(f"\n  Time limit per move: {time_limit}s")
        print(f"  Games per algorithm: {num_games}")
        
        algorithms = {
            'Competition': lambda: CompetitionEngine(time_limit=time_limit),
            'MCTS':        lambda: MCTSEngine(time_limit=time_limit),
            'Minimax':     lambda: MinimaxEngine(max_depth=6, time_limit=time_limit),
            'Hybrid':      lambda: HybridEngine(time_limit=time_limit),
        }
        
        all_timing = {}  # algo_name -> list of move times
        
        for algo_name, factory in algorithms.items():
            print(f"\n  ── {algo_name} ──")
            move_times: List[float] = []
            
            for g in range(num_games):
                state = GameState()
                move_num = 0
                
                while not state.is_terminal():
                    engine = factory()
                    
                    start = time.time()
                    move = engine.get_best_move(state)
                    elapsed = time.time() - start
                    
                    if move is None:
                        break
                    
                    move_num += 1
                    move_times.append(elapsed)
                    state.make_move(move)
                
                winner = state.winner if state.winner else 'Draw'
                print(f"    Game {g+1}: {move_num} moves, winner={winner}")
            
            all_timing[algo_name] = move_times
            
            # Print detailed per-move list
            if move_times:
                print(f"\n    Move times ({len(move_times)} moves):")
                for i, t in enumerate(move_times, 1):
                    print(f"      Move {i:3d}: {t:.4f}s")
        
        # ── Summary table ──
        print("\n" + "=" * 70)
        print("  TIMING SUMMARY")
        print("=" * 70)
        print(f"\n  {'Algorithm':<14} {'Moves':>6} {'Total(s)':>10} {'Avg(s)':>10} "
              f"{'StdDev(s)':>10} {'Min(s)':>9} {'Max(s)':>9}")
        print("  " + "-" * 68)
        
        for algo_name, times in all_timing.items():
            if not times:
                print(f"  {algo_name:<14}  (no data)")
                continue
            
            n = len(times)
            total = sum(times)
            avg = total / n
            variance = sum((t - avg) ** 2 for t in times) / n
            std_dev = variance ** 0.5
            mn = min(times)
            mx = max(times)
            
            print(f"  {algo_name:<14} {n:>6} {total:>10.3f} {avg:>10.4f} "
                  f"{std_dev:>10.4f} {mn:>9.4f} {mx:>9.4f}")
        
        print("  " + "-" * 68)
        print()
    
    def run_all(self):
        """Run all benchmarks."""
        self.benchmark_mcts_throughput()
        self.benchmark_minimax_depth()
        self.benchmark_time_accuracy(samples=5)
        self.benchmark_position_variety()
        self.benchmark_memory()
        self.benchmark_move_timing()
        
        print("\n" + "=" * 60)
        print("  ALL BENCHMARKS COMPLETE! ✓")
        print("=" * 60 + "\n")


def run_quick_benchmark():
    """Quick benchmark for rapid testing."""
    print("\n⚡ QUICK BENCHMARK")
    
    benchmark = PerformanceBenchmark()
    benchmark.benchmark_mcts_throughput([0.5, 1.0])
    benchmark.benchmark_time_accuracy(samples=3)


def main():
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    benchmark = PerformanceBenchmark()
    
    if "quick" in args:
        run_quick_benchmark()
    elif "throughput" in args:
        benchmark.benchmark_mcts_throughput()
    elif "depth" in args:
        benchmark.benchmark_minimax_depth()
    elif "time" in args:
        benchmark.benchmark_time_accuracy()
    elif "variety" in args:
        benchmark.benchmark_position_variety()
    elif "memory" in args:
        benchmark.benchmark_memory()
    elif "timing" in args:
        benchmark.benchmark_move_timing()
    else:
        benchmark.run_all()


if __name__ == "__main__":
    main()
