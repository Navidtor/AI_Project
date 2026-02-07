"""
Tests for Enhanced AI Features

Tests the new modules from PRs #7, #8, #9:
- Enhanced MCTS with RAVE
- Opening Book
- Win Probability Estimation
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.mcts_enhanced import EnhancedMCTSEngine
from ai_engine.opening_book import OpeningBookEngine, get_opening_move
from ai_engine.win_probability import (
    estimate_win_probability_heuristic,
    get_position_analysis,
    compare_moves
)


# ============== OPENING BOOK TESTS ==============

def test_opening_book_first_move():
    """Test that opening book returns optimal first move"""
    state = GameState()
    move = get_opening_move(state)
    
    assert move is not None
    # First move should be center of center board
    assert (move.big_row, move.big_col) == (1, 1)
    assert (move.local_row, move.local_col) == (1, 1)
    
    print(f"✓ Opening book first move: {move}")


def test_opening_book_second_move():
    """Test opening book response to opponent's first move"""
    state = GameState()
    # X plays center of center board
    state.make_move(Move(1, 1, 1, 1))
    
    # O should respond with a corner
    move = get_opening_move(state)
    assert move is not None
    assert (move.big_row, move.big_col) == (1, 1)
    assert (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]
    
    print(f"✓ Opening book second move: {move}")


def test_opening_book_engine_wrapper():
    """Test OpeningBookEngine wrapper"""
    mcts = MCTSEngine(time_limit=0.2)
    engine = OpeningBookEngine(mcts)
    
    state = GameState()
    move = engine.get_best_move(state)
    
    assert move is not None
    assert engine.used_book == True
    
    print(f"✓ OpeningBookEngine wrapper: {move}, used_book={engine.used_book}")


def test_opening_book_fallback():
    """Test that engine falls back to MCTS after opening"""
    mcts = MCTSEngine(time_limit=0.1)
    engine = OpeningBookEngine(mcts, max_book_moves=2)
    
    state = GameState()
    
    # Make 5 moves to exit opening book
    for _ in range(5):
        moves = state.get_legal_moves()
        if moves:
            state.make_move(moves[0])
    
    if not state.is_terminal():
        move = engine.get_best_move(state)
        assert move is not None
        assert engine.used_book == False  # Should use MCTS, not book
    
    print("✓ Opening book fallback to MCTS works")


# ============== ENHANCED MCTS TESTS ==============

def test_enhanced_mcts_returns_valid_move():
    """Test that Enhanced MCTS returns valid moves"""
    state = GameState()
    engine = EnhancedMCTSEngine(time_limit=0.3)
    
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ Enhanced MCTS returned valid move: {move}")


def test_enhanced_mcts_respects_time_limit():
    """Test that Enhanced MCTS respects time limit"""
    state = GameState()
    time_limit = 1.0
    engine = EnhancedMCTSEngine(time_limit=time_limit)
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    assert elapsed < time_limit + 0.3, f"Time exceeded: {elapsed:.2f}s"
    
    print(f"✓ Enhanced MCTS completed in {elapsed:.2f}s (limit: {time_limit}s)")


def test_enhanced_mcts_vs_standard():
    """Compare Enhanced MCTS vs Standard MCTS"""
    state = GameState()
    
    # Standard MCTS
    standard = MCTSEngine(time_limit=0.5)
    start = time.time()
    std_move = standard.get_best_move(state.copy())
    std_time = time.time() - start
    std_iters = standard.iterations
    
    # Enhanced MCTS
    enhanced = EnhancedMCTSEngine(time_limit=0.5)
    start = time.time()
    enh_move = enhanced.get_best_move(state.copy())
    enh_time = time.time() - start
    enh_iters = enhanced.iterations
    
    print(f"  Standard MCTS: {std_iters} iterations, {std_time:.3f}s")
    print(f"  Enhanced MCTS: {enh_iters} iterations, {enh_time:.3f}s")
    
    print("✓ Enhanced MCTS comparison complete")


# ============== WIN PROBABILITY TESTS ==============

