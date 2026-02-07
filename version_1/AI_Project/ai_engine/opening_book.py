"""
Opening Book for Ultimate Tic Tac Toe

This module provides pre-computed strong opening moves to save
computation time in the early game and ensure quality play.

Based on strategic analysis:
- Center board (1,1) is the most valuable
- Center cell (1,1) provides maximum flexibility
- Corner boards offer multiple winning paths
- Diagonal control is important
"""

from typing import Optional, List, Tuple, Dict
from .utils.game_state import GameState, Move


# Opening moves ranked by quality
# Format: {(active_board, board_state_signature): [(priority, move), ...]}
# Higher priority = better move

OPENING_BOOK: Dict[Tuple, List[Move]] = {}


def get_signature(state: GameState) -> Optional[str]:
    """
    Get a signature for the current board state for opening book lookup.
    Returns None if position is too complex for opening book.
    """
    move_count = state.count_moves()
    
    # Only use opening book for first 4 moves
    if move_count > 4:
        return None
    
    # Create a simple signature based on the center board state
    center_board = tuple(state.board[1][1])
    active = state.active_board
    player = state.current_player
    
    return (move_count, active, center_board, player)


# First move (move 0) - X to play, any board
FIRST_MOVE_RESPONSES = [
    # Best opening: center of center board
    Move(1, 1, 1, 1),
    # Alternative: corner of center board
    Move(1, 1, 0, 0),
    Move(1, 1, 2, 2),
    Move(1, 1, 0, 2),
    Move(1, 1, 2, 0),
]


# Response to center-center opening (O's response, must play in (1,1))
CENTER_CENTER_RESPONSES = [
    # Corners are strong responses
    Move(1, 1, 0, 0),
    Move(1, 1, 2, 2),
    Move(1, 1, 0, 2),
    Move(1, 1, 2, 0),
    # Edge is also acceptable
    Move(1, 1, 0, 1),
    Move(1, 1, 1, 0),
    Move(1, 1, 1, 2),
    Move(1, 1, 2, 1),
]


def get_opening_move(state: GameState) -> Optional[Move]:
    """
    Get an opening book move if available.
    
    Args:
        state: Current game state
    
    Returns:
        A strong opening move, or None if not in opening book
    """
    move_count = state.count_moves()
    
    if move_count > 4:
        return None
    
    legal_moves = state.get_legal_moves()
    if not legal_moves:
        return None
    
    # First move - X plays
    if move_count == 0:
        for move in FIRST_MOVE_RESPONSES:
            if move in legal_moves:
                return move
        # Fallback: center cell in available board
        for move in legal_moves:
            if (move.local_row, move.local_col) == (1, 1):
                return move
    
    # Second move - O's response to X's first move
    elif move_count == 1:
        # If forced to center board
        if state.active_board == (1, 1):
            # X played center-center
            if state.board[1][1][4] == "X":
                for move in CENTER_CENTER_RESPONSES:
                    if move in legal_moves:
                        return move
            else:
                # X played elsewhere in center board, take center if available
                center_move = Move(1, 1, 1, 1)
                if center_move in legal_moves:
                    return center_move
                # Otherwise take a corner
                for move in CENTER_CENTER_RESPONSES:
                    if move in legal_moves:
                        return move
        else:
            # Forced to non-center board, take center of that board
            br, bc = state.active_board
            center_move = Move(br, bc, 1, 1)
            if center_move in legal_moves:
                return center_move
    
    # Third and fourth moves - prioritize strategic positions
    elif move_count in [2, 3, 4]:
        # Priority order: center cell > corner > edge
        priority_cells = [
            (1, 1),  # Center
            (0, 0), (0, 2), (2, 0), (2, 2),  # Corners
            (0, 1), (1, 0), (1, 2), (2, 1),  # Edges
        ]
        
        for lr, lc in priority_cells:
            for move in legal_moves:
                if (move.local_row, move.local_col) == (lr, lc):
                    return move
    
    return None


class OpeningBookEngine:
    """
    Engine that uses opening book for early game, then falls back to MCTS.
    """
    
    def __init__(self, fallback_engine, max_book_moves: int = 4):
        """
        Initialize with a fallback engine.
        
        Args:
            fallback_engine: Engine to use after opening book
            max_book_moves: Maximum moves to use opening book
        """
        self.fallback_engine = fallback_engine
        self.max_book_moves = max_book_moves
        self.used_book = False
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """Get best move using opening book or fallback engine."""
        # Try opening book first
        if state.count_moves() <= self.max_book_moves:
            book_move = get_opening_move(state)
            if book_move:
                self.used_book = True
                return book_move
        
        # Fall back to main engine
        self.used_book = False
        return self.fallback_engine.get_best_move(state)
    
    def get_stats(self) -> dict:
        """Get engine statistics."""
        stats = self.fallback_engine.get_stats()
        stats['used_opening_book'] = self.used_book
        return stats
