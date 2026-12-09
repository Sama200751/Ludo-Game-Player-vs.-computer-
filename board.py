"""Board constants and position helpers shared by game logic, AI and GUI."""

BASE_POSITION = -1
HOME_POSITION = 56
TRACK_LENGTH = 52

# Absolute track squares, matching the coordinates in DrawTheBoard.py.
# Match the four colored bases drawn by DrawTheBoard.py. Human is blue and
# computer is green; the other two starts remain valid colored safe squares.
START_SQUARES = {"human": 39, "computer": 13}
SAFE_ZONES = frozenset((0, 8, 13, 21, 26, 34, 39, 47))


def is_base(steps):
    return steps == BASE_POSITION


def is_home(steps):
    return steps == HOME_POSITION


def get_global_position(player, steps):
    """Return the shared-track index, or None outside the shared track."""
    if steps is None or steps < 0 or steps >= 51:
        return None
    return (START_SQUARES[player] + steps) % TRACK_LENGTH


def is_safe_zone(global_position):
    return global_position in SAFE_ZONES
