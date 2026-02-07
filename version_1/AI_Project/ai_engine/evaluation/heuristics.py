"""
Heuristic Evaluation Functions for Ultimate Tic Tac Toe

This module provides board evaluation functions for use in Minimax 
and other search algorithms.

⚠️ IMPORTANT NOTE (from Wikipedia):
"Despite having relatively simple rules, ultimate tic-tac-toe LACKS 
any simple heuristic evaluation function. Elementary evaluation functions 
largely overlook positional advantage that is much harder to quantify."

This is why MCTS (which doesn't need heuristics) is preferred for this game.
These heuristics are provided for:
1. Minimax fallback in endgame positions
2. Move ordering optimization
3. Quick position assessment
"""

from typing import List, Optional
from ..utils.game_state import GameState


# Win patterns for 3x3 board
WIN_PATTERNS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
    (0, 4, 8), (2, 4, 6)               # Diagonals
]

# Position weights for small boards (center is most valuable)
POSITION_WEIGHTS = [
    [1.2, 1.0, 1.2],
    [1.0, 1.5, 1.0],
    [1.2, 1.0, 1.2]
]

# Scoring constants
SCORES = {
    'global_win': 100000,
    'small_board_win': 500,
    'global_two_in_row': 200,
    'small_two_in_row': 30,
    'center_cell': 15,
    'corner_cell': 10,
    'edge_cell': 5,
    'mobility_bonus': 2,  # Per available move
}


def evaluate_state(state: GameState, player: str) -> float:
    """
    Comprehensive evaluation of the game state for a specific player.
    
    Args:
        state: Current game state
        player: The player to evaluate for ('X' or 'O')
    
    Returns:
        Evaluation score (positive = good for player, negative = bad)
    """
    opponent = 'O' if player == 'X' else 'X'
    
    # Check for terminal states
    if state.winner == player:
        return SCORES['global_win']
    elif state.winner == opponent:
        return -SCORES['global_win']
    
    score = 0.0
    
    # Evaluate each small board
    for br in range(3):
        for bc in range(3):
            weight = POSITION_WEIGHTS[br][bc]
            small_score = evaluate_small_board(state.board[br][bc], player, opponent)
            score += small_score * weight
    
    # Evaluate global board position
    score += evaluate_global_position(state, player, opponent)
    
    # Mobility bonus
    if state.current_player == player:
        score += len(state.get_legal_moves()) * SCORES['mobility_bonus']
    
    return score


def evaluate_small_board(small_board: List[str], player: str, opponent: str) -> float:
    """
    Evaluate a single 3x3 board.
    
    Args:
        small_board: List of 9 cells
        player: The player to evaluate for
        opponent: The opponent player
    
    Returns:
        Evaluation score for this small board
    """
    score = 0.0
    
    # Check for win
    winner = check_small_winner(small_board)
    if winner == player:
        return SCORES['small_board_win']
    elif winner == opponent:
        return -SCORES['small_board_win']
    
    # Evaluate each line
    for pattern in WIN_PATTERNS:
        line = [small_board[i] for i in pattern]
        score += evaluate_line(line, player, opponent)
    
    # Position bonuses
    score += evaluate_cell_positions(small_board, player, opponent)
    
    return score


def check_small_winner(small_board: List[str]) -> Optional[str]:
    """Check if a small board has been won"""
    for pattern in WIN_PATTERNS:
        a, b, c = pattern
        if small_board[a] and small_board[a] == small_board[b] == small_board[c]:
            return small_board[a]
    return None


def evaluate_line(line: List[str], player: str, opponent: str) -> float:
    """
    Evaluate a single line (row, column, or diagonal).
    
    Args:
        line: List of 3 cells
        player: The player to evaluate for
        opponent: The opponent player
    
    Returns:
        Score for this line
    """
    player_count = line.count(player)
    opponent_count = line.count(opponent)
    empty_count = line.count('')
    
    # Line is blocked (both players have marks)
    if player_count > 0 and opponent_count > 0:
        return 0.0
    
    # Player's line
    if player_count == 2 and empty_count == 1:
        return SCORES['small_two_in_row']
    elif player_count == 1 and empty_count == 2:
        return SCORES['small_two_in_row'] / 3
    
    # Opponent's line (negative)
    if opponent_count == 2 and empty_count == 1:
        return -SCORES['small_two_in_row']
    elif opponent_count == 1 and empty_count == 2:
        return -SCORES['small_two_in_row'] / 3
    
    return 0.0


def evaluate_cell_positions(small_board: List[str], player: str, opponent: str) -> float:
    """
    Evaluate cell positions within a small board.
    Center is most valuable, then corners, then edges.
    """
    score = 0.0
    
    # Cell position values: center=4, corners=0,2,6,8, edges=1,3,5,7
    cell_values = {
        4: SCORES['center_cell'],  # Center
        0: SCORES['corner_cell'],  # Corners
        2: SCORES['corner_cell'],
        6: SCORES['corner_cell'],
        8: SCORES['corner_cell'],
        1: SCORES['edge_cell'],    # Edges
        3: SCORES['edge_cell'],
        5: SCORES['edge_cell'],
        7: SCORES['edge_cell'],
    }
    
    for idx, value in cell_values.items():
        if small_board[idx] == player:
            score += value
        elif small_board[idx] == opponent:
            score -= value
    
    return score


def evaluate_global_position(state: GameState, player: str, opponent: str) -> float:
    """
    Evaluate the global board position.
    
    Looks at:
    - Two-in-a-row patterns on the global board
    - Potential winning paths
    """
    score = 0.0
    
    # Get big board status
    big_board = []
    for i in range(9):
        br, bc = divmod(i, 3)
        winner = state.get_small_board_winner(br, bc)
        big_board.append(winner)
    
    # Evaluate global lines
    for pattern in WIN_PATTERNS:
        a, b, c = pattern
        line = [big_board[a], big_board[b], big_board[c]]
        
        player_count = line.count(player)
        opponent_count = line.count(opponent)
        none_count = line.count(None)
        
        # Two of ours + one empty = strong threat
        if player_count == 2 and none_count == 1:
            score += SCORES['global_two_in_row']
        elif player_count == 1 and none_count == 2:
            score += SCORES['global_two_in_row'] / 4
        
        # Opponent threats
        if opponent_count == 2 and none_count == 1:
            score -= SCORES['global_two_in_row']
        elif opponent_count == 1 and none_count == 2:
            score -= SCORES['global_two_in_row'] / 4
    
    return score


def quick_evaluate(state: GameState, player: str) -> float:
    """
    Quick evaluation for move ordering.
    Less accurate but faster than full evaluate_state.
    """
    opponent = 'O' if player == 'X' else 'X'
    score = 0.0
    
    # Just count board wins
    for br in range(3):
        for bc in range(3):
            winner = state.get_small_board_winner(br, bc)
            weight = POSITION_WEIGHTS[br][bc]
            if winner == player:
                score += 100 * weight
            elif winner == opponent:
                score -= 100 * weight
    
    return score
