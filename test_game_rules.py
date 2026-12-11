from game_rules import apply_move, get_auto_move


def new_game(human, computer):
    return {"pawns": {"human": human, "computer": computer},
            "turn": "human", "winner": None}


state = new_game([-1, -1, -1, -1], [-1, -1, -1, -1])
result = apply_move(state, 0, 6)
assert result["pawns"]["human"][0] == 0
assert result["turn"] == "human"
assert state["pawns"]["human"][0] == -1

state = new_game([2, -1, -1, -1], [31, -1, -1, -1])
result = apply_move(state, 0, 3)
assert result["pawns"]["computer"][0] == -1
assert result["turn"] == "human"

state = new_game([5, -1, -1, -1], [34, -1, -1, -1])
result = apply_move(state, 0, 3)
assert result["pawns"]["computer"][0] == 34
assert result["turn"] == "computer"

state = new_game([53, 10, -1, -1], [-1, -1, -1, -1])
result = apply_move(state, 0, 3)
assert result["pawns"]["human"][0] == 56
assert result["turn"] == "human"

state = new_game([-1, -1, -1, -1], [-1, -1, -1, -1])
assert apply_move(state, None, 3)["turn"] == "computer"
assert apply_move(state, None, 6)["turn"] == "human"

state = new_game([56, 56, 56, 53], [-1, -1, -1, -1])
assert apply_move(state, 3, 3)["winner"] == "human"

assert get_auto_move([2]) == 2
assert get_auto_move([0, 3]) is None
assert get_auto_move([]) is None

print("All tests passed")
