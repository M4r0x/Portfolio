import random

from game import Game
from game_display import ConsoleDisplay
from cards import (
    GARDENS,
    Card,
    COPPER,
    SILVER,
    GOLD,
    VILLAGE,
    SMITHY,
    MARKET,
    LABORATORY,
    FESTIVAL,
    COUNCIL_ROOM,
    MERCHANT,
    WITCH,
    MOAT,
    CURSE,
    PROVINCE,
    DUCHY,
    ESTATE,
)
from players import Player
from controllers import HumanController
import argparse

# TODO: implement main function that creates a game and runs it, using ConsoleDisplay for output

# DEFAULTS:

treasury_cards: dict[Card, int] = {COPPER: 60, SILVER: 40, GOLD: 30}
curses: dict[Card, int] = {CURSE: 30}

kingdom_cards: dict[Card, int] = {
    VILLAGE: 10,
    SMITHY: 10,
    MARKET: 10,
    LABORATORY: 10,
    FESTIVAL: 10,
    COUNCIL_ROOM: 10,
    MERCHANT: 10,
    MOAT: 10,
    WITCH: 10,
    GARDENS: 10,
}

DEFAULT_NAME_LIST = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank"]

seed : int = random.randint(0, 2**32 - 1)  # generate a random seed for the game

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a Dominion game")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for the game")
    parser.add_argument(
        "--players", type=int, default=2, help="Number of players (2-6)"
    )
    args = parser.parse_args()

    # TODO: implement this once AIController is implemented
    if args.players > 2:
        raise NotImplementedError("Only supports 2 players for now")

    match args.players:
        case 2:
            victory_cards: dict[Card, int] = {PROVINCE: 8, DUCHY: 8, ESTATE: 8}
        case 3 | 4:
            victory_cards: dict[Card, int] = {PROVINCE: 12, DUCHY: 12, ESTATE: 12}
        case 5:
            victory_cards: dict[Card, int] = {PROVINCE: 15, DUCHY: 12, ESTATE: 12}
        case 6:
            victory_cards: dict[Card, int] = {PROVINCE: 18, DUCHY: 12, ESTATE: 12}
        case _:
            raise ValueError("Number of players must be between 2 and 6")

    players: list[Player] = []

    for i in range(args.players):
        player_name = DEFAULT_NAME_LIST[i]
        player_controller = HumanController()
        player = Player(name=player_name, controller=player_controller)
        players.append(player)

    game = Game(
        seed=seed,
        players=tuple(players),
        kingdom=kingdom_cards,
        treasury=treasury_cards,
        victory_cards=victory_cards,
        curses=curses,
        display=ConsoleDisplay(),
    )

    winners: tuple[Player, ...] = game.run()
    if len(winners) == 1:
        print(f"the winner is: {winners[0].name}")
    else:
        print(f"the winners are: {", ".join(winner.name for winner in winners)}")
