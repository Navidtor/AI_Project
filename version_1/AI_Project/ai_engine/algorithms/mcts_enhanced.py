"""
Enhanced Monte Carlo Tree Search (MCTS) Algorithm

This module implements an enhanced MCTS with several improvements:
1. Progressive bias - use heuristics to guide early exploration
2. RAVE (Rapid Action Value Estimation) - faster convergence
3. Better simulation policies
4. Transposition table (optional)
5. Time management improvements
"""

import math
import random
import time
from typing import Optional, List, Dict, Tuple
from collections import defaultdict
from ..utils.game_state import GameState, Move
from ..evaluation.heuristics import quick_evaluate


class EnhancedMCTSNode:
    """
    Enhanced MCTS Node with RAVE and progressive bias support.
    """
    __slots__ = ['parent', 'move', 'children', 'visits', 'wins', 
                 'untried_moves', 'player_just_moved', 
                 'rave_wins', 'rave_visits']
    
    def __init__(self, parent: Optional['EnhancedMCTSNode'] = None, 
                 move: Optional[Move] = None,
                 untried_moves: Optional[List[Move]] = None,
                 player_just_moved: Optional[str] = None):
        self.parent = parent
        self.move = move
        self.children: List['EnhancedMCTSNode'] = []
        
        self.visits = 0
        self.wins = 0.0
        
        # RAVE (All-Moves-As-First) statistics
        self.rave_wins = 0.0
        self.rave_visits = 0
        
        self.untried_moves = untried_moves if untried_moves else []
        self.player_just_moved = player_just_moved
    
    def ucb1_rave(self, exploration: float = 1.414, 
                   rave_constant: float = 300,
                   maximize: bool = True) -> float:
        """
        UCB1 with RAVE (UCB1-TUNED variant).
        
        Combines normal UCB1 with RAVE for faster convergence:
        - RAVE uses "all-moves-as-first" heuristic
        - Weight between UCB1 and RAVE depends on visit count
        """
        if self.visits == 0:
            return float('inf')
        
        # Standard UCB1 component
        win_rate = self.wins / self.visits
        if not maximize:
            win_rate = 1.0 - win_rate
        
        exploration_term = exploration * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )
        ucb1_value = win_rate + exploration_term
        
        # RAVE component (if available)
        if self.rave_visits > 0:
            rave_rate = self.rave_wins / self.rave_visits
            if not maximize:
                rave_rate = 1.0 - rave_rate
            
            # Beta: weight for RAVE vs UCB1 (decreases with more visits)
            beta = math.sqrt(rave_constant / (3 * self.visits + rave_constant))
            
            return (1 - beta) * ucb1_value + beta * rave_rate
        
        return ucb1_value
    
    def best_child_rave(self, exploration: float, my_symbol: str) -> 'EnhancedMCTSNode':
        """Select best child using UCB1-RAVE."""
        maximize = (self.player_just_moved != my_symbol)
        return max(self.children, key=lambda c: c.ucb1_rave(exploration, maximize=maximize))
    
    def most_visited_child(self) -> 'EnhancedMCTSNode':
        """Select most visited child for final move selection."""
        return max(self.children, key=lambda c: c.visits)
    
    def add_child(self, move: Move, untried_moves: List[Move], 
                  player_just_moved: str) -> 'EnhancedMCTSNode':
        """Add a child node."""
        child = EnhancedMCTSNode(
            parent=self,
            move=move,
            untried_moves=untried_moves,
            player_just_moved=player_just_moved
        )
        self.untried_moves.remove(move)
        self.children.append(child)
        return child


