"""Backward-compatible functional wrapper around :mod:`game_logic`.

Older coursework code used ``{"turn", "winner"}`` and expected apply_move
to return a copied state. New code should use the canonical mutable API in
game_logic.py.
"""

from game_logic import (new_game as _new_game, copy_state, get_legal_moves,
                        apply_move as _apply_move, pass_turn, get_winner)


def new_game(human=None, computer=None):
    state = _new_game()
    if human is not None:
        state["pawns"]["human"] = list(human)
    if computer is not None:
        state["pawns"]["computer"] = list(computer)
    state["turn"] = state.pop("current_player")
    return state


def _canonical(state):
    canonical = copy_state(state)
    canonical["current_player"] = state.get("current_player", state.get("turn", "human"))
    canonical.setdefault("dice", None)
    canonical.setdefault("winner", None)
    return canonical


def apply_move(state, pawn_index, dice):
    """Return a new state using the historical turn-based interface."""
    current = _canonical(state)
    player = current["current_player"]
    legal = get_legal_moves(current, player, dice)
    if pawn_index is None:
        # The legacy API also used None as an unconditional end-turn signal.
        # Retain that behavior here; the canonical API validates passes.
        if legal:
            current["current_player"] = player if dice == 6 else (
                "computer" if player == "human" else "human")
        else:
            pass_turn(current, player, dice)
    else:
        _apply_move(current, player, pawn_index, dice)
    result = copy_state(current)
    result["turn"] = result.pop("current_player")
    return result


def check_winner(state):
    return get_winner(_canonical(state))
