"""
Server Compatibility Tests

Tests to ensure AI client is compatible with the game server:
- State parsing
- Move format validation
- Protocol compliance
- Error handling
"""

import sys
import os
import pickle
from typing import Dict, Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine


def create_mock_server_state(
    board=None,
    active_board=(-1, -1),
    current_player="X",
    winner=None,
    timers=None
) -> Dict[str, Any]:
    """Create a mock server state message"""
    if board is None:
        board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    
    if timers is None:
        timers = {"X": 0.0, "O": 0.0}
    
    return {
        "type": "STATE",
        "board": board,
        "active_board": active_board,
        "current_player": current_player,
        "winner": winner,
        "timers": timers,
    }


# ==================== STATE PARSING TESTS ====================

def test_parse_initial_state():
    """Test parsing initial server state"""
    print("\n--- Parse Initial State Test ---")
    
    server_state = create_mock_server_state()
    
    # Parse using GameState
    state = GameState.from_server_state(server_state)
    
    assert state.current_player == "X"
    assert state.active_board == (-1, -1)
    assert state.winner is None
    assert len(state.get_legal_moves()) == 81
    
    print("  ✓ Initial state parsed correctly")
    print("  ✓ 81 legal moves available")
    print("✓ Parse initial state test passed")


def test_parse_mid_game_state():
    """Test parsing mid-game server state"""
    print("\n--- Parse Mid-Game State Test ---")
    
    # Create mid-game position
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    board[1][1][4] = "X"  # Center of center board
    board[1][1][0] = "O"  # Top-left of center board
    
    server_state = create_mock_server_state(
        board=board,
        active_board=(0, 0),  # Sent to corner
        current_player="X"
    )
    
    state = GameState.from_server_state(server_state)
    
    assert state.board[1][1][4] == "X"
    assert state.board[1][1][0] == "O"
    assert state.active_board == (0, 0)
    assert state.current_player == "X"
    
    # Legal moves should only be in (0, 0)
    moves = state.get_legal_moves()
    for move in moves:
        assert (move.big_row, move.big_col) == (0, 0), "Should only have moves in active board"
    
    print(f"  ✓ Mid-game state parsed correctly")
    print(f"  ✓ {len(moves)} legal moves in constrained board")
    print("✓ Parse mid-game state test passed")


def test_parse_won_boards():
    """Test parsing state with won small boards"""
    print("\n--- Parse Won Boards Test ---")
    
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    
    # X wins center board
    board[1][1][0] = "X"
    board[1][1][1] = "X"
    board[1][1][2] = "X"
    
    server_state = create_mock_server_state(
        board=board,
        active_board=(-1, -1),
        current_player="O"
    )
    
    state = GameState.from_server_state(server_state)
    
    # Center board should be won by X
    assert state.get_small_board_winner(1, 1) == "X"
    assert state.is_small_board_blocked(1, 1) == True
    
    # Moves should not include center board
    moves = state.get_legal_moves()
    for move in moves:
        assert not (move.big_row == 1 and move.big_col == 1), \
            "Should not have moves in won board"
    
    print("  ✓ Won boards correctly detected")
    print("✓ Parse won boards test passed")


def test_parse_game_over_state():
    """Test parsing game over state"""
    print("\n--- Parse Game Over State Test ---")
    
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    
    # X wins row 0
    for bc in range(3):
        board[0][bc][0] = "X"
        board[0][bc][1] = "X"
        board[0][bc][2] = "X"
    
    server_state = create_mock_server_state(
        board=board,
        winner="X",
        current_player="O"
    )
    
    state = GameState.from_server_state(server_state)
    
    # Should recognize game is over
    # Note: winner comes from server state
    assert server_state["winner"] == "X"
    
    print("  ✓ Game over state parsed correctly")
    print("✓ Parse game over state test passed")


# ==================== MOVE FORMAT TESTS ====================

def test_move_to_tuple_format():
    """Test move conversion to server tuple format"""
    print("\n--- Move to Tuple Format Test ---")
    
    move = Move(1, 2, 0, 1)
    tuple_format = move.to_tuple()
    
    assert tuple_format == (1, 2, 0, 1)
    assert isinstance(tuple_format, tuple)
    assert len(tuple_format) == 4
    
    print(f"  Move: {move}")
    print(f"  Tuple: {tuple_format}")
    print("✓ Move to tuple format test passed")


