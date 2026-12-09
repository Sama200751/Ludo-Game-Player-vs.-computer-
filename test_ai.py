# test_ai.py  (AI A - Member 5)
# Run with:  python -m unittest test_ai -v

import copy
import random
import unittest

from board import get_global_position, is_safe_zone
from game_logic import new_game, get_legal_moves, get_opponent
import ai_interface
from ai_interface import apply_move, get_winner, pass_turn, copy_state, WIN_SCORE
from ai_minimax import find_best_move, choose_move, minimax, alphabeta


def make_state(human, computer, current="computer"):
    state = new_game()
    state["pawns"]["human"] = list(human)
    state["pawns"]["computer"] = list(computer)
    state["current_player"] = current
    return state


def random_valid_state(rng):
    """Random legal-looking position (no self stacking, no overlapping pawns
    outside safe zones)."""
    while True:
        state = new_game()
        for player in ("human", "computer"):
            state["pawns"][player] = [rng.choice([-1, -1, rng.randint(0, 56)])
                                      for _ in range(4)]
        if is_valid(state):
            state["current_player"] = rng.choice(["human", "computer"])
            return state


def is_valid(state):
    seen = {}
    for player in ("human", "computer"):
        for steps in state["pawns"][player]:
            g = get_global_position(player, steps)
            if g is None or is_safe_zone(g):
                continue
            if g in seen:
                return False          # two pawns on one non-safe square
            seen[g] = player
    return True


