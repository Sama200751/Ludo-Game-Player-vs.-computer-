import tkinter as tk

#  GUI (A): board drawing, colors, pawns, animation  

Cell = 40
BOARD_SIZE = 15 * Cell
Colors = {"red": "#ce3d2d", "green": "#1cb65c",
          "yellow": "#f7d13b", "blue": "#2d95db"}
CORNERS = {"red": (0, 0), "green": (0, 9), "yellow": (9, 9), "blue": (9, 0)}

PLAYER_COLOR = {"human": "blue", "computer": "green"}
START_SQUARES = {"human": 39, "computer": 13}           # like board.py
SAFE_ZONES = [0, 8, 13, 21, 26, 34, 39, 47]             # like board.py

SHOW_NUMBERS = False   

TRACK = [
    (6, 1), (6, 2), (6, 3), (6, 4), (6, 5),
    (5, 6), (4, 6), (3, 6), (2, 6), (1, 6), (0, 6),
    (0, 7), (0, 8),
    (1, 8), (2, 8), (3, 8), (4, 8), (5, 8),
    (6, 9), (6, 10), (6, 11), (6, 12), (6, 13), (6, 14),
    (7, 14), (8, 14),
    (8, 13), (8, 12), (8, 11), (8, 10), (8, 9),
    (9, 8), (10, 8), (11, 8), (12, 8), (13, 8), (14, 8),
    (14, 7), (14, 6),
    (13, 6), (12, 6), (11, 6), (10, 6), (9, 6),
    (8, 5), (8, 4), (8, 3), (8, 2), (8, 1), (8, 0),
    (7, 0), (6, 0),
]
assert len(TRACK) == 52

HOME_PATHS = {
    "red":    [(7, i) for i in range(1, 6)],
    "yellow": [(7, 14 - i) for i in range(1, 6)],
    "green":  [(i, 7) for i in range(1, 6)],
    "blue":   [(14 - i, 7) for i in range(1, 6)],
}
CENTER = (7, 7)
# added at 2:24pm 9/12
#edited at 2:17pm 10/12
HOME_SPOTS = {
    "red":    [(6.85, 6.7), (7.15, 6.7), (6.55, 6.65), (7.45, 6.65)],
    "green":  [(6.4, 7.0), (6.75, 7.0), (6.55, 6.65), (6.55, 7.35)],
    "yellow": [(6.85, 8.3), (7.15, 8.3), (6.55, 8.35), (7.45, 8.35)],
    "blue":   [(8.6, 7.0), (8.25, 7.0), (8.45, 6.65), (8.45, 7.35)],
}

START_CELLS = {
    "red": TRACK[0], "green": TRACK[13],
    "yellow": TRACK[26], "blue": TRACK[39],
}
STAR_CELLS = [TRACK[i] for i in SAFE_ZONES
              if i not in (0, 13, 26, 39)]

def cell_center(row, col):
    #edited at 2:34pm 9/12
    return int(col * Cell + Cell / 2), int(row * Cell + Cell / 2)

def base_slot(color, number):
    r0, c0 = CORNERS[color]
    slots = [(r0 + 2, c0 + 2), (r0 + 2, c0 + 3),
             (r0 + 3, c0 + 2), (r0 + 3, c0 + 3)]
    return slots[number - 1]


def position_to_cell(player, steps, pawn_index):
    color = PLAYER_COLOR[player]
    if steps == -1:
        return base_slot(color, pawn_index + 1)
    if steps == 56:
        #edited at 2:26pm 9/12
        return HOME_SPOTS[color][pawn_index]
    if steps >= 51:
        return HOME_PATHS[color][steps - 51]
    return TRACK[(START_SQUARES[player] + steps) % 52]


def to_pieces(state):
    pieces = []
    for player, pawns in state["pawns"].items():
        for i, steps in enumerate(pawns):
            r, c = position_to_cell(player, steps, i)
            pieces.append((r, c, PLAYER_COLOR[player], i + 1))
    return pieces


def _rect(c, row, col, fill):
    c.create_rectangle(col * Cell, row * Cell, (col + 1) * Cell,
                       (row + 1) * Cell, fill=fill, outline="#444")


