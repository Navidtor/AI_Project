# 🎮 Ultimate Tic Tac Toe AI

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Algorithms](https://img.shields.io/badge/MCTS-%2B%20RAVE-green)
![Tests](https://img.shields.io/badge/test%20suites-15%2B-success)
![Status](https://img.shields.io/badge/status-competition%20ready-brightgreen)
![Version](https://img.shields.io/badge/version-1.2.0-lightgrey)

An AI agent that plays **Ultimate Tic Tac Toe** — the variant on a 3×3 grid of 3×3 boards, where the cell you pick decides which board your opponent is forced into next.

Five independent engines, an opening book, real-time win-probability analysis, terminal and Pygame interfaces, and networked head-to-head play.

---

## 🧠 Engines

| Engine | Strength | Notes |
| :--- | :--- | :--- |
| **Competition Engine** | ⭐⭐⭐⭐⭐ | Default. Tuned for tournaments — instant win detection, aggressive threat creation, early search termination |
| **Enhanced MCTS + RAVE** | ⭐⭐⭐⭐⭐ | Rapid Action Value Estimation layered on MCTS |
| **MCTS** | ⭐⭐⭐⭐ | Baseline Monte Carlo Tree Search |
| **Hybrid** | ⭐⭐⭐⭐ | Switches adaptively between MCTS and Minimax |
| **Minimax** | ⭐⭐⭐ | Strongest in the endgame |

Supporting components:

- **Opening book** — pre-computed optimal opening moves
- **Win probability** — live position evaluation
- **Position analyzer** — inspect and score any board state

---

## 📊 Measured results

| Metric | Result |
| :--- | :--- |
| Win rate vs random | **100%** |
| Move time | **< 5 s** |
| Crashes across stress runs | **0** |
| Test suites passing | **15+** |

---

## 🚀 Quick start

```bash
git clone https://github.com/Navidtor/AI_Project.git
cd AI_Project/version_1/AI_Project

pip install -r req.txt
python main.py            # interactive menu
```

Or jump straight into a mode:

```bash
python games/terminal_game.py       # play in the terminal
python games/ai_battle.py           # watch two engines fight
python games/position_analyzer.py   # analyse a position
```

The Pygame GUI needs `pygame`. If it is missing after installing `req.txt`:

```bash
pip install pygame
python OfflineCode/ultimate_tic_tac_toe.py
```

---

## 🌐 Network play

Three terminals, run from `version_1/AI_Project/OnlineCode`:

```bash
python server.py            # terminal 1 — host
python client_human.py      # terminal 2 — player X
python client_ai_smart.py   # terminal 3 — player O
```

Defaults are `127.0.0.1:5555` with a 5 second AI move budget. Override with `--host <ip>` and `--time <seconds>`. Either client can be human or AI, so human-vs-AI, AI-vs-AI, and human-vs-human all work over the network.

---

## 🧪 Tests

```bash
python run_tests.py quick         # fast sanity check
python run_tests.py competition   # full readiness check
python run_tests.py all
```

Individual suites: `advanced`, `tournament`, `stress`, `performance`, `enhancements`, `robustness`, `server`, `defensive`, `timing`.

---

## 📁 Layout

```
version_1/AI_Project/
├── ai_engine/
│   ├── algorithms/        # MCTS, MCTS+RAVE, Minimax, Hybrid
│   ├── opening_book.py
│   └── win_probability.py
├── games/                 # terminal, AI-vs-AI, position analyzer
├── OnlineCode/            # server + human/AI clients
├── OfflineCode/           # Pygame GUI
├── tests/                 # 15+ suites
├── main.py                # interactive menu
└── run_tests.py
```

---

## 📚 Further documentation

- **[Full setup guide](version_1/README.md)** — Windows/VSCode walkthrough, virtualenv setup, troubleshooting table
- `version_1/AI_Project/PROJECT_README.md` — detailed internals
- `version_1/AI_Project/QUICKSTART.md` — condensed start

---

## 📜 Rules of the game

Played on a 3×3 grid of 3×3 boards:

1. Place your mark in an empty cell.
2. **The cell you choose determines which board your opponent must play in next.**
3. Win three small boards in a row to win the game.

That single constraint turns a solved toy game into one with a real search space — every move is both an attack and a decision about where to send your opponent.

[More on Wikipedia](https://en.wikipedia.org/wiki/Ultimate_tic-tac-toe)

---

## 📝 Requirements

- Python 3.8+
- `pygame` (optional — GUI only)
