import tkinter as tk
import random
from DrawTheBoard import draw, animate_move, cell_center, position_to_cell, Cell

class LudoGUI:

    def __init__(self, root, state, get_legal_moves,
                 apply_move, copy_state, choose_ai_move,
                 pass_turn, check_winner):

        self.root = root
        self.state = state

        self.get_legal_moves = get_legal_moves
        self.apply_move = apply_move
        self.copy_state = copy_state
        self.choose_ai_move = choose_ai_move
        self.pass_turn = pass_turn
        self.check_winner = check_winner

        self.legal_moves = []
        self.busy = False

        root.title("Ludo Game")
        root.resizable(False, False)

        # Main frame
        main = tk.Frame(root)
        main.pack(padx=10, pady=10)

        # Board
        self.canvas = tk.Canvas(
            main,
            width=15 * 40,
            height=15 * 40
        )
        self.canvas.grid(row=0, column=0)

        # Control panel
        controls = tk.Frame(main, padx=15)
        controls.grid(row=0, column=1, sticky="n")

        # Current player
        self.turn_label = tk.Label(
            controls,
            text="Current Player: Human",
            font=("Arial", 14, "bold")
        )
        self.turn_label.pack(pady=10)

        # Dice
        self.dice_label = tk.Label(
            controls,
            text="Dice: -",
            font=("Arial", 18)
        )
        self.dice_label.pack(pady=10)

        # Roll button
        self.roll_button = tk.Button(
            controls,
            text="Roll Dice",
            command=self.roll_dice,
            width=15
        )
        self.roll_button.pack(pady=10)

        # Pawn selection
        tk.Label(
            controls,
            text="Select a Pawn",
            font=("Arial", 12, "bold")
        ).pack(pady=5)

        self.pawn_buttons = []

        for i in range(4):
            button = tk.Button(
                controls,
                text=f"Pawn {i + 1}",
                width=15,
                state="disabled",
                command=lambda index=i: self.select_pawn(index)
            )

            button.pack(pady=3)
            self.pawn_buttons.append(button)

        # Game messages
        self.message_label = tk.Label(
            controls,
            text="Welcome to Ludo!",
            wraplength=180,
            font=("Arial", 11)
        )
        self.message_label.pack(pady=20)

        draw(self.canvas, self.state)
        self.update_interface()

    # Update labels and buttons
    def update_interface(self):

        player = self.state["current_player"]

        self.turn_label.config(
            text=f"Current Player: {player.capitalize()}"
        )

        dice = self.state["dice"]

        self.dice_label.config(
            text=f"Dice: {dice if dice is not None else '-'}"
        )

        can_roll = (
            player == "human"
            and dice is None
            and not self.busy
        )

        self.roll_button.config(
            state="normal" if can_roll else "disabled"
        )

        for i, button in enumerate(self.pawn_buttons):

            can_select = (
                player == "human"
                and i in self.legal_moves
                and dice is not None
                and not self.busy
            )

            button.config(
                state="normal" if can_select else "disabled"
            )

    # Roll dice
    def roll_dice(self):

        if self.busy or self.state["dice"] is not None:
            return

        if self.state["current_player"] != "human":
            return

        dice = random.randint(1, 6)
        self.state["dice"] = dice

        self.message_label.config(
            text=f"You rolled {dice}!"
        )

        self.legal_moves = self.get_legal_moves(
            self.state, "human", dice
        )

        self.update_interface()

        if not self.legal_moves:
            self.message_label.config(
                text="No legal moves!"
            )
            self.finish_no_moves()

    # Select pawn
    def select_pawn(self, pawn_index):

        if pawn_index not in self.legal_moves:
            return

        if self.busy:
            return

        self.execute_move("human", pawn_index)

    # Execute move
    def execute_move(self, player, pawn_index):

        self.busy = True
        self.update_interface()

        old_state = self.state

        new_state = self.apply_move(
            self.copy_state(old_state),
            player,
            pawn_index,
            old_state["dice"]
        )

        target_steps = new_state["pawns"][player][pawn_index]

        def finish_animation():

            self.state = new_state

            draw(self.canvas, self.state)

            self.busy = False
            self.legal_moves = []

            winner = self.check_winner(self.state)

            if winner:
                self.message_label.config(
                    text=f"{winner.upper()} WINS!"
                )
                self.roll_button.config(state="disabled")

                for button in self.pawn_buttons:
                    button.config(state="disabled")

                return

            self.update_interface()

            if self.state["current_player"] == "computer":
                self.message_label.config(
                    text="Computer's turn..."
                )
                self.root.after(700, self.computer_turn)

            else:
                self.message_label.config(
                    text="Your turn! Roll the dice."
                )

        animate_move(
            self.root,
            self.canvas,
            old_state,
            player,
            pawn_index,
            target_steps,
            on_done=finish_animation
        )

    # Pass turn if no legal moves
    def finish_no_moves(self):

        self.state = self.pass_turn(
            self.copy_state(self.state)
        )

        self.legal_moves = []
        self.update_interface()

        if self.state["current_player"] == "computer":
            self.root.after(700, self.computer_turn)

        else:
            self.message_label.config(
                text="Your turn! Roll again."
            )

    # Computer turn
    def computer_turn(self):

        if self.state["current_player"] != "computer":
            return

        if self.busy:
            return

        self.busy = True
        self.update_interface()

        dice = random.randint(1, 6)
        self.state["dice"] = dice

        self.dice_label.config(
            text=f"Dice: {dice}"
        )

        self.message_label.config(
            text=f"Computer rolled {dice}"
        )

        self.root.update_idletasks()

        self.legal_moves = self.get_legal_moves(
            self.state, "computer", dice
        )

        if not self.legal_moves:

            self.busy = False
            self.message_label.config(
                text="Computer has no legal moves."
            )
            self.finish_no_moves()
            return

        pawn_index = self.choose_ai_move(self.state)

        self.busy = False

        if pawn_index not in self.legal_moves:
            self.message_label.config(
                text="Invalid AI move!"
            )
            self.finish_no_moves()
            return

        self.message_label.config(
            text=f"Computer moves Pawn {pawn_index + 1}"
        )

        self.execute_move("computer", pawn_index)