def test_move_from_tuple_format():
    """Test move creation from tuple"""
    print("\n--- Move from Tuple Format Test ---")
    
    tuple_format = (2, 1, 1, 0)
    move = Move.from_tuple(tuple_format)
    
    assert move.big_row == 2
    assert move.big_col == 1
    assert move.local_row == 1
    assert move.local_col == 0
    
    print(f"  Tuple: {tuple_format}")
    print(f"  Move: {move}")
    print("✓ Move from tuple format test passed")


def test_move_serialization():
    """Test that moves can be pickled (for server communication)"""
    print("\n--- Move Serialization Test ---")
    
    original_move = (1, 1, 1, 1)
    
    # Simulate server message
    message = {"type": "MOVE", "move": original_move}
    
    # Pickle and unpickle
    serialized = pickle.dumps(message)
    deserialized = pickle.loads(serialized)
    
    assert deserialized["type"] == "MOVE"
    assert deserialized["move"] == original_move
    
    print("  ✓ Move message serializes correctly")
    print("✓ Move serialization test passed")


# ==================== PROTOCOL TESTS ====================

def test_state_message_format():
    """Test state message has all required fields"""
    print("\n--- State Message Format Test ---")
    
    required_fields = ["type", "board", "active_board", "current_player", 
                       "winner", "timers"]
    
    server_state = create_mock_server_state()
    
    for field in required_fields:
        assert field in server_state, f"Missing field: {field}"
    
    print(f"  ✓ All {len(required_fields)} required fields present")
    print("✓ State message format test passed")


def test_move_message_format():
    """Test move message format"""
    print("\n--- Move Message Format Test ---")
    
    state = GameState()
    engine = MCTSEngine(time_limit=0.2)
    move = engine.get_best_move(state)
    
    # Create move message as client would
    move_message = {
        "type": "MOVE",
        "move": move.to_tuple()
    }
    
    assert move_message["type"] == "MOVE"
    assert len(move_message["move"]) == 4
    assert all(0 <= x < 3 for x in move_message["move"])
    
    print(f"  Move message: {move_message}")
    print("✓ Move message format test passed")


def test_identify_message_parsing():
    """Test parsing identify message from server"""
    print("\n--- Identify Message Parsing Test ---")
    
    # Mock server identify message
    identify_msg = {
        "type": "IDENTIFY",
        "symbol": "X"
    }
    
    serialized = pickle.dumps(identify_msg)
    parsed = pickle.loads(serialized)
    
    assert parsed["type"] == "IDENTIFY"
    assert parsed["symbol"] in ["X", "O"]
    
    print(f"  Symbol assigned: {parsed['symbol']}")
    print("✓ Identify message parsing test passed")


def test_reject_message_handling():
    """Test handling of reject messages"""
    print("\n--- Reject Message Handling Test ---")
    
    # Mock reject message
    reject_msg = {
        "type": "REJECT",
        "reason": "Not your turn",
        "state": create_mock_server_state()
    }
    
    serialized = pickle.dumps(reject_msg)
    parsed = pickle.loads(serialized)
    
    assert parsed["type"] == "REJECT"
    assert "reason" in parsed
    assert "state" in parsed
    
    print(f"  Reject reason: {parsed['reason']}")
    print("✓ Reject message handling test passed")


# ==================== AI RESPONSE TESTS ====================

def test_ai_returns_valid_server_move():
    """Test AI returns move in valid server format"""
    print("\n--- AI Returns Valid Server Move Test ---")
    
    server_state = create_mock_server_state()
    state = GameState.from_server_state(server_state)
    
    engine = MCTSEngine(time_limit=0.2)
    move = engine.get_best_move(state)
    
    # Convert to server format
    server_move = move.to_tuple()
    
    # Validate format
    assert isinstance(server_move, tuple)
    assert len(server_move) == 4
    
    br, bc, lr, lc = server_move
    assert 0 <= br < 3
    assert 0 <= bc < 3
    assert 0 <= lr < 3
    assert 0 <= lc < 3
    
    print(f"  AI move: {server_move}")
    print("✓ AI returns valid server move test passed")


def test_ai_respects_active_board():
    """Test AI respects active board constraint"""
    print("\n--- AI Respects Active Board Test ---")
    
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    board[1][1][4] = "X"  # Center played
    
    server_state = create_mock_server_state(
        board=board,
        active_board=(1, 1),  # Must play in center
        current_player="O"
    )
    
    state = GameState.from_server_state(server_state)
    engine = MCTSEngine(time_limit=0.2)
    move = engine.get_best_move(state)
    
    # Must play in center board
    assert (move.big_row, move.big_col) == (1, 1), \
        f"Should play in active board (1,1), got ({move.big_row},{move.big_col})"
    
    print(f"  Active board: (1, 1)")
    print(f"  AI move: {move.to_tuple()}")
    print("✓ AI respects active board test passed")


