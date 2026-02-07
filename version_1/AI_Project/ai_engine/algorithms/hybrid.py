"""
Hybrid AI: MCTS + Minimax

This combines the strengths of both approaches:
- MCTS for mid-game exploration (no heuristic needed)
- Minimax for tactical endgame play

Recommended for competitive play.
"""

import time
from typing import Optional
from ..utils.game_state import GameState, Move
from .mcts import MCTSEngine
from .minimax import MinimaxEngine


class HybridEngine:
    """
    Hybrid AI engine combining MCTS and Minimax.
    
    Strategy:
    - Use MCTS for most of the game (better exploration)
    - Switch to Minimax in endgame (more tactical precision)
    - Use Minimax for forced wins/losses detection
    """
    
    def __init__(self, time_limit: float = 5.0, 
                 endgame_threshold: int = 20,
                 mcts_exploration: float = 1.414):
        """
        Initialize the hybrid engine.
        
        Args:
            time_limit: Total time limit per move (default: 5s)
            endgame_threshold: Switch to Minimax when <= this many empty cells
            mcts_exploration: MCTS exploration constant
        """
        self.time_limit = time_limit
        self.endgame_threshold = endgame_threshold
        
        # MCTS gets most of the time
        self.mcts = MCTSEngine(
            time_limit=time_limit * 0.85,
            exploration_weight=mcts_exploration,
            use_smart_simulation=True
        )
        
        # Minimax for endgame
        self.minimax = MinimaxEngine(
            max_depth=8,
            time_limit=time_limit * 0.9
        )
        
        self.mode_used = None
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using the hybrid approach.
        
        Args:
            state: Current game state
        
        Returns:
            The best move found
        """
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        if len(moves) == 1:
            return moves[0]
        
        # Count empty cells to determine game phase
        empty_cells = self._count_empty_cells(state)
        
        # Endgame: Use Minimax for tactical precision
        if empty_cells <= self.endgame_threshold:
            self.mode_used = "minimax"
            return self.minimax.get_best_move(state)
        
        # Mid-game: Use MCTS
        self.mode_used = "mcts"
        return self.mcts.get_best_move(state)
    
    def _count_empty_cells(self, state: GameState) -> int:
        """Count total empty cells on the board"""
        count = 0
        for br in range(3):
            for bc in range(3):
                if not state.is_small_board_blocked(br, bc):
                    for cell in state.board[br][bc]:
                        if cell == "":
                            count += 1
        return count
    
    def get_stats(self) -> dict:
        """Get search statistics"""
        stats = {
            'mode_used': self.mode_used,
            'time_limit': self.time_limit,
            'endgame_threshold': self.endgame_threshold
        }
        
        if self.mode_used == "mcts":
            mcts_stats = self.mcts.get_stats()
            stats['mcts'] = mcts_stats
            stats['iterations'] = mcts_stats.get('iterations', 0)
        elif self.mode_used == "minimax":
            minimax_stats = self.minimax.get_stats()
            stats['minimax'] = minimax_stats
            stats['nodes_searched'] = minimax_stats.get('nodes_searched', 0)
        
        return stats


class AdaptiveEngine:
    """
    Adaptive AI that adjusts strategy based on game situation.
    
    Features:
    - Opening book for first few moves
    - MCTS for exploration
    - Minimax for tactical sequences
    - Dynamic time allocation
    """
    
    # Opening moves (center board, center cell is strongest)
    OPENING_BOOK = [
        Move(1, 1, 1, 1),  # Center of center board
        Move(0, 0, 1, 1),  # Center of corner boards
        Move(0, 2, 1, 1),
        Move(2, 0, 1, 1),
        Move(2, 2, 1, 1),
    ]
    
    def __init__(self, time_limit: float = 5.0):
        """
        Initialize the adaptive engine.
        
        Args:
            time_limit: Time limit per move (default: 5s)
        """
        self.time_limit = time_limit
        self.hybrid = HybridEngine(time_limit=time_limit)
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using adaptive strategy.
        """
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        if len(moves) == 1:
            return moves[0]
        
        # First move: Use opening book
        if state.count_moves() == 0:
            for opening_move in self.OPENING_BOOK:
                if opening_move in moves:
                    return opening_move
        
        # Use hybrid for the rest
        return self.hybrid.get_best_move(state)
    
    def get_stats(self) -> dict:
        """Get search statistics"""
        return self.hybrid.get_stats()
