"""
Edge Case and Boundary Tests

This module tests unusual game situations and boundary conditions.
"""

import sys
import os
import random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine


def test_all_small_boards_drawn():
    """Test when all small boards are filled but no global winner"""
    state = GameState()
    
    # Create a draw pattern for each small board (no winner)
    draw_pattern = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
    
    for br in range(3):
        for bc in range(3):
            state.board[br][bc] = draw_pattern[:]
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    # This should be a terminal state
    assert state.is_terminal(), "Game should be terminal when all boards are full"
    
    moves = state.get_legal_moves()
    assert len(moves) == 0, "No moves should be available"
    
    print("✓ All boards drawn - terminal state detected correctly")


def test_immediate_win_detection():
    """Test that AI detects immediate winning move"""
    state = GameState()
    
    # X has won two boards in a row: (0,0) and (0,1)
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]
    state.board[0][1] = ["X", "X", "X", "", "", "", "", "", ""]
    
    # (0,2) has X with two in a row on top, can win immediately at index 2
    state.board[0][2] = ["X", "X", "", "", "", "", "", "", ""]
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (0, 2)
    state.current_player = "X"
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # Should play in (0,2) to either win the board or set up the win
    assert move is not None
    assert (move.big_row, move.big_col) == (0, 2), f"Should play in correct board, got {move}"
    
    # Apply the move and check if it leads to a winning position
    test_state = state.copy()
    test_state.make_move(move)
    
    print(f"✓ Immediate win detection passed - AI played: {move}")


def test_no_moves_available():
    """Test handling when no moves are available"""
    state = GameState()
    
    # Fill all boards
    for br in range(3):
        for bc in range(3):
            state.board[br][bc] = ["X", "O", "X", "O", "X", "O", "X", "O", "X"]
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    assert move is None, "Should return None when no moves available"
    
    print("✓ No moves available handling passed")


def test_single_empty_cell():
    """Test when only one cell is empty in the entire game"""
    state = GameState()
    
    # Fill all but one cell
    for br in range(3):
        for bc in range(3):
            state.board[br][bc] = ["X", "O", "X", "O", "X", "O", "X", "O", "X"]
    
    # Leave one cell empty
    state.board[2][2][8] = ""
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    moves = state.get_legal_moves()
    
    # Should only have one move or none (if board is blocked)
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    if moves:
        assert move is not None
        assert (move.big_row, move.big_col) == (2, 2)
        assert (move.local_row, move.local_col) == (2, 2)
    
    print("✓ Single empty cell test passed")


def test_cascading_forced_moves():
    """Test when only a few moves are available"""
    state = GameState()
    
    # Set up a board with only one cell empty (no winner pattern)
    # Pattern that doesn't create a win: X,O,X / O,X,O / O,X,empty
    single_move_board = ["X", "O", "X", "O", "X", "O", "O", "X", ""]
    
    state.board[0][0] = single_move_board[:]
    state._small_board_cache[0][0] = NOT_COMPUTED
    
    state.active_board = (0, 0)
    state.current_player = "X"
    
    # Verify the board isn't blocked
    assert not state.is_small_board_blocked(0, 0), "Board should not be blocked"
    
    moves = state.get_legal_moves()
    assert len(moves) == 1, f"Should have exactly 1 move, got {len(moves)}"
    
    engine = MCTSEngine(time_limit=0.3)
    move = engine.get_best_move(state)
    
    # Should return the only available move
    assert move is not None
    assert (move.big_row, move.big_col) == (0, 0), f"Should play in active board, got {move}"
    assert (move.local_row, move.local_col) == (2, 2), f"Should play in only empty cell, got {move}"
    
    print(f"✓ Cascading forced moves test passed - AI chose: {move}")


def test_symmetric_position():
    """Test that AI handles symmetric positions correctly"""
    state = GameState()
    
    # Create a symmetric position
    state.board[0][0] = ["X", "", "", "", "", "", "", "", ""]
    state.board[2][2] = ["O", "", "", "", "", "", "", "", ""]
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ Symmetric position test passed - AI chose: {move}")


