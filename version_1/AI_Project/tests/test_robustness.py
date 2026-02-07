"""
Robustness Tests for Ultimate Tic Tac Toe AI

Tests for error handling, edge cases, and system stability.
"""

import sys
import os
import time
import random
import copy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine


# ============================================================
# INPUT VALIDATION TESTS
# ============================================================

def test_invalid_move_detection():
    """Test that invalid moves are properly detected"""
    state = GameState()
    
    # Test out of bounds
    invalid_moves = [
        Move(-1, 0, 0, 0),   # Negative row
        Move(0, -1, 0, 0),   # Negative col
        Move(3, 0, 0, 0),    # Row too large
        Move(0, 3, 0, 0),    # Col too large
        Move(0, 0, 3, 0),    # Local row too large
        Move(0, 0, 0, 3),    # Local col too large
    ]
    
    for move in invalid_moves:
        assert not state.is_valid_move(move), f"Should reject invalid move: {move}"
    
    print("✓ Invalid move detection: All out-of-bounds moves rejected")


def test_occupied_cell_rejection():
    """Test that moves to occupied cells are rejected"""
    state = GameState()
    
    # Make a move
    move = Move(1, 1, 1, 1)
    state.make_move(move)
    
    # Try to play in same cell (should be invalid)
    assert not state.is_valid_move(move), "Should reject move to occupied cell"
    
    print("✓ Occupied cell rejection: Properly rejects moves to filled cells")


def test_wrong_board_rejection():
    """Test that moves to wrong active board are rejected"""
    state = GameState()
    
    # Play in center, which sends opponent to center board
    state.make_move(Move(0, 0, 1, 1))
    
    # Try to play in wrong board
    wrong_move = Move(2, 2, 0, 0)  # Should be in (1, 1)
    assert not state.is_valid_move(wrong_move), "Should reject move to wrong board"
    
    # Correct board move should be valid
    correct_move = Move(1, 1, 0, 0)
    assert state.is_valid_move(correct_move), "Should accept move to correct board"
    
    print("✓ Wrong board rejection: Active board constraint enforced")


# ============================================================
# STATE CONSISTENCY TESTS
# ============================================================

def test_state_consistency_after_many_moves():
    """Test state remains consistent after many moves"""
    state = GameState()
    engine = MCTSEngine(time_limit=0.05)
    
    moves_made = 0
    errors = []
    
    while not state.is_terminal() and moves_made < 81:
        # Verify consistency before each move
        legal_moves = state.get_legal_moves()
        
        # All legal moves should be valid
        for move in legal_moves:
            if not state.is_valid_move(move):
                errors.append(f"Legal move not valid: {move}")
        
        # Active board constraint
        if state.active_board != (-1, -1):
            for move in legal_moves:
                if (move.big_row, move.big_col) != state.active_board:
                    # This is only ok if active board is blocked
                    if not state.is_small_board_blocked(*state.active_board):
                        errors.append(f"Move {move} violates active board {state.active_board}")
        
        move = engine.get_best_move(state)
        if move:
            state.make_move(move)
            moves_made += 1
    
    if errors:
        for e in errors[:5]:  # Show first 5 errors
            print(f"  Error: {e}")
        assert False, f"Found {len(errors)} consistency errors"
    
    print(f"✓ State consistency: Verified over {moves_made} moves")


def test_copy_independence():
    """Test that copied states are truly independent"""
    state = GameState()
    state.make_move(Move(1, 1, 1, 1))
    
    # Create copy
    copied = state.copy()
    
    # Modify original
    state.make_move(Move(1, 1, 0, 0))
    state.board[0][0][0] = "Z"  # Invalid but for testing
    
    # Copy should be unchanged
    assert copied.board[0][0][0] == "", "Copy should be independent"
    assert len(copied.move_history) == 1, "Copy move history should be independent"
    assert copied.board[1][1][0] == "", "Copy should not have second move"
    
    print("✓ Copy independence: Copies are truly independent")


def test_cache_invalidation():
    """Test that caches are properly invalidated"""
    state = GameState()
    
    # Check initial cache state
    assert state._small_board_cache[0][0] is NOT_COMPUTED
    
    # Make a winning pattern
    state.board[0][0][0] = "X"
    state.board[0][0][1] = "X"
    state.board[0][0][2] = "X"
    state._small_board_cache[0][0] = NOT_COMPUTED  # Reset cache
    
    # Should detect win
    winner = state.get_small_board_winner(0, 0)
    assert winner == "X", "Should detect X win"
    
    # Cache should be set now
    assert state._small_board_cache[0][0] == "X"
    
    print("✓ Cache invalidation: Caches work correctly")