def test_win_probability_empty_board():
    """Test win probability on empty board"""
    state = GameState()
    
    x_prob = estimate_win_probability_heuristic(state, 'X')
    o_prob = estimate_win_probability_heuristic(state, 'O')
    
    # On empty board, should be close to 50%
    assert 0.4 < x_prob < 0.6, f"X prob should be ~50%, got {x_prob:.2%}"
    assert 0.4 < o_prob < 0.6, f"O prob should be ~50%, got {o_prob:.2%}"
    
    print(f"✓ Win probability (empty): X={x_prob:.2%}, O={o_prob:.2%}")


def test_win_probability_winning_position():
    """Test win probability in winning position"""
    state = GameState()
    
    # X has won two boards and is about to win
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]
    state.board[0][1] = ["X", "X", "X", "", "", "", "", "", ""]
    state._small_board_cache[0][0] = state._check_small_win(0, 0)
    state._small_board_cache[0][1] = state._check_small_win(0, 1)
    
    x_prob = estimate_win_probability_heuristic(state, 'X')
    o_prob = estimate_win_probability_heuristic(state, 'O')
    
    # X should have higher probability than O (with 2 boards won)
    assert x_prob > o_prob, f"X should have higher prob, got X={x_prob:.2%}, O={o_prob:.2%}"
    
    print(f"✓ Win probability (advantage): X={x_prob:.2%}, O={o_prob:.2%}")


def test_position_analysis():
    """Test position analysis function"""
    state = GameState()
    
    analysis = get_position_analysis(state)
    
    assert 'phase' in analysis
    assert analysis['phase'] == 'opening'
    assert analysis['moves_played'] == 0
    assert analysis['legal_moves'] == 81
    
    print(f"✓ Position analysis: phase={analysis['phase']}, moves={analysis['legal_moves']}")


def test_compare_moves():
    """Test move comparison function"""
    state = GameState()
    
    moves = state.get_legal_moves()[:3]
    comparison = compare_moves(state, moves)
    
    assert len(comparison) == 3
    for move, data in comparison.items():
        assert 'win_probability' in data
        assert 0 <= data['win_probability'] <= 1
    
    print("✓ Move comparison works")


# ============== INTEGRATION TESTS ==============

def test_opening_book_with_enhanced_mcts():
    """Test opening book wrapped around enhanced MCTS"""
    enhanced = EnhancedMCTSEngine(time_limit=0.2)
    engine = OpeningBookEngine(enhanced)
    
    state = GameState()
    
    # First move should use book
    move1 = engine.get_best_move(state.copy())
    assert engine.used_book == True
    
    # After several moves, should use enhanced MCTS
    for _ in range(5):
        moves = state.get_legal_moves()
        if moves:
            state.make_move(moves[0])
    
    if not state.is_terminal():
        move2 = engine.get_best_move(state.copy())
        assert engine.used_book == False
    
    print("✓ Opening book + Enhanced MCTS integration works")


def test_full_game_with_enhancements():
    """Test a full game using enhanced features"""
    enhanced = EnhancedMCTSEngine(time_limit=0.1)
    engine = OpeningBookEngine(enhanced)
    
    state = GameState()
    move_count = 0
    
    while not state.is_terminal() and move_count < 60:
        move = engine.get_best_move(state.copy())
        if move is None:
            break
        
        assert state.is_valid_move(move)
        state.make_move(move)
        move_count += 1
    
    print(f"✓ Full game completed: {move_count} moves, winner={state.winner or 'Draw'}")


# ============== RUN ALL TESTS ==============

def run_all_tests():
    """Run all enhancement tests"""
    print("\n" + "=" * 60)
    print("  ENHANCED FEATURES TESTS (from PRs #7, #8, #9)")
    print("=" * 60)
    
    print("\n--- Opening Book Tests ---")
    test_opening_book_first_move()
    test_opening_book_second_move()
    test_opening_book_engine_wrapper()
    test_opening_book_fallback()
    
    print("\n--- Enhanced MCTS Tests ---")
    test_enhanced_mcts_returns_valid_move()
    test_enhanced_mcts_respects_time_limit()
    test_enhanced_mcts_vs_standard()
    
    print("\n--- Win Probability Tests ---")
    test_win_probability_empty_board()
    test_win_probability_winning_position()
    test_position_analysis()
    test_compare_moves()
    
    print("\n--- Integration Tests ---")
    test_opening_book_with_enhanced_mcts()
    test_full_game_with_enhancements()
    
    print("\n" + "=" * 60)
    print("  ALL ENHANCEMENT TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
