# Ultimate Tic Tac Toe AI Engine
# This module contains the core AI algorithms and utilities

from .utils.game_state import GameState, Move
from .algorithms.mcts import MCTSEngine
from .algorithms.minimax import MinimaxEngine
from .algorithms.hybrid import HybridEngine
from .algorithms.mcts_enhanced import EnhancedMCTSEngine
from .algorithms.competition import CompetitionEngine
from .opening_book import OpeningBookEngine, get_opening_move
from .win_probability import (
    estimate_win_probability_heuristic, 
    estimate_win_probability_mcts,
    get_position_analysis,
    compare_moves
)

__all__ = [
    'GameState', 'Move', 
    'MCTSEngine', 'MinimaxEngine', 'HybridEngine', 'EnhancedMCTSEngine',
    'CompetitionEngine',
    'OpeningBookEngine', 'get_opening_move',
    'estimate_win_probability_heuristic', 'estimate_win_probability_mcts',
    'get_position_analysis', 'compare_moves'
]
__version__ = '1.2.0'