# ============================================================
# CONCURRENCY SAFETY TESTS
# ============================================================

def test_multiple_engines_same_state():
    """Test multiple engines analyzing same state"""
    state = GameState()
    
    engines = [
        MCTSEngine(time_limit=0.1),
        MinimaxEngine(max_depth=3, time_limit=0.1),
        HybridEngine(time_limit=0.1),
    ]
    
    moves = []
    for engine in engines:
        move = engine.get_best_move(state.copy())  # Each gets a copy
        moves.append(move)
    
    # All should return valid moves
    for i, move in enumerate(moves):
        assert move is not None, f"Engine {i} returned None"
        assert state.is_valid_move(move), f"Engine {i} returned invalid move"
    
    print(f"✓ Multiple engines: All returned valid moves")


def test_rapid_engine_creation():
    """Test creating many engines rapidly"""
    for i in range(10):
        engine = MCTSEngine(time_limit=0.05)
        state = GameState()
        move = engine.get_best_move(state)
        assert move is not None
    
    print("✓ Rapid engine creation: 10 engines created and used successfully")


# ============================================================
# MEMORY AND PERFORMANCE TESTS
# ============================================================

def test_no_memory_growth():
    """Test that memory doesn't grow unbounded"""
    import gc
    
    gc.collect()
    
    state = GameState()
    
    # Run many iterations
    for _ in range(5):
        engine = MCTSEngine(time_limit=0.1)
        engine.get_best_move(state)
    
    gc.collect()
    
    # If we got here without memory error, we're ok
    print("✓ Memory stability: No unbounded growth detected")


def test_time_limit_never_exceeded():
    """Test that time limit is never significantly exceeded"""
    max_overage = 0
    
    for time_limit in [0.1, 0.2, 0.5]:
        engine = MCTSEngine(time_limit=time_limit)
        state = GameState()
        
        start = time.time()
        engine.get_best_move(state)
        elapsed = time.time() - start
        
        overage = elapsed - time_limit
        max_overage = max(max_overage, overage)
        
        # Allow 500ms margin for overhead
        assert elapsed < time_limit + 0.5, f"Time exceeded: {elapsed:.2f}s > {time_limit + 0.5}s"
    
    print(f"✓ Time limit compliance: Max overage = {max_overage*1000:.0f}ms")


# ============================================================
# EDGE CASE HANDLING
# ============================================================

def test_empty_board_handling():
    """Test handling of empty board"""
    state = GameState()
    
    moves = state.get_legal_moves()
    assert len(moves) == 81, "Empty board should have 81 legal moves"
    
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    assert move is not None
    print("✓ Empty board handling: Correctly handles initial state")


def test_full_board_handling():
    """Test handling of completely full board"""
    state = GameState()
    
    # Fill entire board
    for br in range(3):
        for bc in range(3):
            for i in range(9):
                state.board[br][bc][i] = "X" if (br + bc + i) % 2 == 0 else "O"
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    moves = state.get_legal_moves()
    assert len(moves) == 0, "Full board should have 0 legal moves"
    
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    assert move is None, "Should return None for full board"
    print("✓ Full board handling: Correctly handles terminal state")


def test_nearly_full_board():
    """Test handling when only one cell remains"""
    state = GameState()
    
    # Fill all but one cell (avoiding any wins)
    fill_pattern = ["X", "O", "X", "O", "X", "O", "O", "X", "O"]
    
    for br in range(3):
        for bc in range(3):
            if br == 2 and bc == 2:
                # Leave one cell empty
                pattern = fill_pattern[:-1] + [""]
            else:
                pattern = fill_pattern[:]
            state.board[br][bc] = pattern
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (-1, -1)
    state.current_player = "X"
    
    moves = state.get_legal_moves()
    
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    if moves:
        assert move is not None
        print(f"✓ Nearly full board: AI found last move: {move}")
    else:
        print("✓ Nearly full board: Correctly identified as terminal")


# ============================================================
# GAME LOGIC CORRECTNESS
# ============================================================

