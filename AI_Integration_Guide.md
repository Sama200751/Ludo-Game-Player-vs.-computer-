# AI and game integration

## Current module ownership

- `board.py`: shared board constants and track-position helpers.
- `dice.py`: random dice roll (or a validated fixed value for deterministic play).
- `game_logic.py`: the canonical state, legal moves, captures, exact home entry,
  safe zones, extra turns, pass turns, and winner detection.
- `ai_eval.py`: heuristic evaluation (AI B / Member 6 responsibility).
- `ai_interface.py`: stable imports between the search and game modules.
- `ai_minimax.py`: Minimax with optional Alpha-Beta pruning (AI A).
- `main.py`: Tkinter game loop; humans select a legal pawn and the computer
  uses `choose_move`.
- `DrawTheBoard.py`: board rendering and move animation.
- `game_rules.py`: compatibility wrapper for the older immutable `turn` API.

## State contract

```python
{
    "pawns": {"human": [-1, -1, -1, -1],
              "computer": [-1, -1, -1, -1]},
    "current_player": "human",  # or "computer"
    "dice": None,                # or 1..6
    "winner": None,              # or player name
}
```

Pawn positions use `-1` for base, `0..50` for the shared track, `51..55` for
the pawn's private home lane, and `56` for home. `get_legal_moves` returns pawn
indices 0..3. `apply_move` and `pass_turn` update the supplied state in place.
`copy_state` deep-copies both pawn lists. Search must leave the real game state
unchanged.

## Computer turn

```python
from ai_minimax import choose_move
from game_logic import get_legal_moves, apply_move, pass_turn

dice = roll(state)
legal = get_legal_moves(state, "computer", dice)
if legal:
    pawn_index = choose_move(state, dice, depth=3)
    apply_move(state, "computer", pawn_index, dice)
else:
    pass_turn(state, "computer", dice)
```

The search uses the rolled die at its root. Deeper plies assume `future_dice=3`
instead of modeling dice probabilities. This is the documented simplified
Minimax model, not Expectiminimax. A six keeps the same player, including when
there is no legal move. `WIN_SCORE` is 10,000; heuristic scores stay below it.

## Evaluation

`evaluate(state, max_player)` returns a positive score when the position is
good for `max_player` and a negative score when it is bad. It compares both
sides' progress, rewards exiting base, safe-square occupancy, home progress,
and capture chances, and penalizes pawns that can be captured. It does not
mutate the state. The current constants are documented at the top of
`ai_eval.py` so they can be tuned without changing Minimax.

## Run

```powershell
py main.py
py -m unittest test_ai test_game_rules -v
py ai_interface.py
```

`game_rules.py` exists only to keep earlier code using `turn` and a returned
copy working. New modules should import the canonical functions from
`game_logic.py`.
