"""
Smart AI Client for Ultimate Tic Tac Toe

This client uses intelligent algorithms to play competitively.
Run this instead of client_ai.py for intelligent gameplay.

COMPETITION MODE: Use --algorithm competition for best performance in tournaments.
This mode is optimized for:
- Speed (fast response for obvious moves)
- Win rate (aggressive play to avoid draws)  
- Tiebreakers (decisiveness when draws are broken by performance)

Usage:
    python client_ai_smart.py                         # Default: competition mode
    python client_ai_smart.py --algorithm competition # Best for tournaments
    python client_ai_smart.py --algorithm mcts        # Standard MCTS
    python client_ai_smart.py --algorithm enhanced    # MCTS + RAVE
    python client_ai_smart.py --algorithm minimax     # Minimax with alpha-beta
    python client_ai_smart.py --algorithm hybrid      # MCTS + Minimax hybrid
    python client_ai_smart.py --host 192.168.1.1 --port 5555
"""

import pygame
import socket
import pickle
import threading
import time
import sys
import os
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_engine.utils.game_state import GameState, Move
from ai_engine.algorithms.mcts import MCTSEngine
from ai_engine.algorithms.minimax import MinimaxEngine
from ai_engine.algorithms.hybrid import HybridEngine
from ai_engine.algorithms.mcts_enhanced import EnhancedMCTSEngine
from ai_engine.algorithms.competition import CompetitionEngine
from ai_engine.opening_book import OpeningBookEngine

# ---------------- COMMAND LINE ARGUMENTS ----------------
parser = argparse.ArgumentParser(description='Smart AI Client for Ultimate Tic Tac Toe')
parser.add_argument('-a', '--algorithm', 
                    choices=['competition', 'mcts', 'enhanced', 'minimax', 'hybrid'], 
                    default='competition', 
                    help='AI algorithm (default: competition - best for tournaments)')
parser.add_argument('-H', '--host', default='127.0.0.1', help='Server host (default: 127.0.0.1)')
parser.add_argument('-p', '--port', type=int, default=5555, help='Server port (default: 5555)')
parser.add_argument('-t', '--time', type=float, default=5.0, help='Time limit per move (default: 5.0)')
parser.add_argument('--aggression', type=float, default=1.2, 
                    help='Aggression level for competition mode (1.0-1.5, default: 1.2)')
args = parser.parse_args()

# ---------------- CONFIG ----------------
WIDTH = 900
HEIGHT = 1000
HEADER_HEIGHT = 100
CELL = 100
BOARD = 300

SERVER_IP = args.host
PORT = args.port
TIME_LIMIT = args.time
ALGORITHM = args.algorithm

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe - Smart AI")

# ---------------- COLORS ----------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 0, 0)
BLUE = (0, 0, 200)
GRAY = (220, 220, 220)
GREEN = (0, 180, 0)
X_BG = (255, 200, 200)
O_BG = (200, 200, 255)

# ---------------- FONTS ----------------
FONT = pygame.font.SysFont(None, 60)
BIG_FONT = pygame.font.SysFont(None, 80)
UI_FONT = pygame.font.SysFont(None, 50)
SMALL_FONT = pygame.font.SysFont(None, 30)

# ---------------- STATE ----------------
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
my_symbol = None
game_state = None
connected = False

last_turn = None
turn_start_time = None
ai_thinking = False
last_move_time = 0

