#!/usr/bin/env python3
"""
Test Runner for Ultimate Tic Tac Toe AI

Usage:
    python run_tests.py              # Run all basic tests
    python run_tests.py quick        # Run quick tests only
    python run_tests.py benchmark    # Run performance benchmarks
    python run_tests.py timing       # Run per-move timing benchmark
    python run_tests.py advanced     # Run advanced AI tests
    python run_tests.py tournament   # Run tournament simulation
    python run_tests.py stress       # Run stress tests
    python run_tests.py performance  # Run performance profiling
    python run_tests.py enhancements # Run enhanced features tests (Opening Book, RAVE MCTS)
    python run_tests.py robustness   # Run robustness and edge case tests
    python run_tests.py server       # Run server compatibility tests
    python run_tests.py defensive    # Run defensive tactics tests
    python run_tests.py competition  # Run full competition readiness check
    python run_tests.py all          # Run ALL tests (takes a while)
"""

import sys
import os
import time

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_game_state_tests():
    """Run game state tests"""
    print("\n" + "=" * 50)
    print("GAME STATE TESTS")
    print("=" * 50)
    
    from tests.test_game_state import run_all_tests
    run_all_tests()


def run_algorithm_tests():
    """Run algorithm tests"""
    print("\n" + "=" * 50)
    print("ALGORITHM TESTS")
    print("=" * 50)
    
    from tests.test_algorithms import run_all_tests
    run_all_tests()


def run_evaluation_tests():
    """Run evaluation tests"""
    print("\n" + "=" * 50)
    print("EVALUATION TESTS")
    print("=" * 50)
    
    from tests.test_evaluation import run_all_tests
    run_all_tests()


def run_integration_tests():
    """Run integration tests"""
    print("\n" + "=" * 50)
    print("INTEGRATION TESTS")
    print("=" * 50)
    
    from tests.test_integration import run_all_tests
    run_all_tests()


def run_benchmark():
    """Run performance benchmark"""
    print("\n" + "=" * 50)
    print("PERFORMANCE BENCHMARK")
    print("=" * 50)
    
    from ai_engine.utils.game_state import GameState
    from ai_engine.algorithms.mcts import MCTSEngine
    
    state = GameState()
    
    time_limits = [1.0, 2.0, 5.0]
    
    for limit in time_limits:
        engine = MCTSEngine(time_limit=limit)
        
        start = time.time()
        move = engine.get_best_move(state)
        elapsed = time.time() - start
        
        print(f"\nTime limit: {limit}s")
        print(f"  Actual time: {elapsed:.2f}s")
        print(f"  Iterations: {engine.iterations}")
        print(f"  Iterations/sec: {engine.iterations / elapsed:.0f}")
        print(f"  Move: {move}")
    
    print("\n✓ Benchmark complete")


def run_timing_benchmark():
    """Run per-move timing benchmark"""
    print("\n" + "=" * 50)
    print("PER-MOVE TIMING BENCHMARK")
    print("=" * 50)
    
    from tests.benchmark import PerformanceBenchmark
    benchmark = PerformanceBenchmark()
    benchmark.benchmark_move_timing()


def run_quick_tests():
    """Run quick sanity tests"""
    print("\n" + "=" * 50)
    print("QUICK SANITY TESTS")
    print("=" * 50)
    
    from ai_engine.utils.game_state import GameState, Move
    from ai_engine.algorithms.mcts import MCTSEngine
    
    # Test 1: Create state
    state = GameState()
    print("✓ GameState created")
    
    # Test 2: Get legal moves
    moves = state.get_legal_moves()
    assert len(moves) == 81
    print(f"✓ Legal moves: {len(moves)}")
    
    # Test 3: Make move
    state.make_move(Move(1, 1, 1, 1))
    assert state.current_player == "O"
    print("✓ Move made successfully")
    
    # Test 4: AI returns move
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    assert move is not None
    print(f"✓ AI returned move: {move}")
    
    print("\n=== Quick Tests Passed! ===")


def run_advanced_tests():
    """Run advanced AI tests"""
    print("\n" + "=" * 50)
    print("ADVANCED AI TESTS")
    print("=" * 50)
    
    from tests.test_advanced_ai import run_all_tests
    run_all_tests()


def run_tournament_tests():
    """Run tournament simulation tests"""
    print("\n" + "=" * 50)
    print("TOURNAMENT SIMULATION TESTS")
    print("=" * 50)
    
    from tests.test_tournament import run_all_tests
    run_all_tests()


def run_stress_tests():
    """Run stress tests"""
    print("\n" + "=" * 50)
    print("STRESS TESTS")
    print("=" * 50)
    
    from tests.test_stress import run_all_tests
    run_all_tests()


def run_performance_tests():
    """Run performance profiling tests"""
    print("\n" + "=" * 50)
    print("PERFORMANCE PROFILING TESTS")
    print("=" * 50)
    
    from tests.test_performance import run_all_tests
    run_all_tests()


def run_competition_readiness():
    """Run full competition readiness check"""
    print("\n" + "=" * 50)
    print("COMPETITION READINESS CHECK")
    print("=" * 50)
    
    from tests.test_performance import competition_readiness_check
    return competition_readiness_check()


def run_enhancement_tests():
    """Run tests for enhanced features (Opening Book, Enhanced MCTS, Win Probability)"""
    print("\n" + "=" * 50)
    print("ENHANCED FEATURES TESTS")
    print("=" * 50)
    
    from tests.test_enhancements import run_all_tests
    run_all_tests()


