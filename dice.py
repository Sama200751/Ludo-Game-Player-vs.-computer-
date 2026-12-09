"""Dice rolling helper."""

import random


def roll_dice(fixed_value=None):
    if fixed_value is not None:
        if not isinstance(fixed_value, int) or not 1 <= fixed_value <= 6:
            raise ValueError("fixed_value must be an integer from 1 to 6")
        return fixed_value
    return random.randint(1, 6)
