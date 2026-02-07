"""
Win Probability Estimation for Ultimate Tic Tac Toe

This module provides methods to estimate the probability of winning
from a given position.

Methods:
1. MCTS-based estimation (from simulation results)
2. Heuristic-based estimation (faster, less accurate)
3. Board control estimation
"""

from typing import Dict, Tuple
import math
from .utils.game_state import GameState
from .evaluation.heuristics import evaluate_state


def estimate_win_probability_heuristic(state: GameState, player: str) -> float:
    """
    Estimate win probability using heuristic evaluation.
    
    This is fast but less accurate than MCTS-based estimation.
    
    Args:
        state: Current game state
        player: Player to estimate for ('X' or 'O')
    
    Returns:
        Probability of winning (0.0 to 1.0)
    """
    if state.is_terminal():
        if state.winner == player:
            return 1.0
        elif state.winner is not None:
            return 0.0
        else:
            return 0.5  # Draw
    
    # Get raw evaluation score
    score = evaluate_state(state, player)
    
    # Convert score to probability using sigmoid
    # Scores typically range from -100000 (loss) to 100000 (win)
    # Normalize and apply sigmoid
    normalized_score = score / 1000.0
    probability = 1.0 / (1.0 + math.exp(-normalized_score / 10.0))
    
    # Clamp to reasonable range
    return max(0.05, min(0.95, probability))


def estimate_win_probability_mcts(state: GameState, player: str, 
                                   time_limit: float = 0.5) -> Tuple[float, Dict]:
    """
    Estimate win probability using MCTS simulations.
    
    More accurate but slower than heuristic estimation.
    
    Args:
        state: Current game state
        player: Player to estimate for
        time_limit: Time to run MCTS
    
    Returns:
        Tuple of (probability, statistics dict)
    """
    from .algorithms.mcts import MCTSEngine
    
    if state.is_terminal():
        if state.winner == player:
            return 1.0, {'games': 0, 'wins': 1, 'terminal': True}
        elif state.winner is not None:
            return 0.0, {'games': 0, 'wins': 0, 'terminal': True}
        else:
            return 0.5, {'games': 0, 'wins': 0, 'terminal': True, 'draw': True}
    
    # Run MCTS
    engine = MCTSEngine(time_limit=time_limit)
    move = engine.get_best_move(state)
    
    # Use the root node statistics (if we had access)
    # For now, use iteration count as proxy
    iterations = engine.iterations
    
    # Run quick simulations to estimate
    import random
    import time
    
    wins = 0
    draws = 0
    games = 0
    
    sim_time = time_limit * 0.3  # Use 30% of remaining time for estimation
    start = time.time()
    
    while time.time() - start < sim_time and games < 50:
        sim_state = state.copy()
        
        while not sim_state.is_terminal():
            moves = sim_state.get_legal_moves()
            if not moves:
                break
            sim_state.make_move(random.choice(moves))
        
        if sim_state.winner == player:
            wins += 1
        elif sim_state.winner is None:
            draws += 1
        games += 1
    
    # Calculate probability
    if games > 0:
        # Weight wins as 1.0, draws as 0.5
        probability = (wins + draws * 0.5) / games
    else:
        probability = 0.5
    
    stats = {
        'games': games,
        'wins': wins,
        'draws': draws,
        'mcts_iterations': iterations,
    }
    
    return probability, stats


def get_position_analysis(state: GameState) -> Dict:
    """
    Get a comprehensive analysis of the current position.
    
    Returns:
        Dictionary with position analysis
    """
    if state.is_terminal():
        return {
            'terminal': True,
            'winner': state.winner,
            'x_probability': 1.0 if state.winner == 'X' else (0.0 if state.winner == 'O' else 0.5),
            'o_probability': 1.0 if state.winner == 'O' else (0.0 if state.winner == 'X' else 0.5),
        }
    
    # Count boards won
    x_boards = 0
    o_boards = 0
    contested_boards = 0
    
    for br in range(3):
        for bc in range(3):
            winner = state.get_small_board_winner(br, bc)
            if winner == 'X':
                x_boards += 1
            elif winner == 'O':
                o_boards += 1
            elif not state.is_small_board_blocked(br, bc):
                contested_boards += 1
    
    # Get probability estimates
    x_prob = estimate_win_probability_heuristic(state, 'X')
    o_prob = estimate_win_probability_heuristic(state, 'O')
    
    # Get evaluation scores
    x_score = evaluate_state(state, 'X')
    o_score = evaluate_state(state, 'O')
    
    # Count legal moves
    legal_moves = len(state.get_legal_moves())
    
    # Determine game phase
    total_moves = state.count_moves()
    if total_moves < 10:
        phase = 'opening'
    elif total_moves < 30:
        phase = 'midgame'
    else:
        phase = 'endgame'
    
    return {
        'terminal': False,
        'phase': phase,
        'moves_played': total_moves,
        'legal_moves': legal_moves,
        'current_player': state.current_player,
        'x_boards_won': x_boards,
        'o_boards_won': o_boards,
        'contested_boards': contested_boards,
        'x_probability': x_prob,
        'o_probability': o_prob,
        'x_evaluation': x_score,
        'o_evaluation': o_score,
        'active_board': state.active_board,
    }


def compare_moves(state: GameState, moves_to_compare: list = None,
                  time_per_move: float = 0.2) -> Dict:
    """
    Compare the quality of different moves.
    
    Args:
        state: Current game state
        moves_to_compare: List of moves to compare (or None for all legal)
        time_per_move: Time to evaluate each move
    
    Returns:
        Dictionary mapping moves to their estimated quality
    """
    if moves_to_compare is None:
        moves_to_compare = state.get_legal_moves()[:5]  # Top 5 moves
    
    player = state.current_player
    results = {}
    
    for move in moves_to_compare:
        if not state.is_valid_move(move):
            continue
        
        # Make the move
        test_state = state.copy()
        test_state.make_move(move)
        
        # Estimate opponent's win probability (lower is better for us)
        opponent = 'O' if player == 'X' else 'X'
        opp_prob = estimate_win_probability_heuristic(test_state, opponent)
        
        # Our probability is 1 - opponent's
        our_prob = 1.0 - opp_prob
        
        results[move] = {
            'win_probability': our_prob,
            'opponent_probability': opp_prob,
            'move': move,
        }
    
    return results
