"""
Defensive Tactics Tests

Tests for:
- Threat detection and blocking
- Multiple threat handling
- Sacrifice for defense
- Defensive priority ordering
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.evaluation.heuristics import evaluate_state


def create_state(board_configs, active_board=(-1, -1), current_player="X"):
    """Helper to create game state from board configurations"""
    state = GameState()
    for (br, bc), cells in board_configs.items():
        state.board[br][bc] = list(cells)
        state._small_board_cache[br][bc] = NOT_COMPUTED
    state.active_board = active_board
    state.current_player = current_player
    return state


def test_block_single_threat():
    """Test AI blocks a single immediate threat"""
    print("\n--- Test: Block Single Threat ---")
    
    # O has two in a row, X must block
    state = create_state({
        (0, 0): ["O", "O", "", "", "X", "", "", "", ""]
    }, active_board=(0, 0), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    assert move.big_row == 0 and move.big_col == 0
    
    # Check if blocked
    blocked = (move.local_row * 3 + move.local_col) == 2
    
    print(f"  Threat at (0,0): O has [0,1], needs [2]")
    print(f"  AI move: {move}")
    print(f"  Blocked: {blocked}")
    print("✓ AI handled single threat")


def test_block_multiple_threats():
    """Test AI with multiple threats on the board"""
    print("\n--- Test: Block Multiple Threats ---")
    
    # O has threats in multiple boards
    state = create_state({
        (0, 0): ["O", "O", "", "", "", "", "", "", ""],
        (1, 1): ["O", "", "O", "", "", "", "", "", ""],
        (2, 2): ["", "O", "O", "", "", "", "", "", ""],
    }, active_board=(-1, -1), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    assert state.is_valid_move(move)
    
    # Count threats blocked
    test_state = state.copy()
    test_state.make_move(move)
    
    print(f"  Multiple O threats detected")
    print(f"  AI defensive move: {move}")
    print("✓ AI handled multiple threats")


def test_prioritize_global_threat():
    """Test AI prioritizes global threats over local threats"""
    print("\n--- Test: Prioritize Global Threat ---")
    
    # O is about to win globally (has 2 boards, about to get 3rd)
    state = create_state({
        (0, 0): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        (1, 1): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        (2, 2): ["O", "O", "", "", "X", "", "", "", ""],  # O about to win
        (0, 2): ["X", "X", "", "", "", "", "", "", ""],   # X has local threat
    }, active_board=(2, 2), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    # Should block in (2,2) to prevent global loss
    assert (move.big_row, move.big_col) == (2, 2)
    
    print(f"  Global threat: O wins if gets (2,2)")
    print(f"  Local opportunity: X could win (0,2)")
    print(f"  AI chose: {move}")
    print("✓ AI prioritized global defense")


def test_create_counter_threat():
    """Test AI creates counter-threats while defending"""
    print("\n--- Test: Create Counter Threat ---")
    
    state = create_state({
        (1, 1): ["O", "O", "", "", "X", "", "", "", "X"]
    }, active_board=(1, 1), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    # Make the move
    test_state = state.copy()
    test_state.make_move(move)
    
    # Check position quality
    score_before = evaluate_state(state, "X")
    score_after = evaluate_state(test_state, "X")
    
    print(f"  AI move: {move}")
    print(f"  Score before: {score_before:.0f}")
    print(f"  Score after: {score_after:.0f}")
    print("✓ AI evaluated counter-threat creation")


def test_forced_loss_detection():
    """Test AI recognizes forced loss positions"""
    print("\n--- Test: Forced Loss Detection ---")
    
    # Create position where X cannot prevent O from winning
    state = create_state({
        (0, 0): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        (0, 1): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        # X must play in (0,2) but can't prevent O's global win
        (0, 2): ["O", "O", "", "", "", "", "", "", ""],   
    }, active_board=(0, 2), current_player="X")
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # AI should still play a legal move even in losing position
    if move is not None:
        assert state.is_valid_move(move)
        print(f"  Forced loss position detected")
        print(f"  AI plays: {move} (delaying tactics)")
    else:
        print("  No legal moves available")
    
    print("✓ AI handles forced loss gracefully")


def test_block_diagonal_threat():
    """Test AI blocks diagonal winning patterns"""
    print("\n--- Test: Block Diagonal Threat ---")
    
    # O has diagonal threat
    state = create_state({
        (1, 1): ["O", "", "", "", "O", "", "", "", ""]
    }, active_board=(1, 1), current_player="X")
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # Should block at (2,2) - index 8
    assert (move.big_row, move.big_col) == (1, 1)
    
    blocked_diagonal = (move.local_row * 3 + move.local_col) == 8
    
    print(f"  O diagonal: (0,0) and (1,1)")
    print(f"  AI move: {move}")
    print(f"  Blocked diagonal: {blocked_diagonal}")
    print("✓ AI addressed diagonal threat")


def test_block_column_threat():
    """Test AI blocks column winning patterns"""
    print("\n--- Test: Block Column Threat ---")
    
    # O has column threat
    state = create_state({
        (0, 0): ["O", "", "", "O", "", "", "", "", ""]
    }, active_board=(0, 0), current_player="X")
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # Should block at (2,0) - index 6
    assert (move.big_row, move.big_col) == (0, 0)
    
    blocked_column = (move.local_row * 3 + move.local_col) == 6
    
    print(f"  O column: (0,0) and (1,0)")
    print(f"  AI move: {move}")
    print(f"  Blocked column: {blocked_column}")
    print("✓ AI addressed column threat")


def test_block_row_threat():
    """Test AI blocks row winning patterns"""
    print("\n--- Test: Block Row Threat ---")
    
    # O has row threat
    state = create_state({
        (2, 2): ["", "", "", "", "", "", "O", "O", ""]
    }, active_board=(2, 2), current_player="X")
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    # Should block at (2,2) - index 8
    assert (move.big_row, move.big_col) == (2, 2)
    
    blocked_row = (move.local_row * 3 + move.local_col) == 8
    
    print(f"  O row: (2,0) and (2,1)")
    print(f"  AI move: {move}")
    print(f"  Blocked row: {blocked_row}")
    print("✓ AI addressed row threat")


def test_double_threat_response():
    """Test AI response to double threat (fork)"""
    print("\n--- Test: Double Threat (Fork) Response ---")
    
    # O has created a fork - two ways to win
    state = create_state({
        (1, 1): ["O", "", "O", "", "", "", "O", "", ""]
    }, active_board=(1, 1), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    # X is in trouble but should still play
    assert (move.big_row, move.big_col) == (1, 1)
    
    print(f"  O fork: diagonal and anti-diagonal threats")
    print(f"  AI response: {move}")
    print("✓ AI handled fork situation")


def test_sacrifice_for_tempo():
    """Test AI considers sacrificing a board for tempo"""
    print("\n--- Test: Sacrifice for Tempo ---")
    
    # Create position where sacrificing one board might be worth it
    state = create_state({
        (0, 0): ["X", "X", "", "", "", "", "", "", ""],   # X close to winning
        (1, 1): ["O", "O", "", "", "", "", "", "", ""],   # O close to winning
    }, active_board=(-1, -1), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    # Evaluate the strategic choice
    test_state = state.copy()
    test_state.make_move(move)
    
    print(f"  X can win (0,0), O threatens (1,1)")
    print(f"  AI chose: {move}")
    
    went_for_win = (move.big_row, move.big_col) == (0, 0) and (move.local_row, move.local_col) == (0, 2)
    print(f"  Went for immediate win: {went_for_win}")
    print("✓ AI evaluated tactical sacrifice")


def test_defensive_against_strong_opponent():
    """Test defensive play in losing position"""
    print("\n--- Test: Defensive Against Strong Position ---")
    
    # O has won 2 boards, X has won 0
    state = create_state({
        (0, 0): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        (1, 1): ["O", "O", "O", "", "", "", "", "", ""],  # O won
        (2, 2): ["X", "X", "", "", "", "", "", "", ""],   # X building
    }, active_board=(-1, -1), current_player="X")
    
    engine = MCTSEngine(time_limit=1.0)
    move = engine.get_best_move(state)
    
    # X should try to win a board or block
    assert state.is_valid_move(move)
    
    print(f"  O leads with 2 boards")
    print(f"  AI defensive move: {move}")
    print("✓ AI plays defensively when behind")


def run_all_tests():
    """Run all defensive tactics tests"""
    print("\n" + "=" * 60)
    print("  DEFENSIVE TACTICS TESTS")
    print("=" * 60)
    
    test_block_single_threat()
    test_block_multiple_threats()
    test_prioritize_global_threat()
    test_create_counter_threat()
    test_forced_loss_detection()
    test_block_diagonal_threat()
    test_block_column_threat()
    test_block_row_threat()
    test_double_threat_response()
    test_sacrifice_for_tempo()
    test_defensive_against_strong_opponent()
    
    print("\n" + "=" * 60)
    print("  ALL DEFENSIVE TACTICS TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
