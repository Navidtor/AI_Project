import pygame
import sys

pygame.init()

# ---------------- CONFIG ----------------
# Smaller board size for better display on Windows
WIDTH = HEIGHT = 540  # Was 900, now 540 (60% of original)
CELL = 60             # Was 100, now 60
BOARD = 180           # Was 300, now 180

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ultimate Tic Tac Toe")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED   = (200, 0, 0)
BLUE  = (0, 0, 200)
GRAY  = (220, 220, 220)
X_BG  = (255, 200, 200)
O_BG  = (200, 200, 255)

FONT = pygame.font.SysFont(None, 36)      # Was 60, now 36
BIG_FONT = pygame.font.SysFont(None, 48)  # Was 80, now 48

# ---------------- GAME STATE ----------------
board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
active_board = (-1, -1)   # (-1,-1) = free choice
current_player = "X"
winner = None

def print_board():
    print("\n" + "="*50)
    print(f"Current player: {current_player}")
    if active_board == (-1, -1):
        print("Active board: Any board")
    else:
        print(f"Active board: ({active_board[0]}, {active_board[1]})")
    print()

    for big_row in range(3):
        for small_row in range(3):
            row = []
            for big_col in range(3):
                sb = board[big_row][big_col]
                cells = sb[small_row*3:(small_row+1)*3]
                row.append("| " + " ".join(c if c else "." for c in cells) + " |")
            print("  ".join(row))
        if big_row < 2:
            print("-" * 38)
    print("=" * 50)



# ---------------- LOGIC ----------------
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


def small_board_blocked(br, bc):
    sb = board[br][bc]
    return check_small_win(sb) is not None or all(sb)


def check_global_win():
    big = [None] * 9
    for i in range(9):
        br, bc = divmod(i, 3)
        big[i] = check_small_win(board[br][bc])

    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a,b,c in wins:
        if big[a] and big[a] == big[b] == big[c]:
            return big[a]
    return None


def handle_click(pos):
    global current_player, active_board, winner

    if winner:
        return

    x, y = pos
    br, bc = y // BOARD, x // BOARD
    lr, lc = (y % BOARD) // CELL, (x % BOARD) // CELL
    idx = lr * 3 + lc

    # Active board enforcement
    if active_board != (-1, -1) and (br, bc) != active_board:
        return

    # Blocked boards cannot be played
    if small_board_blocked(br, bc):
        return

    # Cell must be empty
    if board[br][bc][idx] != "":
        return

    # Place mark
    board[br][bc][idx] = current_player
    print_board()

    # Check global win
    winner = check_global_win()
    if winner:
        return

    # Decide next active board
    next_board = (lr, lc)
    if small_board_blocked(*next_board):
        active_board = (-1, -1)
    else:
        active_board = next_board

    # Switch player
    current_player = "O" if current_player == "X" else "X"




# ---------------- DRAWING ----------------
def draw_board():
    screen.fill(WHITE)

    # Color won boards
    for br in range(3):
        for bc in range(3):
            owner = check_small_win(board[br][bc])
            if owner:
                color = X_BG if owner == "X" else O_BG
                pygame.draw.rect(
                    screen,
                    color,
                    (bc*BOARD, br*BOARD, BOARD, BOARD)
                )

    # Highlight active board
    if active_board != (-1, -1):
        br, bc = active_board
        pygame.draw.rect(
            screen,
            GRAY,
            (bc*BOARD, br*BOARD, BOARD, BOARD)
        )

    # Big grid
    for i in range(1, 3):
        pygame.draw.line(screen, BLACK, (i*BOARD, 0), (i*BOARD, HEIGHT), 4)
        pygame.draw.line(screen, BLACK, (0, i*BOARD), (WIDTH, i*BOARD), 4)

    # Small grids + marks
    for br in range(3):
        for bc in range(3):
            ox, oy = bc*BOARD, br*BOARD

            for i in range(1, 3):
                pygame.draw.line(screen, BLACK, (ox+i*CELL, oy), (ox+i*CELL, oy+BOARD), 2)
                pygame.draw.line(screen, BLACK, (ox, oy+i*CELL), (ox+BOARD, oy+i*CELL), 2)

            for r in range(3):
                for c in range(3):
                    idx = r*3 + c
                    mark = board[br][bc][idx]
                    if mark:
                        color = RED if mark == "X" else BLUE
                        txt = FONT.render(mark, True, color)
                        # Center the text in the cell
                        txt_rect = txt.get_rect(center=(ox + c*CELL + CELL//2, oy + r*CELL + CELL//2))
                        screen.blit(txt, txt_rect)


def draw_winner():
    if winner:
        txt = BIG_FONT.render(f"{winner} WINS!", True, BLACK)
        # Center the winner text on screen
        txt_rect = txt.get_rect(center=(WIDTH//2, HEIGHT//2))
        # Draw a semi-transparent background for better visibility
        bg_rect = txt_rect.inflate(40, 20)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height))
        bg_surface.fill(WHITE)
        bg_surface.set_alpha(220)
        screen.blit(bg_surface, bg_rect)
        screen.blit(txt, txt_rect)


# ---------------- MAIN LOOP ----------------
def main():
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                handle_click(event.pos)

        draw_board()
        draw_winner()

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
