"""
Monte Carlo Tree Search (MCTS) Algorithm

This module implements MCTS with UCB1 selection policy
for Ultimate Tic Tac Toe.

According to Wikipedia research:
"MCTS doesn't need evaluation functions and can consistently beat human opponents"
This makes it the RECOMMENDED algorithm for this game.
"""

import math
import random
import time
from typing import Optional, List
from ..utils.game_state import GameState, Move


class MCTSNode:
    """
    Node in the MCTS search tree.
    
    Uses memory-efficient design without storing full state.
    """
    __slots__ = ['parent', 'move', 'children', 'visits', 'wins', 
                 'untried_moves', 'player_just_moved']
    
    def __init__(self, parent: Optional['MCTSNode'] = None, 
                 move: Optional[Move] = None,
                 untried_moves: Optional[List[Move]] = None,
                 player_just_moved: Optional[str] = None):
        """
        Initialize an MCTS node.
        
        Args:
            parent: Parent node (None for root)
            move: Move that led to this state
            untried_moves: List of moves not yet explored
            player_just_moved: Player who made the move to get here
        """
        self.parent = parent
        self.move = move
        self.children: List['MCTSNode'] = []
        
        self.visits = 0
        self.wins = 0.0
        
        self.untried_moves = untried_moves if untried_moves else []
        self.player_just_moved = player_just_moved
        
        # Shuffle untried moves for variety
        if self.untried_moves:
            random.shuffle(self.untried_moves)
    
    def is_fully_expanded(self) -> bool:
        """Check if all children have been expanded"""
        return len(self.untried_moves) == 0
    
    def ucb1(self, exploration_weight: float = 1.414, maximize: bool = True) -> float:
        """
        Calculate UCB1 value for this node.
        
        UCB1 = win_rate + c * sqrt(ln(parent_visits) / visits)
        
        Wins are stored from AI's perspective throughout the tree.
        When selecting:
        - At AI's turn: maximize win_rate (maximize=True)
        - At opponent's turn: opponent minimizes AI's win_rate (maximize=False)
        
        Args:
            exploration_weight: Exploration constant (default: sqrt(2))
            maximize: If True, maximize win rate; if False, minimize it
        
        Returns:
            UCB1 value
        """
        if self.visits == 0:
            return float('inf')
        
        # Win rate from AI's perspective
        win_rate = self.wins / self.visits
        
        # If opponent is choosing (minimize=True passed as maximize=False),
        # they want to pick moves that minimize AI win rate
        # We achieve this by using (1 - win_rate) as the exploitation term
        if not maximize:
            win_rate = 1.0 - win_rate
        
        exploration = exploration_weight * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )
        
        return win_rate + exploration
    
    def best_child(self, exploration_weight: float = 1.414, my_symbol: str = None) -> 'MCTSNode':
        """
        Select the best child using UCB1.
        
        Args:
            exploration_weight: UCB1 exploration constant
            my_symbol: The AI's symbol - used to determine if we're maximizing or minimizing
        
        Returns:
            Best child node
        """
        # If this node's player_just_moved is the AI, then it's opponent's turn
        # to choose among children, so opponent wants to MINIMIZE AI win rate
        maximize = (self.player_just_moved != my_symbol)
        return max(self.children, key=lambda c: c.ucb1(exploration_weight, maximize))
    
    def most_visited_child(self) -> 'MCTSNode':
        """Select the most visited child (for final move selection)"""
        return max(self.children, key=lambda c: c.visits)
    
    def add_child(self, move: Move, untried_moves: List[Move], 
                  player_just_moved: str) -> 'MCTSNode':
        """Add a child node"""
        child = MCTSNode(
            parent=self,
            move=move,
            untried_moves=untried_moves,
            player_just_moved=player_just_moved
        )
        self.untried_moves.remove(move)
        self.children.append(child)
        return child


