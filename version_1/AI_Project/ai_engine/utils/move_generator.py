"""
Move Generator Utilities

Helper functions for move generation and validation.
"""

from typing import List, Tuple
from .game_state import GameState, Move


def get_legal_moves(state: GameState) -> List[Move]:
    """Get all legal moves for the current state"""
    return state.get_legal_moves()


def is_valid_move(state: GameState, move: Move) -> bool:
    """Check if a move is valid for the current state"""
    return state.is_valid_move(move)


def order_moves(moves: List[Move], state: GameState, player: str) -> List[Move]:
    """
    Order moves for better alpha-beta pruning.
    Better moves first = more pruning = faster search.
    
    Priority:
    1. Winning moves (wins a small board)
    2. Center cells
    3. Corner cells
    4. Edge cells
    5. Avoid sending opponent to good positions
    """
    opponent = 'O' if player == 'X' else 'X'
    
    def move_priority(move: Move) -> float:
        score = 0.0
        br, bc, lr, lc = move.big_row, move.big_col, move.local_row, move.local_col
        idx = lr * 3 + lc
        
        # Check if this move wins a small board
        test_board = state.board[br][bc][:]
        test_board[idx] = player
        if _check_line_win(test_board, player):
            score += 1000
        
        # Center cells are valuable
        if (lr, lc) == (1, 1):
            score += 50
        # Corners are next
        elif (lr, lc) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
            score += 30
        
        # Center and corner boards are more valuable
        if (br, bc) == (1, 1):
            score += 20
        elif (br, bc) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
            score += 10
        
        # Penalize sending opponent to center board (unless blocked)
        next_board = (lr, lc)
        if not state.is_small_board_blocked(*next_board):
            if next_board == (1, 1):
                score -= 15
        
        return score
    
    return sorted(moves, key=move_priority, reverse=True)


def _check_line_win(board: List[str], player: str) -> bool:
    """Check if player has won a small board"""
    patterns = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, b, c in patterns:
        if board[a] == board[b] == board[c] == player:
            return True
    return False


def get_strategic_moves(state: GameState) -> List[Move]:
    """
    Get moves sorted by strategic importance.
    Useful for reducing search space.
    """
    moves = state.get_legal_moves()
    return order_moves(moves, state, state.current_player)
