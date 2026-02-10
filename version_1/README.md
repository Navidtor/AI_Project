# 🎮 Ultimate Tic Tac Toe - AI Project

## 📖 Project Overview

An intelligent AI agent for Ultimate Tic Tac Toe, featuring:

- 🧠 **Multiple AI Algorithms:** MCTS, Enhanced MCTS with RAVE, Minimax, Hybrid
- 📚 **Opening Book:** Pre-computed optimal opening moves
- 📊 **Win Probability:** Real-time position analysis
- 🎮 **Game Interfaces:** Terminal, Pygame, AI Battle mode
- 🧪 **Comprehensive Testing:** 15+ test suites, competition ready

**Version:** 1.2.0 | **Status:** ✅ Competition Ready

---

## 🚀 Quick Start(Linux)

```bash
cd AI_Project

# Option 1: Interactive menu (easiest)
python main.py

# Option 2: Quick launch scripts
./play.sh play      # Play against AI (Linux/Mac)
play.bat play       # Play against AI (Windows)

# Option 3: Direct commands
python games/terminal_game.py     # Terminal game
python games/ai_battle.py         # Watch AI vs AI
```

---

## 🪟 Windows Setup with VSCode

### Prerequisites

#### Install Python 3.8+

1. Download Python from [python.org](https://www.python.org/downloads/)
2. **Important:** During installation, check ✅ **"Add Python to PATH"**
3. Verify installation:
   ```cmd
   python --version
   ```

#### Install VSCode

1. Download from [code.visualstudio.com](https://code.visualstudio.com/)
2. Install the **Python extension** by Microsoft (`Ctrl+Shift+X` → search "Python")

### Setup Steps

1. **Clone the repository:**

   ```cmd
   git clone https://github.com/Navidtor/AI_Project.git
   cd version_1\AI_Project
   ```

2. **Create virtual environment:**

   ```cmd
   py -3.10 -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies:**

   ```cmd
   pip install -r req.txt
   ```

4. **Select Python interpreter in VSCode:**
   - Press `Ctrl+Shift+P`
   - Type "Python: Select Interpreter"
   - Choose `.\venv\Scripts\python.exe`

5. **Run the project:**
   ```cmd
   python main.py
   ```

### VSCode Launch Configuration (Optional)

Create `.vscode/launch.json` for easy debugging:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Run Main Menu",
      "type": "debugpy",
      "request": "launch",
      "program": "${workspaceFolder}/version_1/AI_Project/main.py",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}/version_1/AI_Project"
    },
    {
      "name": "Run Terminal Game",
      "type": "debugpy",
      "request": "launch",
      "program": "${workspaceFolder}/version_1/AI_Project/games/terminal_game.py",
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}/version_1/AI_Project"
    },
    {
      "name": "Run Tests",
      "type": "debugpy",
      "request": "launch",
      "program": "${workspaceFolder}/version_1/AI_Project/run_tests.py",
      "args": ["quick"],
      "console": "integratedTerminal",
      "cwd": "${workspaceFolder}/version_1/AI_Project"
    }
  ]
}
```

### Troubleshooting

| Problem                  | Solution                                                              |
| ------------------------ | --------------------------------------------------------------------- |
| `python` not recognized  | Reinstall Python with "Add to PATH" checked                           |
| `ModuleNotFoundError`    | Ensure you're in `version_1\AI_Project` and venv is activated         |
| Pygame not working       | Run `pip install pygame`                                              |
| Colors not showing       | Use Windows Terminal instead of CMD, or use `--no-color` flag         |
| Board display misaligned | The terminal game now uses ASCII characters for Windows compatibility |

### Display Notes

- **Terminal Game**: Uses ASCII characters (`+`, `-`, `|`) for proper alignment on all platforms
- **Pygame Game**: Window size is 540x540 pixels (compact size for better display)

---

## 📁 Project Structure

```
version_1/
├── AI_Project/                    # Main project
│   ├── ai_engine/                 # 🧠 AI Implementation
│   │   ├── algorithms/            # MCTS, MCTS+RAVE, Minimax, Hybrid
│   │   ├── opening_book.py        # Opening book
│   │   └── win_probability.py     # Win probability
│   │
│   ├── games/                     # 🎮 Game Interfaces
│   │   ├── terminal_game.py       # Terminal game with colors
│   │   ├── ai_battle.py           # AI vs AI visualization
│   │   └── position_analyzer.py   # Position analysis
│   │
│   ├── OnlineCode/                # 🌐 Network Game
│   │   ├── server.py              # Game server
│   │   ├── client_ai_smart.py     # Smart AI client
│   │   └── client_human.py        # Human client
│   │
│   ├── OfflineCode/               # 🎮 Pygame Game
│   │   └── ultimate_tic_tac_toe.py
│   │
│   ├── tests/                     # 🧪 Test Suites (15+)
│   │
│   ├── main.py                    # Interactive menu
│   ├── setup.py                   # Setup script
│   ├── run_tests.py               # Test runner
│   ├── play.sh / play.bat         # Quick launch
│   ├── PROJECT_README.md          # Detailed documentation
│   └── QUICKSTART.md              # Quick start guide
│
└── README.md                      # This file
```

---

## 🧠 AI Algorithms

| Algorithm                | Strength   | Description                                           |
| ------------------------ | ---------- | ----------------------------------------------------- |
| **Competition Engine**   | ⭐⭐⭐⭐⭐ | **DEFAULT - Best for tournaments** (wins tiebreakers) |
| **Enhanced MCTS + RAVE** | ⭐⭐⭐⭐⭐ | Strong general play                                   |
| **MCTS**                 | ⭐⭐⭐⭐   | Good general play                                     |
| **Hybrid**               | ⭐⭐⭐⭐   | MCTS + Minimax adaptive                               |
| **Minimax**              | ⭐⭐⭐     | Good for endgame                                      |

### Competition Mode Features

- **Instant win detection** - responds immediately to winning opportunities
- **Aggressive play** - avoids draws, creates threats
- **Early termination** - stops searching when best move is clear
- **Tiebreaker optimized** - faster response on obvious moves

---

## 🧪 Testing

```bash
cd AI_Project

# Quick test
python run_tests.py quick

# Competition readiness
python run_tests.py competition

# All tests
python run_tests.py all
```

### Test Suites Available:

- `quick` - Fast sanity check
- `advanced` - AI behavior tests
- `tournament` - AI tournament simulation
- `stress` - Stability testing
- `performance` - Benchmarks
- `enhancements` - Opening Book, RAVE, Win Probability
- `robustness` - Edge cases
- `server` - Server compatibility
- `defensive` - Defensive tactics
- `timing` - Per-move timing benchmark (avg/total/std dev)
- `competition` - Full readiness check

---

## 📊 Performance

| Metric             | Value              |
| ------------------ | ------------------ |
| Win rate vs random | **100%** ✅        |
| Move time          | **< 5 seconds** ✅ |
| Stability          | **0 crashes** ✅   |
| Server compatible  | **Yes** ✅         |

---

## 🌐 Online/Network Game Setup

### Quick Start (3 Terminals)

```bash
# Terminal 1: Start Server
cd AI_Project/OnlineCode
python server.py

# Terminal 2: Start Player 1 (X)
python client_human.py      # Human
# OR
python client_ai_smart.py   # AI

# Terminal 3: Start Player 2 (O)
python client_human.py      # Human
# OR
python client_ai_smart.py   # AI
```

### Configuration

| Setting       | Default     | Change To                         |
| ------------- | ----------- | --------------------------------- |
| Server IP     | `127.0.0.1` | Remote server IP for network play |
| Port          | `5555`      | Any available port                |
| AI Time Limit | `5.0s`      | `--time 3.0` for faster moves     |

### Remote Play Setup

1. **On Server Machine:**

   ```bash
   python server.py
   # Note the IP address (e.g., 192.168.1.100)
   ```

2. **On Client Machines:**
   - Edit `SERVER_IP` in client file to server's IP
   - Or use command line: `python client_ai_smart.py --host 192.168.1.100`

---

## 🔧 Troubleshooting

### Common Device-Side Issues

| Issue                         | Cause                 | Solution                      |
| ----------------------------- | --------------------- | ----------------------------- |
| `ModuleNotFoundError: pygame` | Pygame not installed  | `pip install pygame==2.6.1`   |
| `Connection refused`          | Server not running    | Start server first            |
| `Address already in use`      | Port 5555 occupied    | Kill process or change PORT   |
| `No available video device`   | Headless environment  | Use machine with display      |
| `[WinError 10048]`            | Windows port conflict | Restart or change port        |
| `[Errno 98]`                  | Linux port in use     | `kill $(lsof -t -i:5555)`     |
| Firewall blocking             | Network restriction   | Allow Python through firewall |

### Quick Fixes

```bash
# Check what's using port 5555
# Linux/Mac:
lsof -i :5555

# Windows:
netstat -ano | findstr :5555

# Kill process on port (Linux/Mac)
kill $(lsof -t -i:5555)
```

---

## 🏆 Competition Ready

This AI has been tested and verified:

- ✅ 100% win rate vs random
- ✅ < 5 second move time
- ✅ Server compatible
- ✅ 15+ test suites passing
- ✅ Edge cases handled

**Server Code Status:**

---

## 📚 Documentation

- **[PROJECT_README.md](AI_Project/PROJECT_README.md)** - Detailed documentation
- **[QUICKSTART.md](AI_Project/QUICKSTART.md)** - Quick start guide
- **[Doc/AI140401_PF.pdf](AI_Project/Doc/AI140401_PF.pdf)** - Project specification

---

## 🎮 Game Rules

Ultimate Tic Tac Toe is played on a 3×3 grid of 3×3 boards:

1. **Basic Move:** Place mark in an empty cell
2. **Critical Rule:** Your cell position determines opponent's next board
3. **Win Condition:** Win 3 small boards in a row

📚 [Learn more on Wikipedia](https://en.wikipedia.org/wiki/Ultimate_tic-tac-toe)

---

## 📝 Requirements

- Python 3.8+
- pygame (optional, for GUI)

```bash
pip install -r AI_Project/req.txt
```
