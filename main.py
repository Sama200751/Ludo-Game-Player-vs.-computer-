
import tkinter as tk

from game_logic import (new_game, get_legal_moves, apply_move as rules_apply,
                        pass_turn as rules_pass, copy_state, get_winner)
from ai_minimax import choose_move
from gui_input import LudoGUI


def apply_move(state, player, pawn_index, dice):
    rules_apply(state, player, pawn_index, dice)
    return state


def pass_turn(state):
    rules_pass(state, state["current_player"], state["dice"])
    return state


def choose_ai_move(state):
    return choose_move(state, state["dice"], depth=3)


def main():
    root = tk.Tk()
    LudoGUI(
        root,
        new_game(),
        get_legal_moves=get_legal_moves,
        apply_move=apply_move,
        copy_state=copy_state,
        choose_ai_move=choose_ai_move,
        pass_turn=pass_turn,
        check_winner=get_winner,
    )
    root.mainloop()


if __name__ == "__main__":
    main()