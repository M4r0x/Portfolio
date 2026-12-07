import argparse
import random
import time

import rawdata
from controllers import BigMoneyController, EvolutionaryController
from evaluation import confidence_interval, make_test_seeds
from evolver import BUYABLE_CARDS
from game import Game
from game_display import ConsoleDisplay
from players import Player
from tournament import (
    big_money_controller_factory,
    make_evolutionary_factory,
    tournament,
)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="best found strategy against Big Money")
    parser.add_argument("--seed", type=int, default=random.randint(0, 2**32 - 1), help="seed of the shown game")
    parser.add_argument(
        "--genome", choices=("simplified", "found"), default="simplified", help="genome from data/best_genome.json"
    )
    parser.add_argument("--bm-first", action="store_true", help="Big Money takes the first turn in the shown game")
    parser.add_argument("--games", type=int, default=1000, help="games of the tournament afterwards, 0 skips it")
    args = parser.parse_args()

    genome = rawdata.read_genome(args.genome, BUYABLE_CARDS)
    print(f"{args.genome} genome:\n{genome}\n")

    # one game with every single step on the console
    evolved = Player(name="Evolved", controller=EvolutionaryController(genome))
    big_money = Player(name="BigMoney", controller=BigMoneyController())
    players = (big_money, evolved) if args.bm_first else (evolved, big_money)
    winners = Game(seed=args.seed, players=players, display=ConsoleDisplay()).run()
    for player in players:
        print(f"{player.name}: {player.state.victory_points} VP in {player.state.turn} turns")
    print(f"winner: {', '.join(winner.name for winner in winners)}\n")

    # then many games without output, seats swapped for every seed
    if args.games > 0:
        seeds = make_test_seeds(n=args.games // 2, seed=args.seed)
        start = time.perf_counter()
        result = tournament(make_evolutionary_factory(genome), big_money_controller_factory, seeds)
        elapsed = time.perf_counter() - start
        low, high = confidence_interval(result.win_rate, result.games)
        print(f"{result.games} games with seat swap in {elapsed:.1f} s ({result.games / elapsed:.0f} games/s)")
        print(
            f"win rate vs BM: {result.win_rate:.3f} (95 % CI {low:.3f}-{high:.3f}), "
            f"{result.wins} wins, {result.losses} losses, {result.ties} ties"
        )