def draw_board(c):
    # cross-shaped track
    for r in range(15):
        for col in range(15):
            if (r < 6 or r > 8) and (col < 6 or col > 8):
                continue
            _rect(c, r, col, "white")

    # base areas
    for color, (r0, c0) in CORNERS.items():
        c.create_rectangle(c0 * Cell, r0 * Cell, (c0 + 6) * Cell,
                           (r0 + 6) * Cell, fill=Colors[color], outline="#444")
        c.create_rectangle((c0 + 1) * Cell, (r0 + 1) * Cell,
                           (c0 + 5) * Cell, (r0 + 5) * Cell,
                           fill="white", outline="#444")
        for n in range(1, 5):
            x, y = cell_center(*base_slot(color, n))
            c.create_oval(x - 15, y - 15, x + 15, y + 15,
                          fill="#f0f0f0", outline="#bbb")

    # home paths
    for color, cells in HOME_PATHS.items():
        for (r, col) in cells:
            _rect(c, r, col, Colors[color])

    # start squares (safe): white star
    for color, (r, col) in START_CELLS.items():
        _rect(c, r, col, Colors[color])
        x, y = cell_center(r, col)
        c.create_text(x, y, text="\u2605", font=("Arial", 18), fill="white")

    # other safe squares: gray star
    for (r, col) in STAR_CELLS:
        _rect(c, r, col, "#8a8a8a")
        x, y = cell_center(r, col)
        c.create_text(x, y, text="\u2605", font=("Arial", 18), fill="#ffffff")
        
    # center triangles
    m = 7.5 * Cell
    a, b = 6 * Cell, 9 * Cell
    tri = {"red": (a, a, a, b), "green": (a, a, b, a),
           "yellow": (b, a, b, b), "blue": (a, b, b, b)}
    for color, (x1, y1, x2, y2) in tri.items():
        c.create_polygon(x1, y1, x2, y2, m, m,
                         fill=Colors[color], outline="#444")


_STACK_OFFSETS = [
    (-9, -9), (9, -9), (-9, 9), (9, 9),
    (0, -11), (11, 0), (0, 11), (-11, 0),
]

#draw a pawn at row, col with color and number
def draw_pawn(c, row, col, color, number, offset=(0, 0), radius=12):
    x, y = cell_center(row, col)
    x += offset[0]
    y += offset[1]
    c.create_oval(x - radius, y - radius, x + radius, y + radius,
                  fill=Colors[color], outline="black", width=2)
    if SHOW_NUMBERS:
        c.create_text(x, y, text=str(number), fill="white",
                      font=("Arial", 10 if radius < 12 else 12, "bold"))

#collect pawns at the same cell and draw them with offsets if needed
def draw_pawns(c, pieces):
    groups = {}
    for pawn in pieces:
        groups.setdefault((pawn[0], pawn[1]), []).append(pawn)
    for (row, col), pawns in groups.items():
        in_triangle = (row != int(row)) or (col != int(col))
        if in_triangle:
            for (r, cc, color, number) in pawns:
                draw_pawn(c, r, cc, color, number, radius=7)
        elif len(pawns) == 1:
            draw_pawn(c, *pawns[0])
        else:
            for k, (r, cc, color, number) in enumerate(
                    pawns[:len(_STACK_OFFSETS)]):
                draw_pawn(c, r, cc, color, number,
                          offset=_STACK_OFFSETS[k], radius=8)

#draw the board and pawns based on the game state
def draw(c, state):
  
    pieces = to_pieces(state) if isinstance(state, dict) else state
    c.delete("all")
    draw_board(c)
    draw_pawns(c, pieces)

#animate a pawn moving from its current position to the target steps
def animate_move(root, c, state, player, pawn_index, target_steps,
                 on_done=None, delay=250):
   
    old = state["pawns"][player][pawn_index]
    if old == -1:
        seq = [target_steps]
    else:
        seq = list(range(old + 1, target_steps + 1))

    visual = {**state,
              "pawns": {p: list(v) for p, v in state["pawns"].items()}}

    def step():
        if not seq:
            if on_done:
                on_done()
            return
        visual["pawns"][player][pawn_index] = seq.pop(0)
        draw(c, visual)
        root.after(delay, step)

    step()


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Ludo - board view demo")
    root.resizable(False, False)

    canvas = tk.Canvas(root, width=BOARD_SIZE, height=BOARD_SIZE)
    canvas.pack()

    game = {"pawns": {"human": [-1] * 4, "computer": [-1] * 4},
            "current_player": "human", "dice": None}
    draw(canvas, game)

    def test_animation():
        btn.config(state="disabled")

        def finish():
            game["pawns"]["human"][0] = 12
            btn.config(state="normal")

        animate_move(root, canvas, game, "human", 0, 12, on_done=finish)

    btn = tk.Button(root, text="Test animation", command=test_animation)
    btn.pack(pady=5)
    root.mainloop()