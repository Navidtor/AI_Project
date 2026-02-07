"""
Minimax with Alpha-Beta Pruning

⚠️ WARNING (from Wikipedia research):
"Minimax has difficulty with this game due to the lack of a simple 
heuristic evaluation function."

Consider using MCTS instead for competitive play.
This implementation is provided for:
- Learning purposes
- Hybrid approaches (MCTS + Minimax endgame)
- Comparison and testing
"""

import time
from typing import Optional, Tuple
from ..utils.game_state import GameState, Move
from ..utils.move_generator import order_moves
from ..evaluation.heuristics import evaluate_state


class MinimaxEngine:
    """
    Minimax search with Alpha-Beta pruning and iterative deepening.
    
    Features:
    - Alpha-beta pruning for efficiency
    - Iterative deepening for time management
    - Move ordering for better pruning
    - Configurable depth and time limits
    """
    
    def __init__(self, max_depth: int = 6, time_limit: float = 5.0):
        """
        Initialize the Minimax engine.
        
        Args:
            max_depth: Maximum search depth
            time_limit: Time limit in seconds per move (default: 5s)
        """
        self.max_depth = max_depth
        self.time_limit = time_limit
        self.nodes_searched = 0
        self.start_time = 0
        self.my_symbol = None
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using iterative deepening minimax.
        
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
        
        self.my_symbol = state.current_player
        self.start_time = time.time()
        self.nodes_searched = 0
        
        best_move = moves[0]
        
        # Iterative deepening
        for depth in range(1, self.max_depth + 1):
            if self._time_exceeded():
                break
            
            try:
                move, score = self._search_root(state, depth)
                if move is not None:
                    best_move = move
                    
                # Early exit if we found a winning move
                if score >= 50000:
                    break
                    
            except TimeoutError:
                break
        
        return best_move
    
    def _time_exceeded(self) -> bool:
        """Check if time limit is exceeded"""
        return time.time() - self.start_time > self.time_limit * 0.9
    
    def _search_root(self, state: GameState, depth: int) -> Tuple[Optional[Move], float]:
        """
        Search from root with move ordering.
        """
        moves = state.get_legal_moves()
        ordered_moves = order_moves(moves, state, self.my_symbol)
        
        best_move = None
        best_score = float('-inf')
        alpha = float('-inf')
        beta = float('inf')
        
        for move in ordered_moves:
            if self._time_exceeded():
                raise TimeoutError()
            
            new_state = state.copy()
            new_state.make_move(move)
            
            score = -self._minimax(new_state, depth - 1, -beta, -alpha, False)
            
            if score > best_score:
                best_score = score
                best_move = move
            
            alpha = max(alpha, score)
        
        return best_move, best_score
    
    def _minimax(self, state: GameState, depth: int, alpha: float, beta: float, 
                 maximizing: bool) -> float:
        """
        Minimax with alpha-beta pruning (negamax variant).
        
        Args:
            state: Current game state
            depth: Remaining search depth
            alpha: Alpha value for pruning
            beta: Beta value for pruning
            maximizing: True if maximizing player
        
        Returns:
            Evaluation score
        """
        self.nodes_searched += 1
        
        # Time check
        if self.nodes_searched % 1000 == 0 and self._time_exceeded():
            raise TimeoutError()
        
        # Terminal check
        if state.is_terminal():
            if state.winner == self.my_symbol:
                return 100000 - state.count_moves()  # Prefer faster wins
            elif state.winner is not None:
                return -100000 + state.count_moves()  # Delay losses
            else:
                return 0  # Draw
        
        # Depth limit
        if depth <= 0:
            score = evaluate_state(state, self.my_symbol)
            return score if maximizing else -score
        
        moves = state.get_legal_moves()
        if not moves:
            return 0
        
        # Move ordering
        ordered_moves = order_moves(moves, state, 
                                    self.my_symbol if maximizing else 
                                    ('O' if self.my_symbol == 'X' else 'X'))
        
        best_score = float('-inf')
        
        for move in ordered_moves:
            new_state = state.copy()
            new_state.make_move(move)
            
            score = -self._minimax(new_state, depth - 1, -beta, -alpha, not maximizing)
            best_score = max(best_score, score)
            alpha = max(alpha, score)
            
            if alpha >= beta:
                break  # Pruning
        
        return best_score
    
    def get_stats(self) -> dict:
        """Get search statistics"""
        return {
            'nodes_searched': self.nodes_searched,
            'max_depth': self.max_depth,
            'time_limit': self.time_limit
        }
