import tkinter as tk
from DrawTheBoard import draw, Cell

# change these numbers to test any situation
# -1 = base, 0..50 = track, 51..55 = home path, 56 = home (inside triangle)
state = {
    "pawns": {
        "human":    [56, 56, 56, 56],     # blue
        "computer": [56, 56, 56, 56],     # green
    },
    "current_player": "human",
    "dice": None,
}

root = tk.Tk()
root.title("Home test")
canvas = tk.Canvas(root, width=15 * Cell, height=15 * Cell)
canvas.pack()
draw(canvas, state)

# buttons to try different counts of blue pawns at home
def set_blue(n):
    state["pawns"]["human"] = [56] * n + [-1] * (4 - n)
    draw(canvas, state)

bar = tk.Frame(root)
bar.pack(pady=5)
for n in range(1, 5):
    tk.Button(bar, text="%d blue home" % n,
              command=lambda n=n: set_blue(n)).pack(side="left", padx=3)

root.mainloop()