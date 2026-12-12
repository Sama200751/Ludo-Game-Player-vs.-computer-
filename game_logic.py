"""Canonical Ludo rules and mutable game-state API.

State shape: {"pawns": {"human": [4 steps], "computer": [4 steps]},
             "current_player": "human"|"computer", "dice": int|None,
             "winner": player|None}
Pawn steps are -1 in base, 0..50 on the shared track, 51..55 on
their private home lane, and 56 at home.
"""

from board import (BASE_POSITION, HOME_POSITION, get_global_position,
                   is_safe_zone, is_base, is_home)
from dice import roll_dice

PLAYERS = ("human", "computer")


def new_game():
    return {"pawns": {p: [BASE_POSITION] * 4 for p in PLAYERS},
            "current_player": "human", "dice": None, "winner": None}


def get_opponent(player):
    if player not in PLAYERS:
        raise ValueError("player must be 'human' or 'computer'")
    return "computer" if player == "human" else "human"


def copy_state(state):
    result = dict(state)
    result["pawns"] = {p: list(state["pawns"][p]) for p in PLAYERS}
    return result


def roll(state, fixed_value=None):
    state["dice"] = roll_dice(fixed_value)
    return state["dice"]


def get_new_steps(steps, dice):
    if not isinstance(dice, int) or not 1 <= dice <= 6 or is_home(steps):
        return None
    if is_base(steps):
        return 0 if dice == 6 else None
    destination = steps + dice
    return destination if destination <= HOME_POSITION else None


def is_self_stacking(player, pawns, pawn_index, new_steps):
    position = get_global_position(player, new_steps)
    if position is None or is_safe_zone(position):
        return False
    return any(i != pawn_index and steps == new_steps
               for i, steps in enumerate(pawns))


def get_legal_moves(state, player, dice):
    if player not in PLAYERS:
        raise ValueError("player must be 'human' or 'computer'")
    if state.get("winner") is not None:
        return []
    pawns = state["pawns"][player]
    moves = []
    for i, steps in enumerate(pawns):
        destination = get_new_steps(steps, dice)
        if destination is not None and not is_self_stacking(
                player, pawns, i, destination):
            moves.append(i)
    return moves


def get_winner(state):
    if state.get("winner") in PLAYERS:
        return state["winner"]
    for player in PLAYERS:
        if all(is_home(steps) for steps in state["pawns"][player]):
            return player
    return None


def _capture_at(state, player, steps):
    """Return True if at least one opponent pawn was captured."""
    position = get_global_position(player, steps)
    if position is None or is_safe_zone(position):
        return False
    opponent = get_opponent(player)
    captured = False
    for i, opponent_steps in enumerate(state["pawns"][opponent]):
        # Only shared-track pawns can be captured; home lanes are protected.
        if get_global_position(opponent, opponent_steps) == position:
            state["pawns"][opponent][i] = BASE_POSITION
            captured = True
    return captured

def _finish_turn(state, player, dice, extra=False):
    keep = dice == 6 or extra
    state["current_player"] = player if keep else get_opponent(player)

def apply_move(state, player, pawn_index, dice):
    """Apply a legal move in place and return the same state."""
    if state.get("winner") is not None:
        return state
    if pawn_index not in get_legal_moves(state, player, dice):
        raise ValueError("pawn_index is not a legal move for this roll")
    destination = get_new_steps(state["pawns"][player][pawn_index], dice)
    state["pawns"][player][pawn_index] = destination
    captured = _capture_at(state, player, destination)
    state["dice"] = dice
    state["winner"] = get_winner(state)
    if state["winner"] is None:
        _finish_turn(state, player, dice,
                     extra=captured or destination == HOME_POSITION)
    return state

def pass_turn(state, player, dice):
    """Pass after a roll with no legal moves; a six grants another roll."""
    if get_legal_moves(state, player, dice):
        raise ValueError("cannot pass a turn when a legal move exists")
    state["dice"] = dice
    _finish_turn(state, player, dice)
    return state