class TestAI(unittest.TestCase):

    # 1
    def test_no_legal_moves(self):
        state = make_state([-1] * 4, [-1] * 4)
        move, value, _ = find_best_move(state, 3)
        self.assertIsNone(move)
        self.assertIsNone(choose_move(state, 3))

    # 1b: no legal move deeper in the tree must not crash (turn passes)
    def test_pass_inside_search(self):
        # Human is stuck in base; they will have no move at deeper levels.
        state = make_state([-1] * 4, [10, 20, -1, -1])
        for use_ab in (False, True):
            move, value, _ = find_best_move(state, 2, depth=4, use_alphabeta=use_ab)
            self.assertIn(move, [0, 1])

    # 2
    def test_single_legal_move(self):
        state = make_state([-1] * 4, [-1, -1, -1, 10])
        self.assertEqual(get_legal_moves(state, "computer", 3), [3])
        self.assertEqual(choose_move(state, 3), 3)

    # 3
    def test_multiple_legal_moves(self):
        state = make_state([-1] * 4, [5, 20, 30, -1])
        legal = get_legal_moves(state, "computer", 4)
        self.assertEqual(len(legal), 3)
        self.assertIn(choose_move(state, 4), legal)

    # 4  (Only the LAST pawn can make the winning move, so it is the only
    #     legal move; we check the search sees it as a win and chooses it.)
    def test_winning_move_is_chosen(self):
        state = make_state([10, -1, -1, -1], [56, 56, 56, 53])
        self.assertEqual(choose_move(state, 3, depth=2), 3)
        stats = {"nodes": 0, "prunes": 0, "future_dice": 3}
        value_mm = minimax(state, 1, 3, "computer", stats)
        value_ab = alphabeta(state, 1, 3, -float("inf"), float("inf"),
                             "computer", stats)
        self.assertEqual(value_mm, WIN_SCORE)     # win, 0 depth left
        self.assertEqual(value_ab, WIN_SCORE)
        # and the human winning is a big negative number for the computer
        state2 = make_state([56, 56, 56, 53], [10, -1, -1, -1], current="human")
        value = minimax(state2, 1, 3, "computer", stats)
        self.assertEqual(value, -WIN_SCORE)

    # 5
    def test_avoids_being_captured(self):
        # With blue human start 39 and green computer start 13, these steps
        # place the human at global 11 and computer pawn 0 at global 14.
        # The other computer pawn stays on the safe green start square, so
        # the search isolates the decision to save the threatened pawn.
        state = make_state([24, -1, -1, -1], [1, 0, -1, -1])
        self.assertEqual(get_global_position("computer", 1), 14)
        for use_ab in (False, True):
            move, _, _ = find_best_move(state, 3, depth=2, use_alphabeta=use_ab)
            self.assertEqual(move, 0)   # move the threatened pawn away

    # 5b: after moving the other pawn the threatened pawn IS captured
    def test_threat_is_real(self):
        state = make_state([24, -1, -1, -1], [1, 5, -1, -1])
        apply_move(state, "computer", 1, 3)       # move the safe pawn instead
        self.assertEqual(state["current_player"], "human")
        apply_move(state, "human", 0, 3)          # human lands on global 14
        self.assertEqual(state["pawns"]["computer"][0], -1)

    # 6
    def test_depth_limit(self):
        state = make_state([-1] * 4, [5, 20, 30, 40])
        legal = get_legal_moves(state, "computer", 4)
        _, _, stats1 = find_best_move(state, 4, depth=1, use_alphabeta=False)
        # root + one leaf per legal move, nothing deeper
        self.assertEqual(stats1["nodes"], 1 + len(legal))
        _, _, stats2 = find_best_move(state, 4, depth=2, use_alphabeta=False)
        self.assertGreater(stats2["nodes"], stats1["nodes"])
        with self.assertRaises(ValueError):
            find_best_move(state, 4, depth=0)

    # 7
    def test_alphabeta_prunes(self):
        state = make_state([3, 15, 30, -1], [5, 20, 33, 44])
        _, _, mm = find_best_move(state, 4, depth=5, use_alphabeta=False)
        _, _, ab = find_best_move(state, 4, depth=5, use_alphabeta=True)
        self.assertGreater(ab["prunes"], 0)
        self.assertLess(ab["nodes"], mm["nodes"])

    # 8
    def test_minimax_equals_alphabeta(self):
        rng = random.Random(1)
        for _ in range(300):
            state = random_valid_state(rng)
            dice = rng.randint(1, 6)
            depth = rng.randint(1, 4)
            fd = rng.randint(1, 6)
            a = find_best_move(state, dice, depth, False, fd)
            b = find_best_move(state, dice, depth, True, fd)
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[1], b[1])

    # 9
    def test_state_not_modified(self):
        rng = random.Random(2)
        for _ in range(100):
            state = random_valid_state(rng)
            before = copy.deepcopy(state)
            find_best_move(state, rng.randint(1, 6), 3, False)
            self.assertEqual(state, before)
            find_best_move(state, rng.randint(1, 6), 3, True)
            self.assertEqual(state, before)

    # 10
    def test_move_is_always_legal(self):
        rng = random.Random(3)
        for _ in range(300):
            state = random_valid_state(rng)
            dice = rng.randint(1, 6)
            move = choose_move(state, dice, depth=3)
            legal = get_legal_moves(state, state["current_player"], dice)
            if legal:
                self.assertIn(move, legal)
            else:
                self.assertIsNone(move)

    # extra: extra turn after a 6 keeps the same player MAX in the next level
    def test_extra_turn_after_six(self):
        state = make_state([-1] * 4, [-1, 10, -1, -1])
        child = copy_state(state)
        apply_move(child, "computer", 0, 6)
        self.assertEqual(child["current_player"], "computer")
        child2 = copy_state(state)
        apply_move(child2, "computer", 1, 3)
        self.assertEqual(child2["current_player"], "human")

    # extra: whole games, computer (AI) vs a random human, finish correctly
    def test_full_games_integration(self):
        rng = random.Random(4)
        for _ in range(5):
            state = new_game()
            state["current_player"] = "computer"
            for _turn in range(5000):
                player = state["current_player"]
                dice = rng.randint(1, 6)
                legal = get_legal_moves(state, player, dice)
                if not legal:
                    pass_turn(state, player, dice)
                    continue
                if player == "computer":
                    move = choose_move(state, dice, depth=3)
                    self.assertIn(move, legal)
                else:
                    move = rng.choice(legal)
                apply_move(state, player, move, dice)
                self.assertTrue(is_valid(state))
                if get_winner(state):
                    break
            self.assertIsNotNone(get_winner(state))


if __name__ == "__main__":
    print("Mock status:", ai_interface.USING_MOCK)
    unittest.main(verbosity=2)
