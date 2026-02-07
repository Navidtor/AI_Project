"""
Tests for AI Algorithms
"""

import sys
import os
import time
import random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.competition import CompetitionEngine


def test_mcts_returns_valid_move():
    """Test that MCTS returns a valid move"""
    state = GameState()
    engine = MCTSEngine(time_limit=1.0)
    
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ MCTS returned valid move: {move}")


def test_mcts_single_move():
    """Test MCTS with only one legal move"""
    state = GameState()
    
    # Fill all but one cell of all boards except one
    for br in range(3):
        for bc in range(3):
            if (br, bc) != (0, 0):
                state.board[br][bc] = ["X", "O", "X", "O", "X", "O", "X", "O", "X"]
                state._small_board_cache[br][bc] = NOT_COMPUTED
    
    # Leave only one cell empty in (0,0)
    state.board[0][0] = ["X", "O", "X", "O", "", "O", "X", "O", "X"]
    state.active_board = (-1, -1)
    
    engine = MCTSEngine(time_limit=0.5)
    move = engine.get_best_move(state)
    
    assert move is not None
    assert move.big_row == 0 and move.big_col == 0
    assert move.local_row == 1 and move.local_col == 1  # Center (index 4)
    
    print("✓ MCTS single move test passed")


def test_mcts_time_limit():
    """Test that MCTS respects time limit"""
    state = GameState()
    time_limit = 1.0
    engine = MCTSEngine(time_limit=time_limit)
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    # Should complete within time limit + small margin
    assert elapsed < time_limit + 0.5
    
    print(f"✓ MCTS completed in {elapsed:.2f}s (limit: {time_limit}s)")


def test_minimax_returns_valid_move():
    """Test that Minimax returns a valid move"""
    state = GameState()
    engine = MinimaxEngine(max_depth=2, time_limit=2.0)
    
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ Minimax returned valid move: {move}")


def test_minimax_finds_winning_move():
    """Test that Minimax finds an obvious winning move"""
    state = GameState()
    
    # Set up a winning position for X on global board
    # X has won (0,0) and (0,1), needs (0,2) to win
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]  # X won
    state.board[0][1] = ["X", "X", "X", "", "", "", "", "", ""]  # X won
    state.board[0][2][0] = "X"
    state.board[0][2][1] = "X"
    # Leave (0,2)[2] empty for winning move
    
    # Clear caches
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (0, 2)
    state.current_player = "X"
    
    engine = MinimaxEngine(max_depth=3, time_limit=2.0)
    move = engine.get_best_move(state)
    
    # Should pick the winning move
    assert move is not None
    assert (move.big_row, move.big_col) == (0, 2)
    
    print(f"✓ Minimax found winning move: {move}")


def test_hybrid_returns_valid_move():
    """Test that Hybrid engine returns a valid move"""
    state = GameState()
    engine = HybridEngine(time_limit=2.0)
    
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ Hybrid returned valid move: {move} (mode: {engine.mode_used})")


def test_ai_vs_random():
    """Test AI against random moves"""
    wins = 0
    losses = 0
    draws = 0
    games = 3
    
    for game_num in range(games):
        state = GameState()
        ai_player = "X"  # AI always plays X for consistency
        engine = MCTSEngine(time_limit=0.2)  # Fast for testing
        
        move_count = 0
        while not state.is_terminal() and move_count < 81:
            if state.current_player == ai_player:
                move = engine.get_best_move(state)
            else:
                moves = state.get_legal_moves()
                move = random.choice(moves)
            
            state.make_move(move)
            move_count += 1
        
        if state.winner == ai_player:
            wins += 1
        elif state.winner is not None:
            losses += 1
        else:
            draws += 1
    
    print(f"✓ AI vs Random ({games} games): {wins}W / {losses}L / {draws}D")
    assert wins >= losses, "AI should beat random at least as often as losing"


def test_competition_engine_returns_valid_move():
    """Test that Competition engine returns a valid move"""
    state = GameState()
    engine = CompetitionEngine(time_limit=1.0, aggression=1.2)
    
    move = engine.get_best_move(state)
    
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"✓ Competition engine returned valid move: {move}")


def test_competition_engine_time_limit():
    """Test that Competition engine respects time limit"""
    state = GameState()
    time_limit = 1.0
    engine = CompetitionEngine(time_limit=time_limit)
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    # Should complete within time limit + small margin
    assert elapsed < time_limit + 0.5
    
    print(f"✓ Competition engine completed in {elapsed:.2f}s (limit: {time_limit}s)")


def test_competition_engine_instant_win():
    """Test that Competition engine finds instant winning moves"""
    state = GameState()
    
    # Set up a winning position for X on global board
    # X has won (0,0) and (0,1), needs (0,2) to win
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]  # X won
    state.board[0][1] = ["X", "X", "X", "", "", "", "", "", ""]  # X won
    state.board[0][2][0] = "X"
    state.board[0][2][1] = "X"
    # Leave (0,2)[2] empty for winning move
    
    # Clear caches
    for br in range(3):
        for bc in range(3):
            state._small_board_cache[br][bc] = NOT_COMPUTED
    
    state.active_board = (0, 2)
    state.current_player = "X"
    
    engine = CompetitionEngine(time_limit=2.0)
    
    start = time.time()
    move = engine.get_best_move(state)
    elapsed = time.time() - start
    
    # Should find winning move instantly
    assert move is not None
    assert (move.big_row, move.big_col) == (0, 2)
    assert elapsed < 0.1, "Should find winning move instantly"
    
    print(f"✓ Competition engine found winning move instantly: {move} ({elapsed:.4f}s)")


def test_competition_engine_vs_random():
    """Test Competition engine against random moves"""
    wins = 0
    games = 5
    
    for game_num in range(games):
        state = GameState()
        ai_player = "X"
        engine = CompetitionEngine(time_limit=0.2, aggression=1.3)
        
        move_count = 0
        while not state.is_terminal() and move_count < 81:
            if state.current_player == ai_player:
                move = engine.get_best_move(state)
            else:
                moves = state.get_legal_moves()
                move = random.choice(moves)
            
            state.make_move(move)
            move_count += 1
        
        if state.winner == ai_player:
            wins += 1
    
    print(f"✓ Competition engine vs Random ({games} games): {wins}W")
    assert wins >= 4, "Competition engine should win at least 80% against random"


def run_all_tests():
    """Run all algorithm tests"""
    print("\n=== Running Algorithm Tests ===\n")
    
    test_mcts_returns_valid_move()
    test_mcts_single_move()
    test_mcts_time_limit()
    test_minimax_returns_valid_move()
    test_minimax_finds_winning_move()
    test_hybrid_returns_valid_move()
    test_ai_vs_random()
    
    # Competition engine tests
    test_competition_engine_returns_valid_move()
    test_competition_engine_time_limit()
    test_competition_engine_instant_win()
    test_competition_engine_vs_random()
    
    print("\n=== All Algorithm Tests Passed! ===\n")


if __name__ == "__main__":
    run_all_tests()
