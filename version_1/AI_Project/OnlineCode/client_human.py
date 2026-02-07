import pygame
import sys
import socket
import pickle
import threading
import time

# ---------------- CONFIG ----------------
WIDTH = 900
HEIGHT = 1000
HEADER_HEIGHT = 100
CELL = 100
BOARD = 300

SERVER_IP = "0.0.0.0"   # change to server IP if remote
PORT = 5555

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe Client")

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

        # Identification
        init_data = pickle.loads(client.recv(2048))
        my_symbol = init_data["symbol"]
        print(f"Connected as Player {my_symbol}")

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

# ---------------- LOGIC HELPERS ----------------
def check_small_win(b):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a, b1, c in wins:
        if b[a] and b[a] == b[b1] == b[c]:
            return b[a]
    return None

# ---------------- DRAWING ----------------
def draw_ui():
    screen.fill(WHITE)

    # ---- HEADER ----
    pygame.draw.rect(screen, (240,240,240), (0,0,WIDTH,HEADER_HEIGHT))

    if not game_state:
        txt = UI_FONT.render("Waiting for players...", True, BLACK)
        screen.blit(txt, (WIDTH//2 - 170, 30))
        return

    timers = game_state["timers"]
    turn = game_state["current_player"]
    winner = game_state["winner"]

    x_total = timers["X"]
    o_total = timers["O"]

    if turn_start_time:
        if turn == "X":
            x_total += time.time() - turn_start_time
        else:
            o_total += time.time() - turn_start_time

    def fmt(t):
        return f"{int(t//60):02}:{int(t%60):02}"

    if turn == "X":
        pygame.draw.rect(screen, X_BG, (0,0,WIDTH//2,HEADER_HEIGHT))
    else:
        pygame.draw.rect(screen, O_BG, (WIDTH//2,0,WIDTH//2,HEADER_HEIGHT))

    screen.blit(UI_FONT.render(f"X: {fmt(x_total)}", True, RED), (50,30))
    screen.blit(UI_FONT.render(f"O: {fmt(o_total)}", True, BLUE), (WIDTH//2 + 50,30))

    # ---- BOARD ----
    board = game_state["board"]
    active_board = game_state["active_board"]
    OFFSET_Y = HEADER_HEIGHT

    # Won boards
    for br in range(3):
        for bc in range(3):
            owner = check_small_win(board[br][bc])
            if owner:
                color = X_BG if owner == "X" else O_BG
                pygame.draw.rect(
                    screen, color,
                    (bc*BOARD, br*BOARD + OFFSET_Y, BOARD, BOARD)
                )

    # Active board highlight
    if active_board != (-1,-1):
        br, bc = active_board
        pygame.draw.rect(
            screen, GRAY,
            (bc*BOARD, br*BOARD + OFFSET_Y, BOARD, BOARD)
        )

    # Big grid
    for i in range(1,3):
        pygame.draw.line(screen, BLACK, (i*BOARD, OFFSET_Y), (i*BOARD, HEIGHT), 4)
        pygame.draw.line(screen, BLACK, (0, i*BOARD + OFFSET_Y), (WIDTH, i*BOARD + OFFSET_Y), 4)

    # Small grid + marks
    for br in range(3):
        for bc in range(3):
            ox = bc * BOARD
            oy = br * BOARD + OFFSET_Y

            for i in range(1,3):
                pygame.draw.line(screen, BLACK, (ox+i*CELL, oy), (ox+i*CELL, oy+BOARD), 2)
                pygame.draw.line(screen, BLACK, (ox, oy+i*CELL), (ox+BOARD, oy+i*CELL), 2)

            for r in range(3):
                for c in range(3):
                    mark = board[br][bc][r*3 + c]
                    if mark:
                        color = RED if mark == "X" else BLUE
                        txt = FONT.render(mark, True, color)
                        screen.blit(txt, (ox + c*CELL + 35, oy + r*CELL + 25))

    # Winner overlay
    if winner:
        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        s.fill((255,255,255,180))
        screen.blit(s, (0,0))
        screen.blit(BIG_FONT.render(f"{winner} WINS!", True, BLACK), (320,420))

    # Status
    if not winner and my_symbol != turn:
        screen.blit(FONT.render("Opponent's Turn", True, BLACK), (WIDTH-260,30))

# ---------------- MAIN LOOP ----------------
def main():
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and game_state:
                if game_state["winner"]:
                    continue

                if my_symbol != game_state["current_player"]:
                    continue

                mx, my = event.pos
                my -= HEADER_HEIGHT
                if my < 0:
                    continue

                br, bc = my // BOARD, mx // BOARD
                lr, lc = (my % BOARD) // CELL, (mx % BOARD) // CELL

                if 0 <= br < 3 and 0 <= bc < 3 and 0 <= lr < 3 and 0 <= lc < 3:
                    try:
                        client.send(pickle.dumps({
                            "type": "MOVE",
                            "move": (br, bc, lr, lc)
                        }))
                    except:
                        pass

        draw_ui()
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
