import random
import pygame
import socket
import pickle
import threading
import time
import sys

# ---------------- CONFIG ----------------
WIDTH = 900
HEIGHT = 1000
HEADER_HEIGHT = 100
CELL = 100
BOARD = 300

SERVER_IP = "0.0.0.0"
PORT = 5555

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe AI Client")

# ---------------- COLORS ----------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (200, 0, 0)
BLUE  = (0, 0, 200)
GRAY  = (220, 220, 220)
X_BG  = (255, 200, 200)
O_BG  = (200, 200, 255)

# ---------------- FONTS ----------------
FONT = pygame.font.SysFont(None, 60)
BIG_FONT = pygame.font.SysFont(None, 80)
UI_FONT = pygame.font.SysFont(None, 50)

# ---------------- STATE ----------------
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
my_symbol = None
game_state = None
connected = False

last_turn = None
turn_start_time = None

# ---------------- NETWORK THREAD ----------------
def receive_data():
    global my_symbol, game_state, connected
    global last_turn, turn_start_time

    try:
        client.connect((SERVER_IP, PORT))
        connected = True

        init_data = pickle.loads(client.recv(2048))
        my_symbol = init_data["symbol"]
        print(f"AI connected as Player {my_symbol}")

        while True:
            data = client.recv(4096 * 4)
            if not data:
                break

            msg = pickle.loads(data)

            # Handle REJECT
            if msg.get("type") == "REJECT":
                game_state = msg["state"]
                print("AI move rejected:", msg["reason"])
                continue

            # Handle STATE
            if msg.get("type") == "STATE":
                game_state = msg
                if last_turn != game_state["current_player"]:
                    last_turn = game_state["current_player"]
                    turn_start_time = time.time()

    except Exception as e:
        print("Connection error:", e)

threading.Thread(target=receive_data, daemon=True).start()

# ---------------- GAME HELPERS ----------------
def check_small_win(b):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a,b1,c in wins:
        if b[a] and b[a] == b[b1] == b[c]:
            return b[a]
    return None

def is_board_blocked(sb):
    return check_small_win(sb) is not None or all(sb)

# ---------------- AI MOVE SELECTION ----------------
def get_ai_move(game_state):
    board = game_state["board"]
    active_board = game_state["active_board"]

    moves = []

    boards_to_check = (
        [(r,c) for r in range(3) for c in range(3)]
        if active_board == (-1,-1)
        else [active_board]
    )

    for br, bc in boards_to_check:
        sb = board[br][bc]
        if is_board_blocked(sb):
            continue

        for r in range(3):
            for c in range(3):
                if sb[r*3 + c] == "":
                    moves.append((br, bc, r, c))

    if not moves:
        return None

    return random.choice(moves)

# ---------------- DRAWING ----------------
def draw_ui():
    screen.fill(WHITE)

    pygame.draw.rect(screen, (240,240,240), (0,0,WIDTH,HEADER_HEIGHT))

    if not game_state:
        screen.blit(UI_FONT.render("Waiting for players...", True, BLACK), (300,30))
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

    def fmt(t): return f"{int(t//60):02}:{int(t%60):02}"

    if turn == "X":
        pygame.draw.rect(screen, X_BG, (0,0,WIDTH//2,HEADER_HEIGHT))
    else:
        pygame.draw.rect(screen, O_BG, (WIDTH//2,0,WIDTH//2,HEADER_HEIGHT))

    screen.blit(UI_FONT.render(f"X: {fmt(x_time)}", True, RED), (50,30))
    screen.blit(UI_FONT.render(f"O: {fmt(o_time)}", True, BLUE), (WIDTH//2+50,30))

    board = game_state["board"]
    active_board = game_state["active_board"]
    OFFSET_Y = HEADER_HEIGHT

    for br in range(3):
        for bc in range(3):
            owner = check_small_win(board[br][bc])
            if owner:
                pygame.draw.rect(
                    screen,
                    X_BG if owner=="X" else O_BG,
                    (bc*BOARD, br*BOARD+OFFSET_Y, BOARD, BOARD)
                )

    if active_board != (-1,-1):
        br,bc = active_board
        pygame.draw.rect(screen, GRAY, (bc*BOARD, br*BOARD+OFFSET_Y, BOARD, BOARD))

    for i in range(1,3):
        pygame.draw.line(screen, BLACK, (i*BOARD, OFFSET_Y), (i*BOARD, HEIGHT), 4)
        pygame.draw.line(screen, BLACK, (0, i*BOARD+OFFSET_Y), (WIDTH, i*BOARD+OFFSET_Y), 4)

    for br in range(3):
        for bc in range(3):
            ox, oy = bc*BOARD, br*BOARD+OFFSET_Y
            for i in range(1,3):
                pygame.draw.line(screen, BLACK, (ox+i*CELL, oy), (ox+i*CELL, oy+BOARD), 2)
                pygame.draw.line(screen, BLACK, (ox, oy+i*CELL), (ox+BOARD, oy+i*CELL), 2)

            for r in range(3):
                for c in range(3):
                    mark = board[br][bc][r*3+c]
                    if mark:
                        screen.blit(
                            FONT.render(mark, True, RED if mark=="X" else BLUE),
                            (ox+c*CELL+35, oy+r*CELL+25)
                        )

    if winner:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255,255,255,180))
        screen.blit(overlay,(0,0))
        screen.blit(BIG_FONT.render(f"{winner} WINS!", True, BLACK),(320,420))

# ---------------- MAIN LOOP ----------------
def main():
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
                    time.sleep(0.1)
                    move = get_ai_move(game_state)
                    if move:
                        client.send(pickle.dumps({"type":"MOVE","move":move}))
                        waiting_for_response = True
                        last_send = pygame.time.get_ticks()

        if waiting_for_response and game_state and my_symbol != game_state["current_player"]:
            waiting_for_response = False

        draw_ui()
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
