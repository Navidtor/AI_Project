"""
Unit tests for evaluation functions.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.evaluation.heuristics import (
    evaluate_state,
    evaluate_small_board,
    evaluate_global_position,
    quick_evaluate
)


def test_empty_board_evaluation():
    """Test evaluation of empty board"""
    state = GameState()
    
    score_x = evaluate_state(state, "X")
    score_o = evaluate_state(state, "O")
    
    # Empty board should have small scores (relative to winning)
    # X gets mobility bonus since it's X's turn
    assert abs(score_x) < 500, f"Expected small score for X, got {score_x}"
    assert abs(score_o) < 500, f"Expected small score for O, got {score_o}"
    
    print(f"✓ Empty board evaluation passed (X={score_x:.0f}, O={score_o:.0f})")


def test_winning_state_evaluation():
    """Test that winning state has very high score"""
    state = GameState()
    
    # X wins three small boards in a row (top row)
    for bc in range(3):
        # X wins the top row of each board in the top row
        state.board[0][bc][0] = "X"
        state.board[0][bc][1] = "X"
        state.board[0][bc][2] = "X"
        state._small_board_cache[0][bc] = NOT_COMPUTED
    
    state.winner = state.check_global_winner()
    
    score_x = evaluate_state(state, "X")
    score_o = evaluate_state(state, "O")
    
    assert score_x > 50000, f"Winner should have very high score, got {score_x}"
    assert score_o < -50000, f"Loser should have very low score, got {score_o}"
    
    print("✓ Winning state evaluation passed")


def test_small_board_win_value():
    """Test that winning a small board increases score"""
    state = GameState()
    
    # X wins center board
    state.board[1][1][0] = "X"
    state.board[1][1][1] = "X"
    state.board[1][1][2] = "X"
    state._small_board_cache[1][1] = NOT_COMPUTED
    
    score_before = evaluate_state(GameState(), "X")
    score_after = evaluate_state(state, "X")
    
    assert score_after > score_before, "Winning a board should increase score"
    
    print(f"✓ Small board win increases score: {score_before:.0f} -> {score_after:.0f}")


def test_center_control_value():
    """Test that center cells are valued higher"""
    state1 = GameState()
    state2 = GameState()
    
    # State 1: X in center of center board
    state1.board[1][1][4] = "X"  # Center cell
    
    # State 2: X in corner of corner board
    state2.board[0][0][0] = "X"  # Corner cell
    
    score_center = evaluate_state(state1, "X")
    score_corner = evaluate_state(state2, "X")
    
    assert score_center > score_corner, "Center should be valued higher than corner"
    
    print(f"✓ Center control valued higher: center={score_center:.0f}, corner={score_corner:.0f}")


def test_two_in_row_threat():
    """Test that two-in-a-row patterns are detected"""
    state = GameState()
    
    # X has two in a row on the global board (two won small boards)
    state.board[0][0][0] = "X"
    state.board[0][0][1] = "X"
    state.board[0][0][2] = "X"
    state._small_board_cache[0][0] = NOT_COMPUTED
    
    state.board[0][1][0] = "X"
    state.board[0][1][1] = "X"
    state.board[0][1][2] = "X"
    state._small_board_cache[0][1] = NOT_COMPUTED
    
    score_with_threat = evaluate_state(state, "X")
    score_without = evaluate_state(GameState(), "X")
    
    assert score_with_threat > score_without, "Two-in-a-row threat should increase score"
    
    print(f"✓ Two-in-a-row threat detected: {score_without:.0f} -> {score_with_threat:.0f}")


def test_blocking_value():
    """Test that blocking opponent's winning move is valued"""
    state = GameState()
    
    # O has two in a row on global board
    state.board[0][0][0] = "O"
    state.board[0][0][1] = "O"
    state.board[0][0][2] = "O"
    state._small_board_cache[0][0] = NOT_COMPUTED
    
    state.board[0][1][0] = "O"
    state.board[0][1][1] = "O"
    state.board[0][1][2] = "O"
    state._small_board_cache[0][1] = NOT_COMPUTED
    
    score_x = evaluate_state(state, "X")
    
    # X should recognize this as a bad position (opponent has threat)
    assert score_x < 0, f"Should recognize opponent threat, got {score_x}"
    
    print(f"✓ Opponent threat detection: score={score_x:.0f}")


def test_quick_evaluate():
    """Test quick evaluation function"""
    state = GameState()
    
    # X wins center board
    state.board[1][1][0] = "X"
    state.board[1][1][1] = "X"
    state.board[1][1][2] = "X"
    state._small_board_cache[1][1] = NOT_COMPUTED
    
    score = quick_evaluate(state, "X")
    
    assert score > 0, "Quick evaluate should be positive for won board"
    
    print(f"✓ Quick evaluate works: {score:.0f}")


def test_symmetry():
    """Test that evaluation is symmetric for both players"""
    state = GameState()
    
    # X wins a corner board
    state.board[0][0][0] = "X"
    state.board[0][0][1] = "X"
    state.board[0][0][2] = "X"
    state._small_board_cache[0][0] = NOT_COMPUTED
    
    score_x = evaluate_state(state, "X")
    score_o = evaluate_state(state, "O")
    
    # Winner should have positive score, loser should have negative
    assert score_x > 0, f"X should have positive score, got {score_x}"
    assert score_o < 0, f"O should have negative score, got {score_o}"
    
    # Both should recognize the same board state value (opposite signs)
    # Allow for some difference due to mobility bonus
    diff = abs(abs(score_x) - abs(score_o))
    assert diff < 500, f"Score magnitudes should be similar: X={score_x:.0f}, O={score_o:.0f}"
    
    print(f"✓ Evaluation symmetry: X={score_x:.0f}, O={score_o:.0f}")


def run_all_tests():
    """Run all evaluation tests"""
    print("\n=== Running Evaluation Tests ===\n")
    
    test_empty_board_evaluation()
    test_winning_state_evaluation()
    test_small_board_win_value()
    test_center_control_value()
    test_two_in_row_threat()
    test_blocking_value()
    test_quick_evaluate()
    test_symmetry()
    
    print("\n=== All Evaluation Tests Passed! ===\n")


if __name__ == "__main__":
    run_all_tests()
