from board import (BASE_POSITION, HOME_POSITION,
                   get_global_position, is_safe_zone)


def copy_state(state):
    return {
        "pawns": {
            "human": list(state["pawns"]["human"]),
            "computer": list(state["pawns"]["computer"])
        },
        "turn": state["turn"],
        "winner": state["winner"]
    }


def get_opponent(player):
    if player == "human":
        return "computer"
    return "human"


def capture(state, player, steps):
    position = get_global_position(player, steps)

    if position is None or is_safe_zone(position):
        return False

    captured = False
    opponent = get_opponent(player)
    for i in range(4):
        opponent_steps = state["pawns"][opponent][i]
        if get_global_position(opponent, opponent_steps) == position:
            state["pawns"][opponent][i] = BASE_POSITION
            captured = True
    return captured


def check_winner(state):
    for player in ["human", "computer"]:
        if all(steps == HOME_POSITION for steps in state["pawns"][player]):
            return player
    return None


def get_auto_move(legal_moves):
    if len(legal_moves) == 1:
        return legal_moves[0]
    return None


def apply_move(state, pawn_index, dice):
    new_state = copy_state(state)

    if new_state["winner"] is not None:
        return new_state

    player = new_state["turn"]
    extra_turn = dice == 6

    if pawn_index is not None:
        steps = new_state["pawns"][player][pawn_index]

        if steps == BASE_POSITION:
            new_steps = 0
        else:
            new_steps = steps + dice

        new_state["pawns"][player][pawn_index] = new_steps

        if capture(new_state, player, new_steps):
            extra_turn = True

        if new_steps == HOME_POSITION:
            extra_turn = True

        new_state["winner"] = check_winner(new_state)

    if new_state["winner"] is None and not extra_turn:
        new_state["turn"] = get_opponent(player)

    return new_state