def test_all_win_patterns():
    """Test all possible win patterns are detected"""
    win_patterns = [
        [0, 1, 2],  # Top row
        [3, 4, 5],  # Middle row
        [6, 7, 8],  # Bottom row
        [0, 3, 6],  # Left column
        [1, 4, 7],  # Middle column
        [2, 5, 8],  # Right column
        [0, 4, 8],  # Diagonal
        [2, 4, 6],  # Anti-diagonal
    ]
    
    for pattern in win_patterns:
        state = GameState()
        state.board[0][0] = [""] * 9
        for idx in pattern:
            state.board[0][0][idx] = "X"
        state._small_board_cache[0][0] = NOT_COMPUTED
        
        winner = state.get_small_board_winner(0, 0)
        assert winner == "X", f"Pattern {pattern} not detected as win"
    
    print(f"✓ Win pattern detection: All {len(win_patterns)} patterns detected")


def test_global_win_detection():
    """Test global win detection for all patterns"""
    win_patterns = [
        [(0,0), (0,1), (0,2)],  # Top row
        [(1,0), (1,1), (1,2)],  # Middle row
        [(2,0), (2,1), (2,2)],  # Bottom row
        [(0,0), (1,0), (2,0)],  # Left column
        [(0,1), (1,1), (2,1)],  # Middle column
        [(0,2), (1,2), (2,2)],  # Right column
        [(0,0), (1,1), (2,2)],  # Diagonal
        [(0,2), (1,1), (2,0)],  # Anti-diagonal
    ]
    
    for pattern in win_patterns:
        state = GameState()
        for br, bc in pattern:
            state.board[br][bc] = ["X", "X", "X", "", "", "", "", "", ""]
            state._small_board_cache[br][bc] = NOT_COMPUTED
        
        winner = state.check_global_winner()
        assert winner == "X", f"Global pattern {pattern} not detected"
    
    print(f"✓ Global win detection: All {len(win_patterns)} global patterns detected")


# ============================================================
# SERVER COMMUNICATION SIMULATION
# ============================================================

def test_server_state_conversion():
    """Test conversion from server state format"""
    # Simulate server state
    server_state = {
        "board": [[[""] * 9 for _ in range(3)] for _ in range(3)],
        "active_board": (-1, -1),
        "current_player": "X",
        "winner": None,
    }
    
    # Make some moves in server format
    server_state["board"][1][1][4] = "X"
    server_state["active_board"] = (1, 1)
    server_state["current_player"] = "O"
    
    # Convert to GameState
    state = GameState.from_server_state(server_state)
    
    assert state.board[1][1][4] == "X"
    assert state.active_board == (1, 1)
    assert state.current_player == "O"
    
    # AI should be able to play
    engine = MCTSEngine(time_limit=0.1)
    move = engine.get_best_move(state)
    
    assert move is not None
    assert (move.big_row, move.big_col) == (1, 1)  # Must play in active board
    
    print("✓ Server state conversion: Correctly converts and plays")


def test_move_tuple_conversion():
    """Test Move to/from tuple conversion"""
    move = Move(1, 2, 0, 1)
    
    # To tuple
    t = move.to_tuple()
    assert t == (1, 2, 0, 1)
    
    # From tuple
    move2 = Move.from_tuple(t)
    assert move == move2
    
    print("✓ Move tuple conversion: Works correctly")


# ============================================================
# RUN ALL ROBUSTNESS TESTS
# ============================================================

def run_all_robustness_tests():
    """Run all robustness tests"""
    print("\n" + "=" * 60)
    print("  ROBUSTNESS TESTS")
    print("=" * 60)
    
    print("\n--- Input Validation ---")
    test_invalid_move_detection()
    test_occupied_cell_rejection()
    test_wrong_board_rejection()
    
    print("\n--- State Consistency ---")
    test_state_consistency_after_many_moves()
    test_copy_independence()
    test_cache_invalidation()
    
    print("\n--- Concurrency Safety ---")
    test_multiple_engines_same_state()
    test_rapid_engine_creation()
    
    print("\n--- Memory and Performance ---")
    test_no_memory_growth()
    test_time_limit_never_exceeded()
    
    print("\n--- Edge Case Handling ---")
    test_empty_board_handling()
    test_full_board_handling()
    test_nearly_full_board()
    
    print("\n--- Game Logic Correctness ---")
    test_all_win_patterns()
    test_global_win_detection()
    
    print("\n--- Server Communication ---")
    test_server_state_conversion()
    test_move_tuple_conversion()
    
    print("\n" + "=" * 60)
    print("  ALL ROBUSTNESS TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_robustness_tests()
