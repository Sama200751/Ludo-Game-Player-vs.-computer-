"""Heuristic state evaluation for the Ludo computer player.

Scores are from ``max_player``'s point of view. Keep all non-terminal scores
far below ai_interface.WIN_SCORE (10,000).
"""

from board import HOME_POSITION, get_global_position, is_safe_zone
from game_logic import get_opponent, get_legal_moves, get_new_steps

HOME_BONUS = 120
LEFT_BASE_BONUS = 12
SAFE_ZONE_BONUS = 9
THREAT_PENALTY = 22
CAPTURE_OPPORTUNITY_BONUS = 14
HOME_APPROACH_WEIGHT = 0.8


def _side_score(state, player):
    opponent = get_opponent(player)
    score = 0.0
    pawns = state["pawns"][player]
    enemy_pawns = state["pawns"][opponent]

    for index, steps in enumerate(pawns):
        if steps < 0:  # in base
            continue
        if steps == HOME_POSITION:
            score += HOME_BONUS
            continue

        score += LEFT_BASE_BONUS + steps
        # Progress in the private lane is strategically valuable because fewer
        # dice outcomes can prevent a pawn from reaching exact home.
        if steps > 40:
            score += (steps - 40) * HOME_APPROACH_WEIGHT

        global_position = get_global_position(player, steps)
        if global_position is None:
            continue
        if is_safe_zone(global_position):
            score += SAFE_ZONE_BONUS
        else:
            # A threat exists only when the opponent has an actually legal die
            # value and can land on this exact shared-track square.
            threatened = False
            for die in range(1, 7):
                for enemy_index in get_legal_moves(state, opponent, die):
                    enemy_destination = get_new_steps(enemy_pawns[enemy_index], die)
                    if get_global_position(opponent, enemy_destination) == global_position:
                        threatened = True
                        break
                if threatened:
                    break
            if threatened:
                score -= THREAT_PENALTY

            # Reward chances to capture an enemy on the next roll.
            can_capture = False
            for die in range(1, 7):
                destination = get_new_steps(steps, die)
                if destination is None:
                    continue
                landing = get_global_position(player, destination)
                if landing is None or is_safe_zone(landing):
                    continue
                if any(get_global_position(opponent, enemy_steps) == landing
                       for enemy_steps in enemy_pawns):
                    can_capture = True
                    break
            if can_capture:
                score += CAPTURE_OPPORTUNITY_BONUS
    return score


def evaluate(state, max_player):
    """Return a bounded heuristic score from ``max_player``'s perspective."""
    if max_player not in ("human", "computer"):
        raise ValueError("max_player must be 'human' or 'computer'")
    winner = state.get("winner")
    if winner is None:
        for player in ("human", "computer"):
            if all(steps == HOME_POSITION for steps in state["pawns"][player]):
                winner = player
                break
    if winner is not None:
        return 9000 if winner == max_player else -9000
    return _side_score(state, max_player) - _side_score(state, get_opponent(max_player))