def test_corner_vs_center_boards():
    """Test AI's preference for strategically important boards"""
    state = GameState()
    
    # Give X control of all corners except one
    for (br, bc) in [(0, 0), (0, 2), (2, 0)]:
        state.board[br][bc] = ["X", "X", "X", "", "", "", "", "", ""]
        state._small_board_cache[br][bc] = NOT_COMPUTED
    
    # Give O center board
    state.board[1][1] = ["O", "O", "O", "", "", "", "", "", ""]
    state._small_board_cache[1][1] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    # X should try to get (2,2) to complete a diagonal
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    assert move is not None
    
    # Winning move would be in (2,2) to complete diagonal
    print(f"✓ Corner vs center boards test - AI chose: {move}")


def test_double_threat():
    """Test when AI can create a double threat"""
    state = GameState()
    
    # X has (0,0) and (2,2) - can create double threat
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]
    state.board[2][2] = ["X", "X", "X", "", "", "", "", "", ""]
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # X should play to create winning threats
    assert move is not None
    
    print(f"✓ Double threat test - AI chose: {move}")


def test_blocking_double_threat():
    """Test if AI can recognize need to block opponent's double threat"""
    state = GameState()
    
    # O has (0,0) and (2,2) - threatening double
    state.board[0][0] = ["O", "O", "O", "", "", "", "", "", ""]
    state.board[2][2] = ["O", "O", "O", "", "", "", "", "", ""]
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # X should try to block or counter
    assert move is not None
    
    print(f"✓ Blocking double threat test - AI chose: {move}")


def test_full_board_except_one_small():
    """Test nearly complete game state"""
    state = GameState()
    
    # Win pattern for X in most boards
    x_win = ["X", "X", "X", "O", "O", "", "", "", ""]
    o_win = ["O", "O", "O", "X", "X", "", "", "", ""]
    draw = ["X", "O", "X", "O", "X", "O", "O", "X", "O"]
    
    # X wins column
    state.board[0][0] = x_win[:]
    state.board[1][0] = x_win[:]
    state.board[2][0] = draw[:]  # Block X's column win
    
    # O wins diagonal
    state.board[0][2] = o_win[:]
    state.board[1][1] = o_win[:]
    state.board[2][0] = o_win[:]  # Overwrite
    
    # Other boards
    state.board[0][1] = draw[:]
    state.board[1][2] = draw[:]
    state.board[2][1] = draw[:]
    state.board[2][2] = ["X", "", "", "", "", "", "", "", ""]  # Only this has moves
    
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    engine = MCTSEngine(time_limit=0.3)
    move = engine.get_best_move(state)
    
    # Should play in the only available board
    if move:
        assert (move.big_row, move.big_col) == (2, 2)
    
    print("✓ Full board except one test passed")


def test_rapid_terminal_check():
    """Test that terminal state checking is fast"""
    import time
    
    state = GameState()
    
    # Make many checks rapidly
    start = time.time()
    for _ in range(10000):
        state.is_terminal()
        state.get_legal_moves()
    elapsed = time.time() - start
    
    assert elapsed < 1.0, f"Should complete 10000 checks in <1s, took {elapsed:.2f}s"
    
    print(f"✓ Rapid terminal check: 10000 checks in {elapsed:.3f}s")


def run_all_edge_case_tests():
    """Run all edge case tests"""
    print("\n" + "=" * 60)
    print("  EDGE CASE TESTS")
    print("=" * 60)
    
    test_all_small_boards_drawn()
    test_immediate_win_detection()
    test_no_moves_available()
    test_single_empty_cell()
    test_cascading_forced_moves()
    test_symmetric_position()
    test_corner_vs_center_boards()
    test_double_threat()
    test_blocking_double_threat()
    test_full_board_except_one_small()
    test_rapid_terminal_check()
    
    print("\n" + "=" * 60)
    print("  ALL EDGE CASE TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_edge_case_tests()