#  Real Ludo look

PIPS = {
    1: [(1, 1)],
    2: [(0, 0), (2, 2)],
    3: [(0, 0), (1, 1), (2, 2)],
    4: [(0, 0), (2, 0), (0, 2), (2, 2)],
    5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)],
    6: [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2)],
}

BOARD = 15 * Cell
BG = "#1f3a93"          # blue background


class RealLudoGUI:
    def __init__(self, root, state, get_legal_moves, apply_move,
                 copy_state, choose_ai_move, pass_turn, check_winner):
        self.root = root
        self.state = state
        self.get_legal_moves = get_legal_moves
        self.apply_move = apply_move
        self.copy_state = copy_state
        self.choose_ai_move = choose_ai_move
        self.pass_turn = pass_turn
        self.check_winner = check_winner

        self.legal_moves = []
        self.busy = False
        self.game_over = False

        root.title("Ludo")
        root.resizable(False, False)
        root.configure(bg=BG)

        # board (white frame around it)
        self.canvas = tk.Canvas(root, width=BOARD, height=BOARD, bg=BG,
                                highlightthickness=4,
                                highlightbackground="white")
        self.canvas.pack(padx=14, pady=(14, 0))

        # bottom bar: dice + message
        bar = tk.Frame(root, height=110, bg=BG)
        bar.pack(fill="x", pady=6)
        self.dice_canvas = tk.Canvas(bar, width=90, height=90, bg=BG,
                                     highlightthickness=0, cursor="hand2")
        self.dice_canvas.pack(side="left", padx=25)
        self.message = tk.Label(bar, text="", font=("Arial", 16, "bold"),
                                anchor="w", bg=BG, fg="white")
        self.message.pack(side="left", padx=10)

        self.canvas.bind("<Button-1>", self.on_board_click)
        self.dice_canvas.bind("<Button-1>", lambda e: self.roll_dice())
        draw(self.canvas, self.state)
        self.show_dice(None)
        self.say("Your turn: click the dice")

    # ---------------------------------------------------------- dice
    def _round_rect(self, c, x1, y1, x2, y2, r, fill, outline="", width=1):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
               x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
               x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        c.create_polygon(pts, smooth=True, fill=fill,
                         outline=outline, width=width)

    def show_dice(self, value):
        d = self.dice_canvas
        d.delete("all")
        # shadow
        self._round_rect(d, 10, 10, 86, 86, 14, "#0d1b4a")
        # ivory body
        self._round_rect(d, 4, 4, 80, 80, 14, "#f3ecd8",
                         outline="#222", width=3)
        if value is None:
            d.create_text(42, 42, text="ROLL", font=("Arial", 14, "bold"),
                          fill="#999")
            return
        for cx, cy in PIPS[value]:
            x, y = 16 + cx * 26, 16 + cy * 26
            color = "#c0281c" if value == 1 else "#111"
            d.create_oval(x - 7, y - 7, x + 7, y + 7,
                          fill=color, outline="")

    def animate_dice(self, final_value, on_done, frames=9):
        def tick(n):
            if n == 0:
                self.show_dice(final_value)
                on_done()
                return
            self.show_dice(random.randint(1, 6))
            self.root.after(70, lambda: tick(n - 1))
        tick(frames)

    def say(self, text):
        self.message.config(text=text)

    # ---------------------------------------------------------- board
    def refresh(self, highlight=False):
        draw(self.canvas, self.state)
        if highlight:
            for i in self.legal_moves:
                r, c = position_to_cell(
                    "human", self.state["pawns"]["human"][i], i)
                x, y = cell_center(r, c)
                self.canvas.create_oval(x - Cell / 2, y - Cell / 2,
                                        x + Cell / 2, y + Cell / 2,
                                        outline="black", width=3,
                                        dash=(4, 2))

    # ---------------------------------------------------------- human
    def roll_dice(self):
        if (self.busy or self.game_over or self.legal_moves
                or self.state["current_player"] != "human"
                or self.state["dice"] is not None):
            return
        self.busy = True
        value = random.randint(1, 6)
        self.say("Rolling...")

        def after():
            self.state["dice"] = value
            legal = self.get_legal_moves(self.state, "human", value)
            if not legal:
                self.say("Rolled %d: no legal move" % value)
                self.root.after(1000, self.finish_no_moves)
                return
            if len(legal) == 1:
                # only one possible pawn: move it automatically
                self.legal_moves = []
                self.say("Rolled %d: moving your only pawn" % value)
                self.root.after(250, lambda: self.execute_move("human", legal[0]))
                return
            self.legal_moves = list(legal)
            self.busy = False
            self.refresh(highlight=True)
            self.say("Rolled %d: click a pawn" % value)

        self.animate_dice(value, after)
    def on_board_click(self, event):
        if self.busy or not self.legal_moves:
            return
        for i in self.legal_moves:
            r, c = position_to_cell(
                "human", self.state["pawns"]["human"][i], i)
            x, y = cell_center(r, c)
            if ((event.x - x) ** 2 + (event.y - y) ** 2) ** 0.5 <= Cell / 2:
                self.legal_moves = []
                self.execute_move("human", i)
                return

    # ---------------------------------------------------------- moves
    def execute_move(self, player, pawn_index):
        self.busy = True
        old_state = self.state
        self.refresh()
        new_state = self.apply_move(self.copy_state(old_state), player,
                                    pawn_index, old_state["dice"])
        target = new_state["pawns"][player][pawn_index]

        def finished():
            self.state = new_state
            self.state["dice"] = None
            self.legal_moves = []
            self.refresh()
            winner = self.check_winner(self.state)
            if winner:
                self.game_over = True
                self.say("%s WINS!" % winner.upper())
                return
            self.busy = False
            if self.state["current_player"] == "computer":
                self.say("Computer's turn...")
                self.root.after(800, self.computer_turn)
            else:
                self.say("Your turn: click the dice")

        animate_move(self.root, self.canvas, old_state, player,
                     pawn_index, target, on_done=finished)

    def finish_no_moves(self):
        self.state = self.pass_turn(self.copy_state(self.state))
        self.state["dice"] = None
        self.legal_moves = []
        self.busy = False
        self.refresh()
        if self.state["current_player"] == "computer":
            self.say("Computer's turn...")
            self.root.after(800, self.computer_turn)
        else:
            self.say("Your turn: click the dice")

    # ---------------------------------------------------------- computer
    def computer_turn(self):
        if (self.busy or self.game_over
                or self.state["current_player"] != "computer"):
            return
        self.busy = True
        value = random.randint(1, 6)
        self.say("Computer is rolling...")

        def after():
            self.state["dice"] = value
            legal = self.get_legal_moves(self.state, "computer", value)
            if not legal:
                self.say("Computer rolled %d: no legal move" % value)
                self.root.after(1000, self.finish_no_moves)
                return
            pawn = self.choose_ai_move(self.state)
            if pawn not in legal:
                pawn = legal[0]
            self.say("Computer rolled %d" % value)
            self.root.after(600, lambda: self.execute_move("computer", pawn))
        self.animate_dice(value, after)


# Use the real-Ludo look. Delete this line to go back to the old side-panel GUI.
LudoGUI = RealLudoGUI