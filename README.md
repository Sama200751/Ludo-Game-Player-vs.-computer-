# Ludo Game: Player vs Computer

A Python implementation of the classic Ludo board game with a graphical user interface (GUI) and a computer opponent powered by a minimax-based AI.

## Features

- Graphical Ludo board and pawn rendering
- Dice rolling and turn management
- Player-versus-computer gameplay
- AI move selection using Minimax and evaluation logic
- Game rules and legal-move handling
- Automated tests for AI and game rules

## Project Structure

```text
Ludo Game/
├── main.py                  # Application entry point
├── gui_input.py             # GUI and player interaction
├── DrawTheBoard.py          # Board and pawn drawing
├── game_logic.py            # Game state and move logic
├── game_rules.py            # Rule checks
├── board.py                 # Board data and layout
├── dice.py                  # Dice functionality
├── ai_interface.py          # AI integration interface
├── ai_minimax.py            # Minimax AI
├── ai_eval.py               # AI position evaluation
├── test_ai.py               # AI tests
├── test_game_rules.py       # Game rule tests
├── AI_Integration_Guide.md  # AI integration notes
├── run.bat                  # Windows double-click launcher
└── README.md                # Project documentation
```

## Requirements

- Windows, or another environment capable of running Python and Tkinter
- Python 3 installed
- Tkinter available with your Python installation

## Run the Game

### Windows (Double Click)

Double-click `run.bat` in the project folder.

### From Terminal

Open a terminal in the project folder and run:

```bash
python main.py
```

## Run Tests

From the project folder, run:

```bash
python -m unittest test_ai test_game_rules -v
```

## Notes

- Keep the Python files in the same project folder unless you update the import paths.
- The game starts from `main.py`.
- `run.bat` launches the game using the Python executable available on your PATH.

## Project

Repository: https://github.com/Sama200751/Ludo-Game-Player-vs.-computer-
