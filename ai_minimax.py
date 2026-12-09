# ai_minimax.py  (AI A - Member 5)
#
# Minimax and Alpha-Beta Pruning for the Ludo computer player.
#
# Main function for the game:
#       pawn_index = choose_move(state, dice)
#
# How one "level" (ply) of the search tree works:
#   * state["current_player"] is the player who must move.
#   * If that player is the MAX player (the computer) we pick the HIGHEST value.
#   * Otherwise (the human, MIN) we pick the LOWEST value.
#
# About the dice (see AI_Integration_Guide.md, "Open decision 1"):
#   The real dice value is only known for the FIRST move (the root).
#   For every deeper level we ASSUME the dice shows `future_dice`
#   (default 3, the closest whole number to the average 3.5).
#   This is the "simplified search" mentioned in the project planning file.
#   It is NOT Expectiminimax and no chance nodes are used.

from game_logic import get_legal_moves
from ai_interface import (
    WIN_SCORE,
    copy_state,
    apply_move,
    pass_turn,
    get_winner,
    evaluate,
)

DEFAULT_DEPTH = 3         # how many moves ahead (both players together)
DEFAULT_FUTURE_DICE = 3   # dice value assumed for every level below the root


# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------

def make_child_state(state, player, pawn_index, dice):
    """Return a NEW state after `player` moves `pawn_index` with `dice`.
    The original state is never changed (we work on a copy)."""
    child = copy_state(state)
    child["dice"] = dice
    apply_move(child, player, pawn_index, dice)
    return child


def make_pass_state(state, player, dice):
    """Return a NEW state where `player` had no legal move (turn passes)."""
    child = copy_state(state)
    child["dice"] = dice
    pass_turn(child, player, dice)
    return child


def terminal_value(state, max_player, depth):
    """If the game is over return its score, otherwise None.

    A win is worth WIN_SCORE. `depth` is the remaining depth, so a win found
    EARLY (more depth left) is worth slightly more than a late win, and a
    loss found late is better than a loss found early.
    """
    winner = get_winner(state)
    if winner is None:
        return None
    if winner == max_player:
        return WIN_SCORE + depth
    return -WIN_SCORE - depth


def get_children(state, dice):
    """List all next states for the player to move, as (pawn_index, child).
    If there is no legal move the list has ONE entry with pawn_index None
    (the turn simply passes)."""
    player = state["current_player"]
    moves = get_legal_moves(state, player, dice)
    if len(moves) == 0:
        return [(None, make_pass_state(state, player, dice))]
    children = []
    for pawn_index in moves:
        children.append((pawn_index, make_child_state(state, player, pawn_index, dice)))
    return children


# ----------------------------------------------------------------------
# Minimax (no pruning)
# ----------------------------------------------------------------------

def minimax(state, depth, dice, max_player, stats):
    """Return the Minimax value of `state`.

    state      : game state (not modified)
    depth      : how many more levels to search (0 = stop and evaluate)
    dice       : dice value used by the player to move in this state
    max_player : "computer" (the player we want to win)
    stats      : dict, stats["nodes"] counts visited states
    """
    stats["nodes"] += 1

    value = terminal_value(state, max_player, depth)
    if value is not None:
        return value
    if depth == 0:
        return evaluate(state, max_player)

    is_max_turn = (state["current_player"] == max_player)
    if is_max_turn:
        best = -float("inf")
    else:
        best = float("inf")

    for pawn_index, child in get_children(state, dice):
        # Recursive call: the children are searched one level deeper.
        # From now on the dice is the assumed future dice.
        value = minimax(child, depth - 1, stats["future_dice"], max_player, stats)
        if is_max_turn:
            best = max(best, value)
        else:
            best = min(best, value)
    return best


# ----------------------------------------------------------------------
# Alpha-Beta Pruning
# ----------------------------------------------------------------------

def alphabeta(state, depth, dice, alpha, beta, max_player, stats):
    """Same result as minimax(), but skips branches that cannot matter.

    alpha : best value MAX can already guarantee on the path to this node
    beta  : best value MIN can already guarantee on the path to this node
    If alpha >= beta the rest of the children cannot change the final
    decision, so we stop looking at them (that is the "pruning").
    """
    stats["nodes"] += 1

    value = terminal_value(state, max_player, depth)
    if value is not None:
        return value
    if depth == 0:
        return evaluate(state, max_player)

    is_max_turn = (state["current_player"] == max_player)
    if is_max_turn:
        best = -float("inf")
    else:
        best = float("inf")

    for pawn_index, child in get_children(state, dice):
        value = alphabeta(child, depth - 1, stats["future_dice"],
                          alpha, beta, max_player, stats)
        if is_max_turn:
            best = max(best, value)
            alpha = max(alpha, best)      # MAX raises alpha
        else:
            best = min(best, value)
            beta = min(beta, best)        # MIN lowers beta
        if alpha >= beta:                 # pruning condition
            stats["prunes"] += 1
            break                         # skip the remaining children
    return best


# ----------------------------------------------------------------------
# Choosing the move (root of the search tree)
# ----------------------------------------------------------------------

def find_best_move(state, dice, depth=DEFAULT_DEPTH, use_alphabeta=True,
                   future_dice=DEFAULT_FUTURE_DICE):
    """Search and return (best_pawn_index, best_value, stats).

    state         : current game state. state["current_player"] is the player
                    who chooses (this player is MAX). Not modified.
    dice          : the REAL dice value just rolled
    depth         : search depth, at least 1
    use_alphabeta : True = Alpha-Beta, False = plain Minimax
    future_dice   : dice value assumed for all deeper levels

    best_pawn_index is None when there is no legal move.
    stats = {"nodes": ..., "prunes": ..., "future_dice": ...}
    """
    if depth < 1:
        raise ValueError("depth must be at least 1")

    stats = {"nodes": 1, "prunes": 0, "future_dice": future_dice}
    max_player = state["current_player"]
    legal_moves = get_legal_moves(state, max_player, dice)

    if len(legal_moves) == 0:
        return None, None, stats
    if len(legal_moves) == 1:
        # Only one choice: no need to search (value is not computed).
        return legal_moves[0], None, stats

    best_move = None
    best_value = -float("inf")
    alpha = -float("inf")
    beta = float("inf")

    for pawn_index in legal_moves:
        child = make_child_state(state, max_player, pawn_index, dice)
        child_depth = depth - 1
        value = terminal_value(child, max_player, child_depth)
        if value is not None:
            stats["nodes"] += 1
        elif use_alphabeta:
            value = alphabeta(child, child_depth, future_dice,
                              alpha, beta, max_player, stats)
        else:
            value = minimax(child, child_depth, future_dice, max_player, stats)

        # ">" (not ">=") keeps the FIRST best move when values are equal,
        # so Minimax and Alpha-Beta always choose the same pawn.
        if value > best_value:
            best_value = value
            best_move = pawn_index
        alpha = max(alpha, best_value)

    return best_move, best_value, stats


def choose_move(state, dice, depth=DEFAULT_DEPTH, use_alphabeta=True,
                future_dice=DEFAULT_FUTURE_DICE):
    """Simple entry point for the game: return the pawn index to move,
    or None if the player has no legal move."""
    move, _value, _stats = find_best_move(state, dice, depth, use_alphabeta,
                                          future_dice)
    return move
