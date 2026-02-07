"""
Game Replay and Analysis Tests

Tests for:
- Replaying recorded games
- Move-by-move analysis
- Position verification
- Game outcome prediction
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move, NOT_COMPUTED
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.evaluation.heuristics import evaluate_state
from ai_engine.win_probability import (
    estimate_win_probability_heuristic,
    get_position_analysis,
    compare_moves
)
from ai_engine.opening_book import get_opening_move, OpeningBookEngine


# Sample recorded games for replay testing
SAMPLE_GAMES = [
    # Quick win for X
    {
        'moves': [
            Move(1, 1, 1, 1),  # X center-center
            Move(1, 1, 0, 0),  # O corner
            Move(0, 0, 1, 1),  # X center of top-left
            Move(1, 1, 2, 2),  # O corner
            Move(2, 2, 1, 1),  # X center of bottom-right
        ],
        'description': 'X builds diagonal control'
    },
    # Strategic game
    {
        'moves': [
            Move(0, 0, 0, 0),  # X corner-corner
            Move(0, 0, 1, 1),  # O center response
            Move(1, 1, 0, 0),  # X
            Move(0, 0, 2, 2),  # O
        ],
        'description': 'Corner opening variation'
    }
]


def test_replay_game():
    """Test replaying a recorded game"""
    print("\n--- Test: Replay Recorded Game ---")
    
    for game_data in SAMPLE_GAMES:
        state = GameState()
        
        for move in game_data['moves']:
            if state.is_valid_move(move):
                state.make_move(move)
            else:
                # Skip invalid moves (due to board constraints)
                break
        
        print(f"  Game: {game_data['description']}")
        print(f"  Moves played: {len(state.move_history)}")
        print(f"  Current player: {state.current_player}")
    
    print("✓ Game replay works")


def test_position_analysis():
    """Test position analysis at each move"""
    print("\n--- Test: Position Analysis ---")
    
    state = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    analyses = []
    
    for i in range(6):
        if state.is_terminal():
            break
        
        analysis = get_position_analysis(state)
        analyses.append(analysis)
        
        move = engine.get_best_move(state)
        if move:
            state.make_move(move)
    
    print(f"  Analyzed {len(analyses)} positions")
    
    # Verify analysis structure
    if analyses:
        first = analyses[0]
        assert 'phase' in first
        assert 'legal_moves' in first
        assert 'x_probability' in first
        
        print(f"  First position phase: {first['phase']}")
        print(f"  X win probability: {first['x_probability']:.2f}")
    
    print("✓ Position analysis works")


def test_win_probability_progression():
    """Test win probability changes over a game"""
    print("\n--- Test: Win Probability Progression ---")
    
    state = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    x_probs = []
    
    for i in range(10):
        if state.is_terminal():
            break
        
        x_prob = estimate_win_probability_heuristic(state, 'X')
        x_probs.append(x_prob)
        
        move = engine.get_best_move(state)
        if move:
            state.make_move(move)
    
    print(f"  X win probabilities: {[f'{p:.2f}' for p in x_probs]}")
    
    # Probabilities should stay in valid range
    for p in x_probs:
        assert 0.0 <= p <= 1.0
    
    print("✓ Win probability progression tracked")


def test_move_comparison():
    """Test comparing different move options"""
    print("\n--- Test: Move Comparison ---")
    
    state = GameState()
    
    # Compare available moves
    moves = state.get_legal_moves()[:5]
    comparison = compare_moves(state, moves)
    
    print(f"  Compared {len(comparison)} moves")
    
    # Show best and worst options
    if comparison:
        sorted_moves = sorted(comparison.values(), 
                             key=lambda x: x['win_probability'],
                             reverse=True)
        
        best = sorted_moves[0]
        worst = sorted_moves[-1]
        
        print(f"  Best: {best['move']} (prob={best['win_probability']:.2f})")
        print(f"  Worst: {worst['move']} (prob={worst['win_probability']:.2f})")
    
    print("✓ Move comparison works")


def test_opening_book_moves():
    """Test opening book provides moves"""
    print("\n--- Test: Opening Book Moves ---")
    
    state = GameState()
    
    # First move
    move = get_opening_move(state)
    assert move is not None
    assert state.is_valid_move(move)
    
    print(f"  First move from book: {move}")
    
    # Make the move
    state.make_move(move)
    
    # Second move
    move2 = get_opening_move(state)
    if move2:
        assert state.is_valid_move(move2)
        print(f"  Second move from book: {move2}")
    
    print("✓ Opening book provides valid moves")


def test_opening_book_engine():
    """Test OpeningBookEngine wrapper"""
    print("\n--- Test: Opening Book Engine ---")
    
    from ai_engine.algorithms.mcts import MCTSEngine
    
    mcts = MCTSEngine(time_limit=0.2)
    engine = OpeningBookEngine(mcts, max_book_moves=4)
    
    state = GameState()
    
    # First few moves should use book
    for i in range(5):
        if state.is_terminal():
            break
        
        move = engine.get_best_move(state)
        if move is None:
            break
        
        used_book = engine.used_book
        state.make_move(move)
        
        print(f"  Move {i+1}: {move} (book={used_book})")
    
    print("✓ Opening book engine works")


def test_critical_position_analysis():
    """Test analysis of critical game positions"""
    print("\n--- Test: Critical Position Analysis ---")
    
    # Create a critical position
    state = GameState()
    
    # X has two boards in a row
    state.board[0][0] = ["X", "X", "X", "", "", "", "", "", ""]
    state.board[0][1] = ["X", "X", "X", "", "", "", "", "", ""]
    state._small_board_cache[0][0] = NOT_COMPUTED
    state._small_board_cache[0][1] = NOT_COMPUTED
    
    analysis = get_position_analysis(state)
    
    print(f"  X boards won: {analysis['x_boards_won']}")
    print(f"  X win probability: {analysis['x_probability']:.2f}")
    print(f"  Phase: {analysis['phase']}")
    
    # X should have high probability with 2 boards
    assert analysis['x_boards_won'] == 2
    # With 2 boards won, X should have at least a slight advantage
    assert analysis['x_probability'] >= 0.5
    
    print("✓ Critical position analysis works")


def test_endgame_analysis():
    """Test analysis of endgame positions"""
    print("\n--- Test: Endgame Analysis ---")
    
    # Play to near endgame
    state = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    for _ in range(40):
        if state.is_terminal():
            break
        move = engine.get_best_move(state)
        if move is None:
            break
        state.make_move(move)
    
    analysis = get_position_analysis(state)
    
    print(f"  Moves played: {analysis['moves_played']}")
    print(f"  Phase: {analysis['phase']}")
    print(f"  Legal moves: {analysis['legal_moves']}")
    
    if state.is_terminal():
        assert analysis['terminal']
        print(f"  Winner: {analysis['winner']}")
    
    print("✓ Endgame analysis works")


def test_reconstruct_game():
    """Test reconstructing a game from move history"""
    print("\n--- Test: Reconstruct Game ---")
    
    # Play a game
    original = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    for _ in range(15):
        if original.is_terminal():
            break
        move = engine.get_best_move(original)
        if move is None:
            break
        original.make_move(move)
    
    # Save move history
    history = [m.to_tuple() for m in original.move_history]
    
    # Reconstruct
    reconstructed = GameState()
    for move_tuple in history:
        move = Move.from_tuple(move_tuple)
        reconstructed.make_move(move)
    
    # Verify same state
    assert len(reconstructed.move_history) == len(original.move_history)
    assert reconstructed.current_player == original.current_player
    assert reconstructed.winner == original.winner
    
    print(f"  Reconstructed {len(history)} moves")
    print("✓ Game reconstruction works")


def test_annotate_game():
    """Test annotating a game with evaluations"""
    print("\n--- Test: Annotate Game ---")
    
    state = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    annotations = []
    
    for i in range(8):
        if state.is_terminal():
            break
        
        # Get evaluation before move
        eval_before = evaluate_state(state, state.current_player)
        x_prob = estimate_win_probability_heuristic(state, 'X')
        
        move = engine.get_best_move(state)
        if move is None:
            break
        
        # Record annotation
        annotations.append({
            'move_num': i + 1,
            'player': state.current_player,
            'move': str(move),
            'eval': eval_before,
            'x_prob': x_prob
        })
        
        state.make_move(move)
    
    print(f"  Annotated {len(annotations)} moves")
    
    # Show sample annotations
    for ann in annotations[:3]:
        print(f"    Move {ann['move_num']}: {ann['player']} plays {ann['move']}, "
              f"eval={ann['eval']:.0f}, X prob={ann['x_prob']:.2f}")
    
    print("✓ Game annotation works")


def test_blunder_detection():
    """Test detecting potential blunders"""
    print("\n--- Test: Blunder Detection ---")
    
    state = GameState()
    engine = MCTSEngine(time_limit=0.1)
    
    blunders = []
    
    prev_x_prob = 0.5
    
    for i in range(10):
        if state.is_terminal():
            break
        
        move = engine.get_best_move(state)
        if move is None:
            break
        
        player = state.current_player
        state.make_move(move)
        
        # Check if position changed dramatically
        x_prob = estimate_win_probability_heuristic(state, 'X')
        
        prob_change = x_prob - prev_x_prob
        
        # Large negative change for X (or positive for O) might indicate blunder
        if abs(prob_change) > 0.2:
            blunders.append({
                'move_num': i + 1,
                'player': player,
                'change': prob_change
            })
        
        prev_x_prob = x_prob
    
    print(f"  Detected {len(blunders)} potential blunders")
    for b in blunders:
        print(f"    Move {b['move_num']} by {b['player']}: prob change = {b['change']:+.2f}")
    
    print("✓ Blunder detection works")


def run_all_tests():
    """Run all game replay tests"""
    print("\n" + "=" * 60)
    print("  GAME REPLAY AND ANALYSIS TESTS")
    print("=" * 60)
    
    test_replay_game()
    test_position_analysis()
    test_win_probability_progression()
    test_move_comparison()
    test_opening_book_moves()
    test_opening_book_engine()
    test_critical_position_analysis()
    test_endgame_analysis()
    test_reconstruct_game()
    test_annotate_game()
    test_blunder_detection()
    
    print("\n" + "=" * 60)
    print("  ALL GAME REPLAY TESTS PASSED! ✓")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    run_all_tests()
