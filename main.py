import random

from game import Game
from game_display import ConsoleDisplay
from players import Player
from controllers import HumanController
import argparse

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

    players: list[Player] = []

    for i in range(args.players):
        player_name = DEFAULT_NAME_LIST[i]
        player_controller = HumanController()
        player = Player(name=player_name, controller=player_controller)
        players.append(player)

    game = Game(
        seed=seed,
        players=tuple(players),
        display=ConsoleDisplay(),
    )

    winners: tuple[Player, ...] = game.run()
    if len(winners) == 1:
        print(f"the winner is: {winners[0].name}")
    else:
        print(f"the winners are: {", ".join(winner.name for winner in winners)}")
