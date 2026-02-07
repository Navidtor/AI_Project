"""
Tests for GameState class
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED


def test_initial_state():
    """Test initial game state"""
    state = GameState()
    
    assert state.current_player == "X"
    assert state.active_board == (-1, -1)
    assert state.winner is None
    assert len(state.move_history) == 0
    
    # All cells should be empty
    for br in range(3):
        for bc in range(3):
            for cell in state.board[br][bc]:
                assert cell == ""
    
    print("✓ Initial state test passed")


def test_legal_moves_initial():
    """Test legal moves from initial position"""
    state = GameState()
    moves = state.get_legal_moves()
    
    # Should have 81 possible moves initially
    assert len(moves) == 81
    print(f"✓ Initial legal moves: {len(moves)}")


def test_make_move():
    """Test making a move"""
    state = GameState()
    
    # Make a move in center of center board
    move = Move(1, 1, 1, 1)
    state.make_move(move)
    
    assert state.board[1][1][4] == "X"  # Cell should have X
    assert state.current_player == "O"  # Player switched
    assert state.active_board == (1, 1)  # Next player must play in center board
    assert len(state.move_history) == 1
    
    print("✓ Make move test passed")


def test_active_board_constraint():
    """Test that active board constraint is enforced"""
    state = GameState()
    
    # First move: center of top-left board
    move1 = Move(0, 0, 1, 1)
    state.make_move(move1)
    
    # Second move must be in center board (1, 1)
    assert state.active_board == (1, 1)
    
    moves = state.get_legal_moves()
    for move in moves:
        assert (move.big_row, move.big_col) == (1, 1)
    
    print("✓ Active board constraint test passed")


def test_small_board_win():
    """Test detecting small board win"""
    state = GameState()
    
    # X wins top row of center board
    state.board[1][1][0] = "X"
    state.board[1][1][1] = "X"
    state.board[1][1][2] = "X"
    
    # Clear cache to force recalculation
    state._small_board_cache[1][1] = NOT_COMPUTED
    
    winner = state.get_small_board_winner(1, 1)
    assert winner == "X"
    
    print("✓ Small board win detection passed")


def test_global_win():
    """Test detecting global win"""
    state = GameState()
    
    # X wins top row of small boards (0,0), (0,1), (0,2)
    for bc in range(3):
        state.board[0][bc][0] = "X"
        state.board[0][bc][1] = "X"
        state.board[0][bc][2] = "X"
        state._small_board_cache[0][bc] = NOT_COMPUTED
    
    winner = state.check_global_winner()
    assert winner == "X"
    
    print("✓ Global win detection passed")


def test_blocked_board():
    """Test blocked board detection"""
    state = GameState()
    
    # Fill a board without winner (draw)
    state.board[0][0] = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
    state._small_board_cache[0][0] = NOT_COMPUTED
    
    assert state.is_small_board_blocked(0, 0) == True
    
    print("✓ Blocked board detection passed")


def test_copy():
    """Test state copying"""
    state = GameState()
    state.make_move(Move(1, 1, 1, 1))
    
    copied = state.copy()
    
    # Modify original
    state.make_move(Move(1, 1, 0, 0))
    
    # Copy should be unchanged
    assert copied.board[1][1][0] == ""
    assert len(copied.move_history) == 1
    
    print("✓ State copy test passed")


def test_move_equality():
    """Test Move equality"""
    move1 = Move(1, 2, 0, 1)
    move2 = Move(1, 2, 0, 1)
    move3 = Move(1, 2, 0, 2)
    
    assert move1 == move2
    assert move1 != move3
    
    print("✓ Move equality test passed")


def run_all_tests():
    """Run all game state tests"""
    print("\n=== Running GameState Tests ===\n")
    
    test_initial_state()
    test_legal_moves_initial()
    test_make_move()
    test_active_board_constraint()
    test_small_board_win()
    test_global_win()
    test_blocked_board()
    test_copy()
    test_move_equality()
    
    print("\n=== All GameState Tests Passed! ===\n")


if __name__ == "__main__":
    run_all_tests()