class EnhancedMCTSEngine:
    """
    Enhanced MCTS Engine with multiple improvements.
    
    Features:
    - UCB1-RAVE selection
    - Progressive bias using heuristics
    - Smart simulation with move priorities
    - Early termination detection
    - Better time management
    """
    
    def __init__(self, time_limit: float = 5.0, 
                 exploration: float = 1.414,
                 rave_constant: float = 300,
                 use_progressive_bias: bool = True):
        """
        Initialize the enhanced MCTS engine.
        
        Args:
            time_limit: Time limit per move in seconds (default: 5s)
            exploration: UCB1 exploration constant
            rave_constant: RAVE weighting constant
            use_progressive_bias: Use heuristics to guide search
        """
        self.time_limit = time_limit
        self.exploration = exploration
        self.rave_constant = rave_constant
        self.use_progressive_bias = use_progressive_bias
        
        self.iterations = 0
        self.early_terminations = 0
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using enhanced MCTS.
        """
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        if len(moves) == 1:
            return moves[0]
        
        # Check for immediate winning move
        winner_move = self._find_winning_move(state, moves)
        if winner_move:
            return winner_move
        
        my_symbol = state.current_player
        opponent = 'O' if my_symbol == 'X' else 'X'
        
        # Sort moves by heuristic for better initial exploration
        if self.use_progressive_bias:
            moves = self._sort_moves_by_priority(moves, state, my_symbol)
        
        root = EnhancedMCTSNode(
            untried_moves=moves[:],
            player_just_moved=opponent
        )
        
        start_time = time.time()
        self.iterations = 0
        self.early_terminations = 0
        
        # Time management: use 90% of time, keep margin
        effective_limit = self.time_limit * 0.95
        
        while time.time() - start_time < effective_limit:
            node = root
            sim_state = state.copy()
            moves_made: List[Tuple[Move, str]] = []  # For RAVE updates
            
            # 1. SELECTION with UCB1-RAVE
            while not node.untried_moves and node.children:
                node = node.best_child_rave(self.exploration, my_symbol)
                sim_state.make_move(node.move)
                moves_made.append((node.move, node.player_just_moved))
            
            # 2. EXPANSION
            if node.untried_moves and not sim_state.is_terminal():
                move = self._select_expansion_move(node.untried_moves, sim_state)
                sim_state.make_move(move)
                player_just_moved = 'O' if sim_state.current_player == 'X' else 'X'
                child_moves = sim_state.get_legal_moves()
                node = node.add_child(move, child_moves, player_just_moved)
                moves_made.append((move, player_just_moved))
            
            # 3. SIMULATION with smart rollout
            simulation_moves = []
            result = self._simulate(sim_state, my_symbol, simulation_moves)
            
            # 4. BACKPROPAGATION with RAVE
            self._backpropagate_rave(node, result, moves_made + simulation_moves, my_symbol)
            
            self.iterations += 1
            
            # Early termination if one move is clearly best
            if self.iterations > 100 and self.iterations % 50 == 0:
                if self._should_terminate_early(root):
                    self.early_terminations += 1
                    break
        
        if root.children:
            best = root.most_visited_child()
            return best.move
        
        return moves[0]
    
    def _find_winning_move(self, state: GameState, moves: List[Move]) -> Optional[Move]:
        """Check for immediate winning move."""
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.winner == state.current_player:
                return move
        return None
    
    def _sort_moves_by_priority(self, moves: List[Move], state: GameState, 
                                 player: str) -> List[Move]:
        """Sort moves by strategic priority for better initial exploration."""
        def move_priority(move: Move) -> float:
            score = 0.0
            br, bc, lr, lc = move.big_row, move.big_col, move.local_row, move.local_col
            
            # Center cell bonus
            if (lr, lc) == (1, 1):
                score += 10
            # Corner bonus
            elif (lr, lc) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                score += 5
            
            # Center board bonus
            if (br, bc) == (1, 1):
                score += 5
            # Corner board bonus
            elif (br, bc) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                score += 3
            
            # Check if completes a small board
            idx = lr * 3 + lc
            test_board = state.board[br][bc][:]
            test_board[idx] = player
            if self._check_small_win(test_board, player):
                score += 50
            
            # Penalize sending to center board
            if (lr, lc) == (1, 1) and not state.is_small_board_blocked(1, 1):
                score -= 3
            
            return score
        
        return sorted(moves, key=move_priority, reverse=True)
    
    def _check_small_win(self, board: List[str], player: str) -> bool:
        """Check if player has won a small board."""
        patterns = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]
        for a, b, c in patterns:
            if board[a] == board[b] == board[c] == player:
                return True
        return False
    
    def _select_expansion_move(self, moves: List[Move], state: GameState) -> Move:
        """Select which move to expand (with progressive bias)."""
        if not self.use_progressive_bias or len(moves) <= 1:
            return moves[0]
        
        # Use weighted random based on position quality
        weights = []
        for move in moves:
            w = 1.0
            if (move.local_row, move.local_col) == (1, 1):
                w += 2.0
            elif (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                w += 1.0
            weights.append(w)
        
        total = sum(weights)
        r = random.random() * total
        cumulative = 0
        for i, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                return moves[i]
        return moves[-1]
    
    def _simulate(self, state: GameState, my_symbol: str, 
                  moves_made: List[Tuple[Move, str]]) -> float:
        """
        Smart simulation with move recording for RAVE.
        """
        sim_state = state.copy()
        max_moves = 81 - sim_state.count_moves()
        moves_count = 0
        
        while not sim_state.is_terminal() and moves_count < max_moves:
            moves = sim_state.get_legal_moves()
            if not moves:
                break
            
            # Smart move selection during simulation
            move = self._select_simulation_move(moves, sim_state)
            player = sim_state.current_player
            sim_state.make_move(move)
            moves_made.append((move, player))
            moves_count += 1
        
        return sim_state.get_result(my_symbol)
    
    def _select_simulation_move(self, moves: List[Move], state: GameState) -> Move:
        """Select move during simulation with smart heuristics."""
        current = state.current_player
        
        # Check for winning moves first
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            # Check global win
            if test_state.winner == current:
                return move
            # Check small board win
            if test_state.get_small_board_winner(move.big_row, move.big_col) == current:
                return move
        
        # Block opponent winning moves
        opponent = 'O' if current == 'X' else 'X'
        for move in moves:
            idx = move.local_row * 3 + move.local_col
            test_board = state.board[move.big_row][move.big_col][:]
            test_board[idx] = opponent
            if self._check_small_win(test_board, opponent):
                return move  # Block it
        
        # Weighted random for other moves
        weights = []
        for move in moves:
            w = 1.0
            if (move.local_row, move.local_col) == (1, 1):
                w += 3.0
            elif (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                w += 1.5
            weights.append(w)
        
        total = sum(weights)
        r = random.random() * total
        cumulative = 0
        for i, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                return moves[i]
        return moves[-1]
    
    def _backpropagate_rave(self, node: EnhancedMCTSNode, result: float,
                            moves_made: List[Tuple[Move, str]], my_symbol: str):
        """
        Backpropagate with RAVE updates.
        
        RAVE: Update statistics for all moves in the simulation,
        not just the moves on the path to the node.
        """
        # Collect all moves by each player
        moves_by_player: Dict[str, set] = defaultdict(set)
        for move, player in moves_made:
            moves_by_player[player].add(move.to_tuple())
        
        # Standard backpropagation
        while node is not None:
            node.visits += 1
            node.wins += result
            
            # RAVE updates for siblings
            if node.parent is not None:
                player = node.player_just_moved
                relevant_moves = moves_by_player.get(player, set())
                
                for sibling in node.parent.children:
                    if sibling.move and sibling.move.to_tuple() in relevant_moves:
                        sibling.rave_visits += 1
                        if player == my_symbol:
                            sibling.rave_wins += result
                        else:
                            sibling.rave_wins += (1.0 - result)
            
            node = node.parent
    
    def _should_terminate_early(self, root: EnhancedMCTSNode) -> bool:
        """Check if we should terminate search early."""
        if not root.children or len(root.children) < 2:
            return False
        
        # Sort children by visits
        sorted_children = sorted(root.children, key=lambda c: c.visits, reverse=True)
        
        best = sorted_children[0]
        second = sorted_children[1]
        
        # If best has 5x more visits than second, terminate
        if best.visits > 5 * second.visits:
            return True
        
        # If best has very high win rate with good sample
        if best.visits > 50:
            win_rate = best.wins / best.visits
            if win_rate > 0.9:
                return True
        
        return False
    
    def get_stats(self) -> dict:
        """Get search statistics."""
        return {
            'iterations': self.iterations,
            'early_terminations': self.early_terminations,
            'time_limit': self.time_limit,
            'exploration': self.exploration,
            'rave_constant': self.rave_constant
        }
