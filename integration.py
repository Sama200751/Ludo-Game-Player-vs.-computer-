from player_pawn import Player


def create_players():
    return [
        Player("human", "Human", True),
        Player("computer", "Computer", False)
    ]


def get_player(players, player_id):
    for player in players:
        if player.player_id == player_id:
            return player
    raise ValueError("Player not found")


def get_all_pawns(players):
    return [pawn for player in players for pawn in player.pawns]


def take_turn(player, dice_value, players, chosen_pawn_id=None):
    legal = player.legal_moves(dice_value, players)

    if chosen_pawn_id is None:
        return [pawn.pawn_id for pawn in legal]

    return player.move_pawn(chosen_pawn_id, dice_value, players)
