import socket
import threading
import pickle
import time

# ---------------- CONFIG ----------------
HOST = "0.0.0.0"
PORT = 5555

# ---------------- GAME LOGIC ----------------
def check_small_win(board):
    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a, b, c in wins:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def small_board_blocked(board_state, br, bc):
    sb = board_state[br][bc]
    return check_small_win(sb) is not None or all(sb)


def check_global_win(board_state):
    big = [None] * 9
    for i in range(9):
        br, bc = divmod(i, 3)
        big[i] = check_small_win(board_state[br][bc])

    wins = [
        (0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)
    ]
    for a, b, c in wins:
        if big[a] and big[a] == big[b] == big[c]:
            return big[a]
    return None


# ---------------- SERVER ----------------
class GameServer:
    def __init__(self):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((HOST, PORT))
        self.server.listen(2)

        print(f"Server started on port {PORT}")

        self.board = [[[""] * 9 for _ in range(3)] for _ in range(3)]
        self.active_board = (-1, -1)
        self.current_player = "X"
        self.winner = None

        self.timers = {"X": 0.0, "O": 0.0}
        self.turn_start_time = None

        self.clients = []
        self.lock = threading.Lock()

    # ---------------- STATE ----------------
    def get_game_state(self):
        return {
            "type": "STATE",
            "board": self.board,
            "active_board": self.active_board,
            "current_player": self.current_player,
            "winner": self.winner,
            "timers": self.timers,
        }

    def broadcast(self):
        state = pickle.dumps(self.get_game_state())
        for c in self.clients:
            try:
                c.send(state)
            except:
                pass

    def reject_move(self, conn, reason):
        try:
            conn.send(pickle.dumps({
                "type": "REJECT",
                "reason": reason,
                "state": self.get_game_state()
            }))
        except:
            pass

    # ---------------- MOVE HANDLING ----------------
    def handle_move(self, move, symbol, conn):
        with self.lock:
            if self.winner:
                self.reject_move(conn, "Game already finished")
                return

            if symbol != self.current_player:
                self.reject_move(conn, "Not your turn")
                return

            br, bc, lr, lc = move
            idx = lr * 3 + lc

            if self.active_board != (-1, -1) and (br, bc) != self.active_board:
                self.reject_move(conn, "Wrong active board")
                return

            if small_board_blocked(self.board, br, bc):
                self.reject_move(conn, "Board is blocked")
                return

            if self.board[br][bc][idx] != "":
                self.reject_move(conn, "Cell already occupied")
                return

            # Place move
            self.board[br][bc][idx] = symbol

            # Time update
            if self.turn_start_time is not None:
                self.timers[symbol] += time.time() - self.turn_start_time

            # Check win
            self.winner = check_global_win(self.board)

            # Switch player
            self.current_player = "O" if symbol == "X" else "X"
            self.turn_start_time = time.time()

            # Determine next active board
            next_board = (lr, lc)
            if small_board_blocked(self.board, *next_board):
                self.active_board = (-1, -1)
            else:
                self.active_board = next_board

            self.broadcast()

    # ---------------- CLIENT THREAD ----------------
    def client_handler(self, conn, pid):
        symbol = "X" if pid == 0 else "O"

        conn.send(pickle.dumps({
            "type": "IDENTIFY",
            "symbol": symbol
        }))

        while len(self.clients) < 2:
            time.sleep(0.1)

        with self.lock:
            if self.turn_start_time is None:
                self.turn_start_time = time.time()

        self.broadcast()

        try:
            while True:
                data = conn.recv(2048)
                if not data:
                    break

                msg = pickle.loads(data)

                if msg["type"] == "MOVE":
                    self.handle_move(msg["move"], symbol, conn)

        except Exception as e:
            print(f"Player {pid} error:", e)

        print(f"Player {pid} disconnected")
        conn.close()

    # ---------------- MAIN LOOP ----------------
    def run(self):
        pid = 0
        while True:
            conn, addr = self.server.accept()
            print("Connected:", addr)
            self.clients.append(conn)

            t = threading.Thread(
                target=self.client_handler,
                args=(conn, pid),
                daemon=True
            )
            t.start()
            pid += 1


# ---------------- RUN ----------------
if __name__ == "__main__":
    GameServer().run()