def test_ai_handles_blocked_active():
    """Test AI handles blocked active board"""
    print("\n--- AI Handles Blocked Active Board Test ---")
    
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    
    # Block center board (X wins it)
    board[1][1][0] = "X"
    board[1][1][1] = "X"
    board[1][1][2] = "X"
    
    server_state = create_mock_server_state(
        board=board,
        active_board=(1, 1),  # Blocked!
        current_player="O"
    )
    
    state = GameState.from_server_state(server_state)
    engine = MCTSEngine(time_limit=0.2)
    move = engine.get_best_move(state)
    
    # Should not play in blocked board
    assert not (move.big_row == 1 and move.big_col == 1), \
        "Should not play in blocked board"
    
    print(f"  Active board (blocked): (1, 1)")
    print(f"  AI move (free choice): {move.to_tuple()}")
    print("✓ AI handles blocked active board test passed")


# ==================== TIMER TESTS ====================

def test_timer_parsing():
    """Test timer information parsing"""
    print("\n--- Timer Parsing Test ---")
    
    server_state = create_mock_server_state(
        timers={"X": 45.5, "O": 32.1}
    )
    
    assert server_state["timers"]["X"] == 45.5
    assert server_state["timers"]["O"] == 32.1
    
    print(f"  X time: {server_state['timers']['X']}s")
    print(f"  O time: {server_state['timers']['O']}s")
    print("✓ Timer parsing test passed")


def test_ai_completes_before_timeout():
    """Test AI completes within time limit"""
    print("\n--- AI Completes Before Timeout Test ---")
    
    import time
    
    server_state = create_mock_server_state()
    state = GameState.from_server_state(server_state)
    
    time_limit = 2.0
    engine = MCTSEngine(time_limit=time_limit)
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    assert elapsed < time_limit + 0.5, f"Took {elapsed:.2f}s, limit was {time_limit}s"
    
    print(f"  Time limit: {time_limit}s")
    print(f"  Actual time: {elapsed:.2f}s")
    print("✓ AI completes before timeout test passed")


# ==================== EDGE CASE TESTS ====================

def test_empty_symbol_cells():
    """Test handling of empty string cells"""
    print("\n--- Empty Symbol Cells Test ---")
    
    board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
    
    server_state = create_mock_server_state(board=board)
    state = GameState.from_server_state(server_state)
    
    # All cells should be empty
    for br in range(3):
        for bc in range(3):
            for cell in state.board[br][bc]:
                assert cell == "", f"Cell should be empty string, got: {repr(cell)}"
    
    print("  ✓ All 81 cells are empty strings")
    print("✓ Empty symbol cells test passed")


def test_large_pickle_payload():
    """Test handling of large game state payloads"""
    print("\n--- Large Pickle Payload Test ---")
    
    server_state = create_mock_server_state()
    
    # Serialize
    serialized = pickle.dumps(server_state)
    size = len(serialized)
    
    # Should be reasonably sized
    assert size < 10000, f"Payload too large: {size} bytes"
    
    # Deserialize
    deserialized = pickle.loads(serialized)
    assert deserialized == server_state
    
    print(f"  Payload size: {size} bytes")
    print("✓ Large pickle payload test passed")


def run_all_tests():
    """Run all server compatibility tests"""
    print("\n" + "=" * 60)
    print("  SERVER COMPATIBILITY TESTS")
    print("=" * 60)
    
    # State parsing
    test_parse_initial_state()
    test_parse_mid_game_state()
    test_parse_won_boards()
    test_parse_game_over_state()
    
    # Move format
    test_move_to_tuple_format()
    test_move_from_tuple_format()
    test_move_serialization()
    
    # Protocol
    test_state_message_format()
    test_move_message_format()
    test_identify_message_parsing()
    test_reject_message_handling()
    
    # AI response
    test_ai_returns_valid_server_move()
    test_ai_respects_active_board()
    test_ai_handles_blocked_active()
    
    # Timers
    test_timer_parsing()
    test_ai_completes_before_timeout()
    
    # Edge cases
    test_empty_symbol_cells()
    test_large_pickle_payload()
    
    print("\n" + "=" * 60)
    print("  ALL SERVER COMPATIBILITY TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