# Initialize AI Engine based on selected algorithm
def create_ai_engine(algorithm, time_limit, aggression=1.2):
    """
    Create AI engine based on algorithm selection.
    
    Args:
        algorithm: Algorithm name ('competition', 'mcts', 'enhanced', 'minimax', 'hybrid')
        time_limit: Time limit per move in seconds
        aggression: Aggression level for competition mode (1.0-1.5)
    
    Returns:
        AI engine wrapped with opening book
    """
    if algorithm == 'competition':
        # Competition engine - optimized for tournaments
        # Already includes aggressive play and fast response
        base_engine = CompetitionEngine(
            time_limit=time_limit,
            aggression=aggression,
            early_termination_threshold=0.85
        )
        return OpeningBookEngine(base_engine)
    elif algorithm == 'mcts':
        base_engine = MCTSEngine(time_limit=time_limit, use_smart_simulation=True)
        return OpeningBookEngine(base_engine)
    elif algorithm == 'enhanced':
        base_engine = EnhancedMCTSEngine(time_limit=time_limit)
        return OpeningBookEngine(base_engine)
    elif algorithm == 'minimax':
        base_engine = MinimaxEngine(max_depth=8, time_limit=time_limit)
        return OpeningBookEngine(base_engine)
    elif algorithm == 'hybrid':
        base_engine = HybridEngine(time_limit=time_limit)
        return OpeningBookEngine(base_engine)
    else:
        # Default to competition mode
        base_engine = CompetitionEngine(time_limit=time_limit, aggression=aggression)
        return OpeningBookEngine(base_engine)

ai_engine = create_ai_engine(ALGORITHM, TIME_LIMIT, getattr(args, 'aggression', 1.2))


# ---------------- NETWORK THREAD ----------------
def receive_data():
    global my_symbol, game_state, connected
    global last_turn, turn_start_time

    try:
        client.connect((SERVER_IP, PORT))
        connected = True

        init_data = pickle.loads(client.recv(2048))
        my_symbol = init_data["symbol"]
        print(f"Smart AI connected as Player {my_symbol}")

        while True:
            data = client.recv(4096 * 4)
            if not data:
                break

            msg = pickle.loads(data)

            if msg.get("type") == "REJECT":
                game_state = msg["state"]
                print("Move rejected:", msg["reason"])
                continue

            if msg.get("type") == "STATE":
                game_state = msg
                if last_turn != game_state["current_player"]:
                    last_turn = game_state["current_player"]
                    turn_start_time = time.time()

    except Exception as e:
        print("Connection error:", e)

threading.Thread(target=receive_data, daemon=True).start()


# ---------------- AI MOVE ----------------
def get_smart_move(server_state):
    """
    Get AI move using MCTS algorithm.
    """
    global last_move_time
    
    start_time = time.time()
    
    # Convert server state to GameState
    state = GameState.from_server_state(server_state)
    
    # Get best move from AI engine
    move = ai_engine.get_best_move(state)
    
    elapsed = time.time() - start_time
    last_move_time = elapsed
    
    if move:
        # Get stats in a way that works with all engine types
        stats = ai_engine.get_stats()
        iterations = stats.get('iterations', stats.get('nodes_searched', 'N/A'))
        print(f"AI move: {move} (calculated in {elapsed:.2f}s, {iterations} iterations/nodes)")
        return move.to_tuple()
    
    return None


# ---------------- HELPER FUNCTIONS ----------------
def check_small_win(b):
    wins = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, b1, c in wins:
        if b[a] and b[a] == b[b1] == b[c]:
            return b[a]
    return None