def run_robustness_tests():
    """Run robustness and edge case tests"""
    print("\n" + "=" * 50)
    print("ROBUSTNESS & EDGE CASE TESTS")
    print("=" * 50)
    
    from tests.test_robustness import (
        test_invalid_move_detection,
        test_occupied_cell_rejection,
        test_wrong_board_rejection,
        test_state_consistency_after_many_moves
    )
    from tests.test_edge_cases import (
        test_all_small_boards_drawn,
        test_no_moves_available,
        test_immediate_win_detection
    )
    
    test_invalid_move_detection()
    test_occupied_cell_rejection()
    test_wrong_board_rejection()
    test_state_consistency_after_many_moves()
    test_all_small_boards_drawn()
    test_no_moves_available()
    test_immediate_win_detection()
    
    print("\n✓ All robustness tests passed!")


def run_server_compat_tests():
    """Run server compatibility tests"""
    print("\n" + "=" * 50)
    print("SERVER COMPATIBILITY TESTS")
    print("=" * 50)
    
    from tests.test_server_compat import (
        test_parse_initial_state,
        test_parse_mid_game_state,
        test_parse_won_boards
    )
    
    test_parse_initial_state()
    test_parse_mid_game_state()
    test_parse_won_boards()
    
    print("\n✓ All server compatibility tests passed!")


def run_defensive_tests():
    """Run defensive tactics tests"""
    print("\n" + "=" * 50)
    print("DEFENSIVE TACTICS TESTS")
    print("=" * 50)
    
    from tests.test_defensive_tactics import (
        test_block_single_threat,
        test_block_multiple_threats,
        test_prioritize_global_threat
    )
    
    test_block_single_threat()
    test_block_multiple_threats()
    test_prioritize_global_threat()
    
    print("\n✓ All defensive tactics tests passed!")


def run_full_tournament():
    """Run a full tournament with detailed output"""
    print("\n" + "=" * 50)
    print("FULL TOURNAMENT SIMULATION")
    print("=" * 50)
    
    from tests.test_tournament import Tournament, RandomPlayer, GreedyPlayer, DefensivePlayer
    from ai_engine.algorithms.mcts import MCTSEngine
    from ai_engine.algorithms.minimax import MinimaxEngine
    from ai_engine.algorithms.hybrid import HybridEngine
    
    players = {
        "MCTS (Your AI)": MCTSEngine(time_limit=0.3),
        "Random Bot": RandomPlayer(),
        "Greedy Bot": GreedyPlayer(),
        "Defensive Bot": DefensivePlayer(),
        "Minimax Bot": MinimaxEngine(max_depth=4, time_limit=0.3),
    }
    
    tournament = Tournament(players, games_per_match=4)
    tournament.run_round_robin(verbose=True)
    tournament.print_summary()


def main():
    """Main entry point"""
    print("\n" + "=" * 50)
    print("  ULTIMATE TIC TAC TOE AI - TEST SUITE")
    print("=" * 50)
    
    args = sys.argv[1:] if len(sys.argv) > 1 else []
    
    if "quick" in args:
        run_quick_tests()
    elif "benchmark" in args:
        run_benchmark()
    elif "eval" in args:
        run_evaluation_tests()
    elif "integration" in args:
        run_integration_tests()
    elif "advanced" in args:
        run_advanced_tests()
    elif "tournament" in args:
        run_tournament_tests()
    elif "stress" in args:
        run_stress_tests()
    elif "performance" in args:
        run_performance_tests()
    elif "competition" in args:
        run_competition_readiness()
    elif "enhancements" in args:
        run_enhancement_tests()
    elif "robustness" in args:
        run_robustness_tests()
    elif "server" in args:
        run_server_compat_tests()
    elif "defensive" in args:
        run_defensive_tests()
    elif "timing" in args:
        run_timing_benchmark()
    elif "fulltournament" in args:
        run_full_tournament()
    elif "all" in args:
        # Run ALL tests (comprehensive)
        print("\n🔥 RUNNING ALL TESTS (This will take a while...)\n")
        
        run_game_state_tests()
        run_algorithm_tests()
        run_evaluation_tests()
        run_integration_tests()
        run_advanced_tests()
        run_tournament_tests()
        run_stress_tests()
        run_performance_tests()
        run_enhancement_tests()
        run_robustness_tests()
        run_server_compat_tests()
        run_defensive_tests()
        
        print("\n" + "=" * 60)
        print("  🎉 ALL COMPREHENSIVE TESTS PASSED! ✓")
        print("=" * 60 + "\n")
    else:
        # Run basic tests
        run_game_state_tests()
        run_algorithm_tests()
        run_evaluation_tests()
        run_integration_tests()
        
        print("\n" + "=" * 50)
        print("  ALL BASIC TESTS PASSED! ✓")
        print("=" * 50)
        print("\n  For more tests, try:")
        print("    python run_tests.py advanced      # Advanced AI tests")
        print("    python run_tests.py tournament    # Tournament simulation")
        print("    python run_tests.py stress        # Stress tests")
        print("    python run_tests.py performance   # Performance profiling")
        print("    python run_tests.py enhancements  # Enhanced features (Opening Book, RAVE)")
        print("    python run_tests.py competition   # Competition readiness")
        print("    python run_tests.py timing        # Per-move timing benchmark")
        print("    python run_tests.py all           # Run ALL tests")
        print("")


if __name__ == "__main__":
    main()
