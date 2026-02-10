# 🎮 Ultimate Tic Tac Toe - AI Agent Project

## 📖 Overview

This project implements an intelligent AI agent for Ultimate Tic Tac Toe, a complex variant of the classic Tic Tac Toe game. The AI features multiple algorithms including **MCTS with RAVE**, **Opening Book**, and **Win Probability Estimation**.

**Version:** 1.2.0  
**Status:** ✅ Competition Ready (100% win rate vs random, all tests passing)

## 🎯 Game Rules

Ultimate Tic Tac Toe is played on a 3×3 grid of smaller 3×3 Tic Tac Toe boards:

1. **Basic Move:** Place your mark (X or O) in an empty cell of a small board
2. **Critical Rule:** The cell position you play determines which board your opponent must play in next
3. **Free Choice:** If sent to a completed/blocked board, you can play in any available board
4. **Win Condition:** Win 3 small boards in a row (horizontally, vertically, or diagonally)

📚 **Learn more:** [Wikipedia - Ultimate Tic Tac Toe](https://en.wikipedia.org/wiki/Ultimate_tic-tac-toe)

## 📁 Project Structure

```
AI_Project/
├── ai_engine/                    # 🧠 AI Implementation (⭐ Main Focus)
│   ├── __init__.py               # Module exports (v1.2.0)
│   ├── algorithms/
│   │   ├── competition.py        # ⭐ Competition Engine (BEST FOR TOURNAMENTS)
│   │   ├── mcts.py               # Monte Carlo Tree Search
│   │   ├── mcts_enhanced.py      # ⭐ Enhanced MCTS with RAVE
│   │   ├── minimax.py            # Minimax with Alpha-Beta pruning
│   │   └── hybrid.py             # Combined MCTS + Minimax
│   ├── evaluation/
│   │   └── heuristics.py         # Position evaluation functions
│   ├── utils/
│   │   ├── game_state.py         # Game state management
│   │   └── move_generator.py     # Move generation utilities
│   ├── opening_book.py           # ⭐ Pre-computed opening moves
│   └── win_probability.py        # ⭐ Win probability estimation
│
├── games/                        # 🎮 Game Interfaces
│   ├── terminal_game.py          # ⭐ Beautiful terminal game
│   ├── ai_battle.py              # ⭐ AI vs AI visualization
│   └── position_analyzer.py      # ⭐ Position analysis tool
│
├── OfflineCode/                  # 🎮 Local Game (Human vs Human, 540x540 window)
│   └── ultimate_tic_tac_toe.py
│
├── OnlineCode/                   # 🌐 Network Game
│   ├── server.py                 # Game server
│   ├── client_human.py           # Human player client
│   ├── client_ai.py              # Original AI client (random)
│   └── client_ai_smart.py        # ⭐ Smart AI client (with Opening Book)
│
├── tests/                        # 🧪 Comprehensive Test Suite
│   ├── test_game_state.py        # Game state tests
│   ├── test_algorithms.py        # Algorithm tests
│   ├── test_evaluation.py        # Evaluation tests
│   ├── test_integration.py       # Integration tests
│   ├── test_advanced_ai.py       # Advanced AI tests
│   ├── test_tournament.py        # Tournament simulation
│   ├── test_stress.py            # Stress tests
│   ├── test_performance.py       # Performance tests
│   ├── test_enhancements.py      # ⭐ Enhanced features tests
│   ├── test_robustness.py        # ⭐ Robustness tests
│   ├── test_edge_cases.py        # ⭐ Edge case tests
│   ├── test_server_compat.py     # ⭐ Server compatibility tests
│   ├── test_defensive_tactics.py # ⭐ Defensive tactics tests
│   ├── test_game_replay.py       # ⭐ Game replay tests
│   ├── benchmark.py              # ⭐ Performance benchmarks (incl. per-move timing)
│   └── tournament_full.py        # ⭐ Full tournament system
│
├── Doc/
│   └── AI140401_PF.pdf           # Project documentation
│
├── main.py                       # ⭐ Interactive menu launcher
├── setup.py                      # ⭐ Setup script
├── run_tests.py                  # Test runner (15+ test suites)
├── play.sh                       # ⭐ Quick launch (Linux/Mac)
├── play.bat                      # ⭐ Quick launch (Windows)
├── req.txt              # Dependencies
├── QUICKSTART.md                 # Quick start guide
└── PROJECT_README.md             # This file
```

## 🚀 Quick Start

### 1. Setup (Recommended)

```bash
# Run setup script
python setup.py

# Or manually install dependencies
pip install -r req.txt
```

### 2. Interactive Menu (Easiest)

```bash
python main.py
```

### 3. Quick Launch Scripts

```bash
# Linux/Mac
./play.sh play      # Play against AI
./play.sh watch     # Watch AI vs AI
./play.sh test      # Run tests

# Windows
play.bat play
play.bat watch
play.bat test
```

### 4. Run Tests

```bash
python run_tests.py quick        # Quick sanity check
python run_tests.py              # Basic tests
python run_tests.py competition  # Competition readiness
python run_tests.py all          # ALL tests
```

### 5. Play Online (Competition Mode)

```bash
# Terminal 1: Start server
python OnlineCode/server.py

# Terminal 2: Start Smart AI (with Opening Book + MCTS)
python OnlineCode/client_ai_smart.py

# Terminal 3: Start opponent (human or another AI)
python OnlineCode/client_human.py
```

## 🧠 AI Algorithms

### 1. Competition Engine - ⭐⭐ BEST FOR TOURNAMENTS

**Best for:** Competition against other AI agents. Optimized for winning tiebreakers.

```python
from ai_engine.algorithms.competition import CompetitionEngine
from ai_engine.opening_book import OpeningBookEngine

base_engine = CompetitionEngine(time_limit=5.0, aggression=1.2)
engine = OpeningBookEngine(base_engine)
move = engine.get_best_move(state)
```

**Features:**

- **Instant win detection** - responds immediately to winning moves
- **Aggressive play** - favors moves that create threats and avoid draws
- **Early termination** - stops searching when best move is clear
- **Fast response** - uses less time on obvious positions
- **Tiebreaker optimization** - designed to win when draws are broken by performance

### 2. Enhanced MCTS with RAVE - ⭐ STRONGEST

**Best for:** Strong general play. Uses UCB1-RAVE selection with Opening Book.

```python
from ai_engine.algorithms.mcts_enhanced import EnhancedMCTSEngine
from ai_engine.opening_book import OpeningBookEngine

base_engine = EnhancedMCTSEngine(time_limit=5.0)
engine = OpeningBookEngine(base_engine)
move = engine.get_best_move(state)
```

**Features:**

- RAVE (Rapid Action Value Estimation) for faster convergence
- Opening book for optimal first 4 moves
- Progressive bias using heuristics
- Smart simulation policies

### 3. Standard MCTS - ⭐ RECOMMENDED

**Best for:** General play. According to Wikipedia, MCTS "can consistently beat human opponents."

```python
from ai_engine.algorithms.mcts import MCTSEngine

engine = MCTSEngine(time_limit=5.0, use_smart_simulation=True)
move = engine.get_best_move(state)
```

### 4. Minimax with Alpha-Beta

**Best for:** Endgame situations, tactical positions.

```python
from ai_engine.algorithms.minimax import MinimaxEngine

engine = MinimaxEngine(max_depth=6, time_limit=5.0)
move = engine.get_best_move(state)
```

### 5. Hybrid Engine

**Best for:** Adaptive play - MCTS for midgame, Minimax for endgame.

```python
from ai_engine.algorithms.hybrid import HybridEngine

engine = HybridEngine(time_limit=5.0, endgame_threshold=20)
move = engine.get_best_move(state)
```

## 📊 Algorithm Comparison

| Algorithm                | Strength   | Speed     | Best Use Case                 |
| ------------------------ | ---------- | --------- | ----------------------------- |
| **Competition Engine**   | ⭐⭐⭐⭐⭐ | Very Fast | **Tournaments (RECOMMENDED)** |
| **Enhanced MCTS + RAVE** | ⭐⭐⭐⭐⭐ | Fast      | Strong general play           |
| **MCTS**                 | ⭐⭐⭐⭐   | Fast      | General play                  |
| **Hybrid**               | ⭐⭐⭐⭐   | Medium    | Adaptive play                 |
| **Minimax**              | ⭐⭐⭐     | Slow      | Endgame, learning             |

### Why Competition Engine Wins Tiebreakers

When two agents draw, tiebreakers often consider:

1. **Response time** - Competition engine responds faster on obvious moves
2. **Decisiveness** - Aggressive play avoids unnecessary draws
3. **Stability** - Consistent performance under pressure

## 🎮 Game Modes

### Terminal Game (New!)

```bash
python games/terminal_game.py
```

- Beautiful colored interface with ASCII characters (Windows compatible)
- Properly aligned board display
- Win probability display
- Hint system
- Multiple difficulty levels

**Board Display Format:**

```
        Board 0         Board 1         Board 2
        0   1   2       0   1   2       0   1   2
      +---+---+---+   +---+---+---+   +---+---+---+
   0  | X | . | O |   | . | . | . |   | . | . | . |
   1  | . | X | . |   | . | . | . |   | . | . | . |   <- Row 0
   2  | . | . | . |   | . | . | . |   | . | . | . |
      +---+---+---+   +---+---+---+   +---+---+---+
```

**How to read coordinates:**

- Board: The 3x3 grid of large squares (0, 1, 2)
- Cell: Position within a board (row 0-2, col 0-2)
- Move format: `board_row board_col cell_row cell_col`
- Example: `1 1 0 0` = Board at row 1, col 1, cell at row 0, col 0

### AI Battle (New!)

```bash
python games/ai_battle.py           # Watch AI vs AI
python games/ai_battle.py --tournament  # Run tournament
```

- Visual game progress
- Algorithm comparison
- Win statistics

### Position Analyzer (New!)

```bash
python games/position_analyzer.py
```

- Analyze any position
- Get move suggestions
- See win probabilities

## 🧪 Testing

### Available Test Suites

```bash
python run_tests.py quick        # Quick sanity check (5 seconds)
python run_tests.py              # Basic tests (30 seconds)
python run_tests.py advanced     # Advanced AI tests
python run_tests.py tournament   # Tournament simulation
python run_tests.py stress       # Stress tests
python run_tests.py performance  # Performance profiling
python run_tests.py enhancements # Opening Book, RAVE, Win Probability
python run_tests.py robustness   # Edge cases & validation
python run_tests.py server       # Server compatibility
python run_tests.py defensive    # Defensive tactics
python run_tests.py timing       # Per-move timing benchmark (avg/total/std dev)
python run_tests.py competition  # Full competition readiness
python run_tests.py all          # ALL tests (5-10 minutes)
```

### Competition Readiness Check

```bash
python run_tests.py competition
```

Expected output:

```
✅ ALL CHECKS PASSED - READY FOR COMPETITION!
- Time limit: < 5 seconds ✓
- Win rate: 100% vs random ✓
- Stability: 0 crashes ✓
- Edge cases: Handled ✓
```

## 📈 Performance

| Metric              | Value                               |
| ------------------- | ----------------------------------- |
| Move time           | < 5 seconds ✅                      |
| Win rate vs random  | 100% ✅                             |
| MCTS iterations/sec | ~50-100                             |
| Opening book moves  | 4                                   |
| Stability           | 0 crashes ✅                        |
| Per-move timing     | Avg/StdDev tracked per algorithm ✅ |

## ⚙️ Configuration

### Command Line Options

```bash
# Select algorithm (competition is default - best for tournaments)
python OnlineCode/client_ai_smart.py                              # Default: competition mode
python OnlineCode/client_ai_smart.py --algorithm competition      # Tournament optimized
python OnlineCode/client_ai_smart.py --algorithm enhanced         # MCTS + RAVE
python OnlineCode/client_ai_smart.py --algorithm mcts             # Standard MCTS
python OnlineCode/client_ai_smart.py --algorithm minimax          # Minimax
python OnlineCode/client_ai_smart.py --algorithm hybrid           # MCTS + Minimax

# Set time limit
python OnlineCode/client_ai_smart.py --time 5.0

# Set aggression level (competition mode only, 1.0-1.5)
python OnlineCode/client_ai_smart.py --aggression 1.3

# Specify server
python OnlineCode/client_ai_smart.py --host 192.168.1.100 --port 5555
```

### In-Code Configuration

```python
# ai_engine settings
TIME_LIMIT = 5.0          # Seconds per move
EXPLORATION = 1.414       # UCB1 exploration constant
RAVE_CONSTANT = 300       # RAVE weighting
MAX_BOOK_MOVES = 4        # Opening book depth
AGGRESSION = 1.2          # Competition mode aggression (1.0-1.5)
```

## 🌐 Online/Network Game Setup

### Step-by-Step Instructions

```bash
# 1. Install dependencies
pip install pygame==2.6.1

# 2. Start server (Terminal 1)
cd OnlineCode
python server.py
# Output: "Server started on port 5555"

# 3. Start first client (Terminal 2)
python client_human.py   # Human player
# OR
python client_ai_smart.py  # AI player

# 4. Start second client (Terminal 3)
python client_human.py   # Human player
# OR
python client_ai_smart.py  # AI player
```

### Network Configuration

| Setting     | Default     | Description                      |
| ----------- | ----------- | -------------------------------- |
| `HOST`      | `0.0.0.0`   | Server listens on all interfaces |
| `PORT`      | `5555`      | Default port number              |
| `SERVER_IP` | `127.0.0.1` | Client connects to localhost     |

**For Remote Play:** Change `SERVER_IP` in client files to the server's IP address.

### Server Protocol

| Message Type | Direction       | Description                    |
| ------------ | --------------- | ------------------------------ |
| `IDENTIFY`   | Server → Client | Assigns player symbol (X/O)    |
| `STATE`      | Server → Client | Game state broadcast           |
| `MOVE`       | Client → Server | Player move `(br, bc, lr, lc)` |
| `REJECT`     | Server → Client | Invalid move with reason       |

## 🔧 Troubleshooting

### Common Device-Side Issues

| Issue                                     | Cause                 | Solution                               |
| ----------------------------------------- | --------------------- | -------------------------------------- |
| `ModuleNotFoundError: pygame`             | Pygame not installed  | `pip install pygame==2.6.1`            |
| `Connection refused`                      | Server not running    | Start server first: `python server.py` |
| `Address already in use`                  | Port 5555 occupied    | Kill other process or change PORT      |
| `pygame.error: No available video device` | No display (headless) | Use a machine with display             |
| `OSError: [WinError 10048]`               | Windows port conflict | Restart or use different port          |
| `OSError: [Errno 98]`                     | Linux port in use     | `kill $(lsof -t -i:5555)` or wait      |
| Firewall blocking                         | Network restriction   | Allow Python through firewall          |

### "Connection refused" error

- Make sure the server is running first
- Check SERVER_IP and PORT match
- Verify firewall allows connections

### AI moves slowly

- Use MCTS or Enhanced MCTS (fastest)
- Reduce TIME_LIMIT (default: 5.0s)
- Avoid Minimax for complex positions

### "No module named ai_engine"

- Run from the AI_Project directory
- Or use: `python -m ai_engine`

### Tests failing

- Run `python setup.py` to check dependencies
- Run `python run_tests.py quick` first

### Server won't start

- Check if port 5555 is already in use
- Linux: `lsof -i :5555` to see what's using it
- Windows: `netstat -ano | findstr :5555`

### Clients can't connect

- Ensure server shows "Server started on port 5555"
- Check both are on same network (for remote play)
- Try `ping <server_ip>` to test connectivity

## 📚 Resources

- [Wikipedia - Ultimate Tic Tac Toe](https://en.wikipedia.org/wiki/Ultimate_tic-tac-toe)
- [MCTS Survey Paper](https://www.researchgate.net/publication/235985858)
- [RAVE Algorithm](https://en.wikipedia.org/wiki/Monte_Carlo_tree_search#Rapid_Action_Value_Estimation)
- [Alpha-Beta Pruning](https://en.wikipedia.org/wiki/Alpha-beta_pruning)

## 📝 License

This project is for educational purposes.

---

## 🏆 Competition Ready!

This AI has been tested and verified for competition:

- ✅ **100% win rate** vs random opponents
- ✅ **< 5 second** move time
- ✅ **0 crashes** in stress testing
- ✅ **Server compatible** with competition server
- ✅ **15+ test suites** passing

Good luck with your competition! 🎯
