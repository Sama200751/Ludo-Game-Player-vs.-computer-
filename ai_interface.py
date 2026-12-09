"""Stable adapter between search code and the project's canonical modules."""

from board import get_global_position, is_safe_zone, HOME_POSITION
from game_logic import (get_legal_moves, get_new_steps, get_opponent,
                        copy_state, apply_move, get_winner, pass_turn)
from ai_eval import evaluate

WIN_SCORE = 10000
USING_MOCK = {name: False for name in (
    "copy_state", "apply_move", "get_winner", "pass_turn", "evaluate")}


if __name__ == "__main__":
    for name, is_mock in USING_MOCK.items():
        print(name, "->", "MOCK (temporary)" if is_mock else "REAL")