# ---------------- DRAWING ----------------
def draw_ui():
    screen.fill(WHITE)

    pygame.draw.rect(screen, (240, 240, 240), (0, 0, WIDTH, HEADER_HEIGHT))

    if not game_state:
        screen.blit(UI_FONT.render("Connecting to server...", True, BLACK), (280, 30))
        return

    timers = game_state["timers"]
    turn = game_state["current_player"]
    winner = game_state["winner"]

    x_time = timers["X"]
    o_time = timers["O"]

    if turn_start_time:
        if turn == "X":
            x_time += time.time() - turn_start_time
        else:
            o_time += time.time() - turn_start_time

    def fmt(t):
        return f"{int(t // 60):02}:{int(t % 60):02}"

    # Highlight current player
    if turn == "X":
        pygame.draw.rect(screen, X_BG, (0, 0, WIDTH // 2, HEADER_HEIGHT))
    else:
        pygame.draw.rect(screen, O_BG, (WIDTH // 2, 0, WIDTH // 2, HEADER_HEIGHT))

    screen.blit(UI_FONT.render(f"X: {fmt(x_time)}", True, RED), (50, 20))
    screen.blit(UI_FONT.render(f"O: {fmt(o_time)}", True, BLUE), (WIDTH // 2 + 50, 20))
    
    # Show AI status
    if my_symbol == turn and not winner:
        status_text = "AI Thinking..." if ai_thinking else f"AI Ready ({last_move_time:.1f}s)"
        color = GREEN if not ai_thinking else BLACK
        screen.blit(SMALL_FONT.render(status_text, True, color), (WIDTH // 2 - 60, 60))

    # Draw board
    board = game_state["board"]
    active_board = game_state["active_board"]
    OFFSET_Y = HEADER_HEIGHT

    for br in range(3):
        for bc in range(3):
            owner = check_small_win(board[br][bc])
            if owner:
                pygame.draw.rect(
                    screen,
                    X_BG if owner == "X" else O_BG,
                    (bc * BOARD, br * BOARD + OFFSET_Y, BOARD, BOARD)
                )

    if active_board != (-1, -1):
        br, bc = active_board
        pygame.draw.rect(screen, GRAY, (bc * BOARD, br * BOARD + OFFSET_Y, BOARD, BOARD))

    for i in range(1, 3):
        pygame.draw.line(screen, BLACK, (i * BOARD, OFFSET_Y), (i * BOARD, HEIGHT), 4)
        pygame.draw.line(screen, BLACK, (0, i * BOARD + OFFSET_Y), (WIDTH, i * BOARD + OFFSET_Y), 4)

    for br in range(3):
        for bc in range(3):
            ox, oy = bc * BOARD, br * BOARD + OFFSET_Y
            for i in range(1, 3):
                pygame.draw.line(screen, BLACK, (ox + i * CELL, oy), (ox + i * CELL, oy + BOARD), 2)
                pygame.draw.line(screen, BLACK, (ox, oy + i * CELL), (ox + BOARD, oy + i * CELL), 2)

            for r in range(3):
                for c in range(3):
                    mark = board[br][bc][r * 3 + c]
                    if mark:
                        screen.blit(
                            FONT.render(mark, True, RED if mark == "X" else BLUE),
                            (ox + c * CELL + 35, oy + r * CELL + 25)
                        )

    if winner:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 180))
        screen.blit(overlay, (0, 0))
        screen.blit(BIG_FONT.render(f"{winner} WINS!", True, BLACK), (320, 420))


# ---------------- MAIN LOOP ----------------
def main():
    global ai_thinking
    
    clock = pygame.time.Clock()
    waiting_for_response = False
    last_send = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        if game_state and not game_state["winner"]:
            if my_symbol == game_state["current_player"]:
                if waiting_for_response:
                    if pygame.time.get_ticks() - last_send < 500:
                        pass
                    else:
                        waiting_for_response = False

                if not waiting_for_response:
                    ai_thinking = True
                    draw_ui()
                    pygame.display.flip()
                    
                    move = get_smart_move(game_state)
                    ai_thinking = False
                    
                    if move:
                        client.send(pickle.dumps({"type": "MOVE", "move": move}))
                        waiting_for_response = True
                        last_send = pygame.time.get_ticks()

        if waiting_for_response and game_state and my_symbol != game_state["current_player"]:
            waiting_for_response = False

        draw_ui()
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    print("=" * 50)
    print("  Ultimate Tic Tac Toe - Smart AI Client")
    print("=" * 50)
    print(f"  Algorithm: {ALGORITHM.upper()}")
    print(f"  Time limit: {TIME_LIMIT}s per move")
    print(f"  Server: {SERVER_IP}:{PORT}")
    print("=" * 50)
    main()
