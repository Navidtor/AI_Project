"""
Competition-Optimized MCTS Engine

This module implements an MCTS engine specifically optimized for competition:
1. Instant winning move detection - respond immediately to winning opportunities
2. Aggressive play style - favor moves that create threats and avoid draws
3. Early termination - stop searching when a clearly winning move is found
4. Time optimization - fast response for clear positions
5. Tiebreaker advantages - prefer decisive moves that end games faster

Use this engine when competing against other AI agents where:
- Draws are broken by performance metrics
- Speed matters for tiebreakers
- Decisive wins are better than narrow wins
"""

import math
import random
import time
from typing import Optional, List, Tuple, Dict
from ..utils.game_state import GameState, Move
from ..evaluation.heuristics import quick_evaluate, evaluate_state


class CompetitionNode:
    """
    Memory-efficient node optimized for fast search.
    """
    __slots__ = ['parent', 'move', 'children', 'visits', 'wins', 
                 'untried_moves', 'player_just_moved', 'rave_wins', 'rave_visits',
                 'is_terminal', 'terminal_value']
    
    def __init__(self, parent=None, move=None, untried_moves=None, 
                 player_just_moved=None):
        self.parent = parent
        self.move = move
        self.children: List['CompetitionNode'] = []
        self.visits = 0
        self.wins = 0.0
        self.rave_wins = 0.0
        self.rave_visits = 0
        self.untried_moves = untried_moves if untried_moves else []
        self.player_just_moved = player_just_moved
        self.is_terminal = False
        self.terminal_value = None
    
    def ucb1_aggressive(self, exploration: float, rave_constant: float,
                        maximize: bool, aggression: float = 1.2) -> float:
        """
        Aggressive UCB1-RAVE that favors winning moves.
        
        Args:
            exploration: UCB1 exploration constant
            rave_constant: RAVE weighting constant
            maximize: Whether to maximize (AI's turn) or minimize
            aggression: Multiplier for win rate (>1 = more aggressive)
        """
        if self.visits == 0:
            return float('inf')
        
        win_rate = self.wins / self.visits
        if not maximize:
            win_rate = 1.0 - win_rate
        
        # Apply aggression bonus for high win rates
        if win_rate > 0.6:
            win_rate = min(1.0, win_rate * aggression)
        
        exploration_term = exploration * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )
        
        ucb1_value = win_rate + exploration_term
        
        # Blend with RAVE
        if self.rave_visits > 0:
            rave_rate = self.rave_wins / self.rave_visits
            if not maximize:
                rave_rate = 1.0 - rave_rate
            beta = math.sqrt(rave_constant / (3 * self.visits + rave_constant))
            return (1 - beta) * ucb1_value + beta * rave_rate
        
        return ucb1_value
    
    def best_child(self, exploration: float, rave_constant: float, 
                   my_symbol: str, aggression: float = 1.2) -> 'CompetitionNode':
        """Select best child using aggressive UCB1-RAVE."""
        maximize = (self.player_just_moved != my_symbol)
        return max(self.children, 
                   key=lambda c: c.ucb1_aggressive(exploration, rave_constant, 
                                                    maximize, aggression))
    
    def best_winning_child(self) -> 'CompetitionNode':
        """
        Select the best child for final move, optimized for competition.
        
        Priority:
        1. Highest win rate (if visits > threshold)
        2. Most visited (for similar win rates)
        """
        if not self.children:
            return None
        
        # Filter children with enough visits for reliable statistics
        threshold = max(10, self.visits // 20)
        reliable = [c for c in self.children if c.visits >= threshold]
        
        if not reliable:
            reliable = self.children
        
        # Sort by win rate, then by visits
        def score(child):
            win_rate = child.wins / max(1, child.visits)
            return (win_rate, child.visits)
        
        return max(reliable, key=score)
    
    def add_child(self, move: Move, untried_moves: List[Move], 
                  player_just_moved: str) -> 'CompetitionNode':
        """Add a child node."""
        child = CompetitionNode(
            parent=self,
            move=move,
            untried_moves=untried_moves,
            player_just_moved=player_just_moved
        )
        self.untried_moves.remove(move)
        self.children.append(child)
        return child


class CompetitionEngine:
    """
    Competition-optimized MCTS engine.
    
    Key optimizations:
    1. Instant win detection - return winning moves immediately
    2. Block opponent wins - prevent immediate losses
    3. Aggressive play - favor moves that create threats
    4. Time management - use less time on obvious moves
    5. Early termination - stop when best move is clear
    6. Decisive endings - prefer moves that end games faster
    """
    
    def __init__(self, time_limit: float = 5.0,
                 exploration: float = 1.414,
                 rave_constant: float = 300,
                 aggression: float = 1.2,
                 early_termination_threshold: float = 0.85,
                 min_iterations: int = 50):
        """
        Initialize the competition engine.
        
        Args:
            time_limit: Maximum time per move (default: 5s)
            exploration: UCB1 exploration constant
            rave_constant: RAVE weighting constant
            aggression: How aggressively to favor winning moves (1.0-1.5)
            early_termination_threshold: Stop early if best move has this win rate
            min_iterations: Minimum iterations before early termination
        """
        self.time_limit = time_limit
        self.exploration = exploration
        self.rave_constant = rave_constant
        self.aggression = aggression
        self.early_termination_threshold = early_termination_threshold
        self.min_iterations = min_iterations
        
        self.iterations = 0
        self.early_termination_used = False
        self.response_time = 0.0
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using competition-optimized MCTS.
        
        Optimized for:
        - Speed (respond quickly to obvious moves)
        - Win rate (maximize chances of winning)
        - Decisiveness (avoid draws, end games faster)
        """
        start_time = time.time()
        self.early_termination_used = False
        
        moves = state.get_legal_moves()
        if not moves:
            self.response_time = time.time() - start_time
            return None
        
        # Single move - respond instantly
        if len(moves) == 1:
            self.response_time = time.time() - start_time
            return moves[0]
        
        my_symbol = state.current_player
        opponent = 'O' if my_symbol == 'X' else 'X'
        
        # === INSTANT WIN CHECK ===
        # Check for immediate winning move - respond INSTANTLY
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.winner == my_symbol:
                self.response_time = time.time() - start_time
                return move
        
        # === BLOCK OPPONENT WIN ===
        # Check if opponent would win next turn - must block
        blocking_moves = []
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            opponent_moves = test_state.get_legal_moves()
            opponent_can_win = False
            for opp_move in opponent_moves:
                opp_test = test_state.copy()
                opp_test.make_move(opp_move)
                if opp_test.winner == opponent:
                    opponent_can_win = True
                    break
            if not opponent_can_win:
                blocking_moves.append(move)
        
        # If some moves block opponent wins, prefer those
        if blocking_moves and len(blocking_moves) < len(moves):
            moves = blocking_moves
        
        # === PRIORITIZE WINNING SMALL BOARDS ===
        winning_small_board_moves = []
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.get_small_board_winner(move.big_row, move.big_col) == my_symbol:
                winning_small_board_moves.append(move)
        
        # Sort moves: winning small boards first, then by position value
        prioritized_moves = self._prioritize_moves(moves, winning_small_board_moves, state, my_symbol)
        
        # === MCTS SEARCH ===
        root = CompetitionNode(
            untried_moves=prioritized_moves[:],
            player_just_moved=opponent
        )
        
        self.iterations = 0
        effective_limit = self.time_limit * 0.92  # Keep safety margin
        
        while time.time() - start_time < effective_limit:
            node = root
            sim_state = state.copy()
            moves_made: List[Tuple[Move, str]] = []
            
            # 1. SELECTION
            while not node.untried_moves and node.children:
                node = node.best_child(self.exploration, self.rave_constant,
                                       my_symbol, self.aggression)
                sim_state.make_move(node.move)
                moves_made.append((node.move, node.player_just_moved))
            
            # 2. EXPANSION
            if node.untried_moves and not sim_state.is_terminal():
                # Prioritize expansion of promising moves
                move = self._select_expansion_move(node.untried_moves, sim_state, my_symbol)
                sim_state.make_move(move)
                player_just_moved = 'O' if sim_state.current_player == 'X' else 'X'
                child_moves = sim_state.get_legal_moves()
                node = node.add_child(move, child_moves, player_just_moved)
                moves_made.append((move, player_just_moved))
            
            # 3. SIMULATION - Aggressive rollout
            simulation_moves = []
            result = self._aggressive_simulate(sim_state, my_symbol, simulation_moves)
            
            # 4. BACKPROPAGATION with RAVE
            self._backpropagate_rave(node, result, moves_made + simulation_moves, my_symbol)
            
            self.iterations += 1
            
            # === EARLY TERMINATION ===
            # Stop early if we have a clearly winning move
            if self.iterations >= self.min_iterations and self.iterations % 25 == 0:
                if self._should_terminate_early(root):
                    self.early_termination_used = True
                    break
        
        # Select best move for competition
        self.response_time = time.time() - start_time
        
        if root.children:
            best = root.best_winning_child()
            return best.move
        
        return prioritized_moves[0]
    
    def _prioritize_moves(self, moves: List[Move], winning_moves: List[Move],
                          state: GameState, my_symbol: str) -> List[Move]:
        """
        Prioritize moves for faster convergence.
        
        Order:
        1. Moves that win small boards
        2. Center of center board
        3. Centers of other boards
        4. Corners
        5. Edges
        """
        scored_moves = []
        
        for move in moves:
            score = 0
            
            # Winning small board = highest priority
            if move in winning_moves:
                score += 1000
            
            # Center cell bonus
            if (move.local_row, move.local_col) == (1, 1):
                score += 50
            # Corner cell bonus
            elif (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                score += 30
            
            # Center board bonus
            if (move.big_row, move.big_col) == (1, 1):
                score += 40
            # Corner board bonus
            elif (move.big_row, move.big_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                score += 20
            
            # Check if move creates a threat (two-in-a-row)
            test_state = state.copy()
            test_state.make_move(move)
            score += self._count_threats(test_state, my_symbol) * 25
            
            scored_moves.append((score, random.random(), move))  # Random for tiebreaker
        
        scored_moves.sort(reverse=True)
        return [m[2] for m in scored_moves]
    
    def _count_threats(self, state: GameState, player: str) -> int:
        """Count two-in-a-row patterns on the global board."""
        threats = 0
        big_board = []
        
        for i in range(9):
            br, bc = divmod(i, 3)
            winner = state.get_small_board_winner(br, bc)
            big_board.append(winner)
        
        win_patterns = [
            (0, 1, 2), (3, 4, 5), (6, 7, 8),
            (0, 3, 6), (1, 4, 7), (2, 5, 8),
            (0, 4, 8), (2, 4, 6)
        ]
        
        for a, b, c in win_patterns:
            line = [big_board[a], big_board[b], big_board[c]]
            if line.count(player) == 2 and line.count(None) == 1:
                threats += 1
        
        return threats
    
    def _select_expansion_move(self, moves: List[Move], state: GameState, 
                                my_symbol: str) -> Move:
        """Select a move for expansion, preferring tactical moves."""
        # Check for winning moves first
        for move in moves:
            test_state = state.copy()
            test_state.make_move(move)
            if test_state.winner == state.current_player:
                return move
            if test_state.get_small_board_winner(move.big_row, move.big_col) == state.current_player:
                return move
        
        # Prefer center cells
        for move in moves:
            if (move.local_row, move.local_col) == (1, 1):
                return move
        
        # Random otherwise (already shuffled)
        return moves[0]
    
    def _aggressive_simulate(self, state: GameState, my_symbol: str,
                             moves_made: List[Tuple[Move, str]]) -> float:
        """
        Aggressive simulation that favors decisive outcomes.
        
        Prefers:
        1. Winning moves (instant return)
        2. Moves that win small boards
        3. Blocking opponent wins
        4. Center and corner cells
        """
        sim_state = state.copy()
        max_moves = min(50, 81 - sim_state.count_moves())
        moves_count = 0
        
        while not sim_state.is_terminal() and moves_count < max_moves:
            moves = sim_state.get_legal_moves()
            if not moves:
                break
            
            current = sim_state.current_player
            best_move = None
            
            # Check for winning move
            for move in moves:
                test_state = sim_state.copy()
                test_state.make_move(move)
                if test_state.winner == current:
                    best_move = move
                    break
            
            if best_move is None:
                # Check for small board wins
                for move in moves:
                    test_state = sim_state.copy()
                    test_state.make_move(move)
                    if test_state.get_small_board_winner(move.big_row, move.big_col) == current:
                        best_move = move
                        break
            
            if best_move is None:
                # Weighted random with preference for center/corners
                best_move = self._weighted_move_selection(moves)
            
            sim_state.make_move(best_move)
            player_just_moved = 'O' if sim_state.current_player == 'X' else 'X'
            moves_made.append((best_move, player_just_moved))
            moves_count += 1
        
        # Return result with bonus for faster wins
        result = sim_state.get_result(my_symbol)
        
        # Bonus for winning faster (prefer shorter games when winning)
        if result == 1.0:  # We won
            result += 0.1 * (1.0 - moves_count / 50)  # Bonus for faster wins
        elif result == 0.0:  # We lost
            result -= 0.1 * (1.0 - moves_count / 50)  # Penalty for faster losses
        
        return result
    
    def _weighted_move_selection(self, moves: List[Move]) -> Move:
        """Select move with weights favoring center and corners."""
        weights = []
        for move in moves:
            w = 1.0
            if (move.local_row, move.local_col) == (1, 1):
                w += 4.0  # Center bonus
            elif (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                w += 2.0  # Corner bonus
            if (move.big_row, move.big_col) == (1, 1):
                w += 2.0  # Center board bonus
            weights.append(w)
        
        total = sum(weights)
        r = random.random() * total
        cumulative = 0
        for i, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                return moves[i]
        return moves[-1]
    
    def _backpropagate_rave(self, node: CompetitionNode, result: float,
                            moves_made: List[Tuple[Move, str]], my_symbol: str):
        """Backpropagate with RAVE updates."""
        # Collect all moves made by each player
        all_moves = {move for move, player in moves_made}
        
        while node is not None:
            node.visits += 1
            node.wins += result
            
            # Update RAVE for sibling nodes
            if node.parent:
                for sibling in node.parent.children:
                    if sibling.move in all_moves:
                        sibling.rave_visits += 1
                        sibling.rave_wins += result
            
            node = node.parent
    
    def _should_terminate_early(self, root: CompetitionNode) -> bool:
        """Check if we should stop searching early."""
        if not root.children:
            return False
        
        # Find the best child
        best = max(root.children, key=lambda c: c.visits)
        
        if best.visits < 30:
            return False
        
        win_rate = best.wins / best.visits
        
        # If best move has very high win rate, stop early
        if win_rate >= self.early_termination_threshold:
            # Check that second best is significantly worse
            sorted_children = sorted(root.children, key=lambda c: c.visits, reverse=True)
            if len(sorted_children) >= 2:
                second = sorted_children[1]
                if second.visits > 10:
                    second_rate = second.wins / second.visits
                    if win_rate - second_rate > 0.15:  # Clear advantage
                        return True
            else:
                return True
        
        return False
    
    def get_stats(self) -> dict:
        """Get search statistics."""
        return {
            'iterations': self.iterations,
            'time_limit': self.time_limit,
            'response_time': self.response_time,
            'early_termination': self.early_termination_used,
            'aggression': self.aggression
        }
