"""
Game State Management for Ultimate Tic Tac Toe

This module provides efficient game state representation and manipulation.
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Union
import copy


# Sentinel object to distinguish "not computed" from "no winner" (None)
class _NotComputed:
    """Sentinel class to indicate cache entry has not been computed yet."""
    __slots__ = ()
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __repr__(self):
        return "<NOT_COMPUTED>"

NOT_COMPUTED = _NotComputed()


@dataclass
class Move:
    """Represents a single move in Ultimate Tic Tac Toe"""
    big_row: int    # Row of the small board (0-2)
    big_col: int    # Column of the small board (0-2)
    local_row: int  # Row within the small board (0-2)
    local_col: int  # Column within the small board (0-2)
    
    def to_tuple(self) -> Tuple[int, int, int, int]:
        """Convert to tuple format for server communication"""
        return (self.big_row, self.big_col, self.local_row, self.local_col)
    
    @classmethod
    def from_tuple(cls, t: Tuple[int, int, int, int]) -> 'Move':
        """Create Move from tuple"""
        return cls(t[0], t[1], t[2], t[3])
    
    def __repr__(self):
        return f"Move(board=({self.big_row},{self.big_col}), cell=({self.local_row},{self.local_col}))"
    
    def __eq__(self, other):
        if not isinstance(other, Move):
            return False
        return self.to_tuple() == other.to_tuple()
    
    def __hash__(self):
        return hash(self.to_tuple())


class GameState:
    """
    Efficient game state representation for Ultimate Tic Tac Toe
    
    The board is represented as a 3x3 grid of 3x3 boards.
    Each cell can be '', 'X', or 'O'.
    """
    
    # Win patterns for 3x3 board (indices)
    WIN_PATTERNS = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
        (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
        (0, 4, 8), (2, 4, 6)               # Diagonals
    ]
    
    def __init__(self):
        # 3x3 grid of 3x3 boards (81 cells total)
        self.board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
        
        # Current active board constraint (-1,-1 = free choice)
        self.active_board = (-1, -1)
        
        # Current player ('X' or 'O')
        self.current_player = "X"
        
        # Cache for small board winners (NOT_COMPUTED = not yet computed, None = no winner)
        self._small_board_cache: List[List[Union[str, None, _NotComputed]]] = [
            [NOT_COMPUTED for _ in range(3)] for _ in range(3)
        ]
        
        # Game winner (None if ongoing)
        self.winner = None
        
        # Move history
        self.move_history = []
    
    def copy(self) -> 'GameState':
        """Create a deep copy of the game state"""
        new_state = GameState()
        new_state.board = copy.deepcopy(self.board)
        new_state.active_board = self.active_board
        new_state.current_player = self.current_player
        new_state._small_board_cache = copy.deepcopy(self._small_board_cache)
        new_state.winner = self.winner
        new_state.move_history = self.move_history.copy()
        return new_state
    
    @classmethod
    def from_server_state(cls, server_state: dict) -> 'GameState':
        """Create GameState from server state dictionary"""
        state = cls()
        state.board = copy.deepcopy(server_state['board'])
        state.active_board = tuple(server_state['active_board'])
        state.current_player = server_state['current_player']
        state.winner = server_state.get('winner')
        
        # Rebuild cache
        for br in range(3):
            for bc in range(3):
                state._small_board_cache[br][bc] = state._check_small_win(br, bc)
        
        return state
    
    def to_dict(self) -> dict:
        """Convert to dictionary format for server communication"""
        return {
            'board': self.board,
            'active_board': self.active_board,
            'current_player': self.current_player,
            'winner': self.winner
        }
    
    def _check_small_win(self, br: int, bc: int) -> Optional[str]:
        """Check if a small board has been won"""
        small_board = self.board[br][bc]
        
        for pattern in self.WIN_PATTERNS:
            a, b, c = pattern
            if small_board[a] and small_board[a] == small_board[b] == small_board[c]:
                return small_board[a]
        
        return None
    
    def get_small_board_winner(self, br: int, bc: int) -> Optional[str]:
        """Get the winner of a small board (cached)"""
        cached = self._small_board_cache[br][bc]
        if cached is NOT_COMPUTED:
            cached = self._check_small_win(br, bc)
            self._small_board_cache[br][bc] = cached
        return cached
    
    def is_small_board_blocked(self, br: int, bc: int) -> bool:
        """Check if a small board is blocked (won or full)"""
        # Check if won
        if self.get_small_board_winner(br, bc) is not None:
            return True
        
        # Check if full
        return all(self.board[br][bc])
    
    def check_global_winner(self) -> Optional[str]:
        """Check if there's a global winner"""
        big_board = [None] * 9
        
        for i in range(9):
            br, bc = divmod(i, 3)
            big_board[i] = self.get_small_board_winner(br, bc)
        
        for pattern in self.WIN_PATTERNS:
            a, b, c = pattern
            if big_board[a] and big_board[a] == big_board[b] == big_board[c]:
                return big_board[a]
        
        return None
    
    def get_legal_moves(self) -> List[Move]:
        """Get all legal moves for the current player"""
        moves = []
        
        # Determine which boards to check
        if self.active_board == (-1, -1):
            boards_to_check = [(r, c) for r in range(3) for c in range(3)]
        else:
            boards_to_check = [self.active_board]
        
        for br, bc in boards_to_check:
            if self.is_small_board_blocked(br, bc):
                continue
            
            small_board = self.board[br][bc]
            for idx in range(9):
                if small_board[idx] == "":
                    lr, lc = divmod(idx, 3)
                    moves.append(Move(br, bc, lr, lc))
        
        # If active board is blocked and no moves found, player has free choice
        if not moves and self.active_board != (-1, -1):
            for br in range(3):
                for bc in range(3):
                    if self.is_small_board_blocked(br, bc):
                        continue
                    small_board = self.board[br][bc]
                    for idx in range(9):
                        if small_board[idx] == "":
                            lr, lc = divmod(idx, 3)
                            moves.append(Move(br, bc, lr, lc))
        
        return moves
    
    def is_valid_move(self, move: Move) -> bool:
        """Check if a move is valid"""
        br, bc, lr, lc = move.big_row, move.big_col, move.local_row, move.local_col
        
        # Check bounds
        if not (0 <= br < 3 and 0 <= bc < 3 and 0 <= lr < 3 and 0 <= lc < 3):
            return False
        
        # Check active board constraint
        if self.active_board != (-1, -1) and (br, bc) != self.active_board:
            # Unless active board is blocked
            if not self.is_small_board_blocked(*self.active_board):
                return False
        
        # Check if board is blocked
        if self.is_small_board_blocked(br, bc):
            return False
        
        # Check if cell is empty
        idx = lr * 3 + lc
        if self.board[br][bc][idx] != "":
            return False
        
        return True
    
    def make_move(self, move: Move) -> 'GameState':
        """
        Make a move and return self (modified state).
        
        Note: This modifies the current state and returns self.
        Use copy() first if you need to preserve the original.
        """
        if not self.is_valid_move(move):
            raise ValueError(f"Invalid move: {move}")
        
        br, bc, lr, lc = move.big_row, move.big_col, move.local_row, move.local_col
        idx = lr * 3 + lc
        
        # Place the mark
        self.board[br][bc][idx] = self.current_player
        
        # Invalidate cache for this small board
        self._small_board_cache[br][bc] = NOT_COMPUTED
        
        # Check for global winner
        self.winner = self.check_global_winner()
        
        # Determine next active board
        next_board = (lr, lc)
        if self.is_small_board_blocked(*next_board):
            self.active_board = (-1, -1)
        else:
            self.active_board = next_board
        
        # Switch player
        self.current_player = "O" if self.current_player == "X" else "X"
        
        # Record move
        self.move_history.append(move)
        
        return self
    
    def is_terminal(self) -> bool:
        """Check if the game is over"""
        if self.winner is not None:
            return True
        
        # Check if any moves are possible
        return len(self.get_legal_moves()) == 0
    
    def get_result(self, player: str) -> float:
        """
        Get the result of the game for a specific player
        
        Returns:
            1.0 for win
            0.0 for loss
            0.5 for draw
        """
        if self.winner == player:
            return 1.0
        elif self.winner is not None:
            return 0.0
        else:
            return 0.5  # Draw
    
    def count_moves(self) -> int:
        """Count total moves made"""
        return len(self.move_history)
    
    def __repr__(self):
        return f"GameState(player={self.current_player}, active={self.active_board}, winner={self.winner})"
