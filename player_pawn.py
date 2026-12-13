from dataclasses import dataclass, field
from board import (
    BASE_POSITION, HOME_POSITION, START_SQUARES,
    get_global_position, is_safe_zone, is_base, is_home
)

# local helper, so we do not depend on board.py having it
HOME_PATH_START = 51


def is_in_home_path(steps):
    return HOME_PATH_START <= steps < HOME_POSITION


@dataclass
class Pawn:
    pawn_id: str
    player_id: str
    steps: int = BASE_POSITION

    @property
    def status(self):
        if is_base(self.steps):
            return "base"
        if is_home(self.steps):
            return "home"
        if is_in_home_path(self.steps):
            return "home_path"
        return "track"

    @property
    def is_finished(self):
        return is_home(self.steps)

    @property
    def global_position(self):
        return get_global_position(self.player_id, self.steps)

    def can_move(self, dice_value):
        if not isinstance(dice_value, int) or not 1 <= dice_value <= 6:
            return False
        if self.is_finished:
            return False
        if is_base(self.steps):
            return dice_value == 6
        return self.steps + dice_value <= HOME_POSITION

    def move(self, dice_value):
        if not self.can_move(dice_value):
            raise ValueError("Invalid move")
        self.steps = 0 if is_base(self.steps) else self.steps + dice_value


@dataclass
class Player:
    player_id: str
    name: str
    is_human: bool = True
    pawns: list = field(default_factory=list)

    def __post_init__(self):
        if self.player_id not in START_SQUARES:
            raise ValueError("Invalid player")
        if not self.pawns:
            self.pawns = [
                Pawn(f"{self.player_id}_{i + 1}", self.player_id)
                for i in range(4)
            ]
        if len(self.pawns) != 4:
            raise ValueError("Each player must have four pawns")

    @property
    def has_won(self):
        return all(pawn.is_finished for pawn in self.pawns)

    def get_pawn(self, pawn_id):
        for pawn in self.pawns:
            if pawn.pawn_id == pawn_id:
                return pawn
        raise ValueError("Pawn not found")

    def legal_moves(self, dice_value, all_players):
        # Two own pawns MAY share a square, so only can_move matters.
        return [pawn for pawn in self.pawns if pawn.can_move(dice_value)]

    def move_pawn(self, pawn_id, dice_value, all_players):
        pawn = self.get_pawn(pawn_id)
        legal_ids = [p.pawn_id for p in self.legal_moves(dice_value, all_players)]

        if pawn_id not in legal_ids:
            raise ValueError("Invalid move")

        pawn.move(dice_value)
        landing = pawn.global_position
        captured = []

        if landing is not None and not is_safe_zone(landing):
            for opponent in all_players:
                if opponent.player_id != self.player_id:
                    for enemy in opponent.pawns:
                        if enemy.global_position == landing:
                            enemy.steps = BASE_POSITION
                            captured.append(enemy.pawn_id)

        # same rule as game_logic: capture or reaching home = extra turn
        return {
            "player_id": self.player_id,
            "moved_pawn": pawn_id,
            "steps": pawn.steps,
            "landing_square": landing,
            "captured_pawns": captured,
            "reached_home": is_home(pawn.steps),
            "extra_turn": dice_value == 6 or bool(captured) or is_home(pawn.steps),
            "player_won": self.has_won
        }