class MCTSEngine:
    """
    Monte Carlo Tree Search engine for Ultimate Tic Tac Toe.
    
    Features:
    - UCB1 selection policy
    - Random simulation (playout)
    - Time-based termination
    - Configurable exploration constant
    - Improved simulation with heuristics
    """
    
    def __init__(self, time_limit: float = 5.0, exploration_weight: float = 1.414,
                 use_smart_simulation: bool = True):
        """
        Initialize the MCTS engine.
        
        Args:
            time_limit: Time limit in seconds per move (default: 5s)
            exploration_weight: UCB1 exploration constant
            use_smart_simulation: Use heuristic-guided simulation
        """
        self.time_limit = time_limit
        self.exploration_weight = exploration_weight
        self.use_smart_simulation = use_smart_simulation
        self.iterations = 0
    
    def get_best_move(self, state: GameState) -> Optional[Move]:
        """
        Find the best move using MCTS.
        
        Args:
            state: Current game state
        
        Returns:
            The best move found, or None if no moves available
        """
        moves = state.get_legal_moves()
        if not moves:
            return None
        
        if len(moves) == 1:
            return moves[0]
        
        # Initialize root
        my_symbol = state.current_player
        opponent = 'O' if my_symbol == 'X' else 'X'
        
        root = MCTSNode(
            untried_moves=moves[:],
            player_just_moved=opponent  # Opponent just moved, now it's our turn
        )
        
        start_time = time.time()
        self.iterations = 0
        
        while time.time() - start_time < self.time_limit:
            node = root
            sim_state = state.copy()
            
            # 1. SELECTION - Navigate to a promising leaf
            # Pass my_symbol to best_child for proper adversarial modeling
            while node.is_fully_expanded() and node.children:
                node = node.best_child(self.exploration_weight, my_symbol)
                sim_state.make_move(node.move)
            
            # 2. EXPANSION - Add a new child if possible
            if node.untried_moves and not sim_state.is_terminal():
                move = node.untried_moves[0]  # Already shuffled
                sim_state.make_move(move)
                player_just_moved = 'O' if sim_state.current_player == 'X' else 'X'
                child_moves = sim_state.get_legal_moves()
                node = node.add_child(move, child_moves, player_just_moved)
            
            # 3. SIMULATION - Play out the game
            if self.use_smart_simulation:
                result = self._smart_simulate(sim_state, my_symbol)
            else:
                result = self._random_simulate(sim_state, my_symbol)
            
            # 4. BACKPROPAGATION - Update statistics
            self._backpropagate(node, result, my_symbol)
            
            self.iterations += 1
        
        # Select most visited child
        if root.children:
            best = root.most_visited_child()
            return best.move
        
        return moves[0]  # Fallback
    
    def _random_simulate(self, state: GameState, my_symbol: str) -> float:
        """
        Random simulation to game end.
        
        Returns result from my_symbol's perspective (1.0 win, 0.0 loss, 0.5 draw)
        """
        sim_state = state.copy()
        max_moves = 81 - sim_state.count_moves()
        moves_made = 0
        
        while not sim_state.is_terminal() and moves_made < max_moves:
            moves = sim_state.get_legal_moves()
            if not moves:
                break
            move = random.choice(moves)
            sim_state.make_move(move)
            moves_made += 1
        
        return sim_state.get_result(my_symbol)
    
    def _smart_simulate(self, state: GameState, my_symbol: str) -> float:
        """
        Heuristic-guided simulation.
        
        Prefers:
        1. Winning moves
        2. Center cells
        3. Corners
        """
        sim_state = state.copy()
        max_moves = 81 - sim_state.count_moves()
        moves_made = 0
        
        while not sim_state.is_terminal() and moves_made < max_moves:
            moves = sim_state.get_legal_moves()
            if not moves:
                break
            
            # Check for winning move first
            best_move = None
            current = sim_state.current_player
            
            for move in moves:
                test_state = sim_state.copy()
                test_state.make_move(move)
                if test_state.winner == current:
                    best_move = move
                    break
                # Check if wins a small board
                if test_state.get_small_board_winner(move.big_row, move.big_col) == current:
                    if best_move is None:
                        best_move = move
            
            if best_move is None:
                # Use weighted random selection
                best_move = self._weighted_random_move(moves)
            
            sim_state.make_move(best_move)
            moves_made += 1
        
        return sim_state.get_result(my_symbol)
    
    def _weighted_random_move(self, moves: List[Move]) -> Move:
        """Select a move with weights favoring center and corners"""
        weights = []
        for move in moves:
            w = 1.0
            # Center cell bonus
            if (move.local_row, move.local_col) == (1, 1):
                w += 3.0
            # Corner bonus
            elif (move.local_row, move.local_col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:
                w += 1.5
            # Center board bonus
            if (move.big_row, move.big_col) == (1, 1):
                w += 1.0
            weights.append(w)
        
        # Weighted random selection
        total = sum(weights)
        r = random.random() * total
        cumulative = 0
        for i, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                return moves[i]
        return moves[-1]
    
    def _backpropagate(self, node: MCTSNode, result: float, my_symbol: str):
        """
        Backpropagate result up the tree.
        
        Simplified approach: Store AI's win rate in ALL nodes.
        UCB1 will then directly maximize AI's win rate.
        """
        while node is not None:
            node.visits += 1
            node.wins += result  # Always store from AI's perspective
            node = node.parent
    
    def get_stats(self) -> dict:
        """Get search statistics"""
        return {
            'iterations': self.iterations,
            'time_limit': self.time_limit,
            'exploration_weight': self.exploration_weight
        }
