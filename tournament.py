from collections.abc import Callable
import random
from controllers import BigMoneyController, Controller, EvolutionaryController
from genome import Genome
from typing import NamedTuple
from game import Game, TurnLimitReached
from players import Player


class TournamentResults(NamedTuple):
    wins: int
    losses: int
    ties: int
    turn_timer_reached: int
    vp_share_sum: float  # sum of strategy_a's per-game VP shares, see vp_share()

    @property
    def games(self) -> int:
        return self.wins + self.losses + self.ties

    @property
    def win_rate(self) -> float:
        """share of games strategy_a won, a tie counts as half a win"""
        return (self.wins + 0.5 * self.ties) / self.games

    @property
    def vp_share(self) -> float:
        """strategy_a's average share of the victory points per game, 0.5 = even"""
        return self.vp_share_sum / self.games


class GameRecord(NamedTuple):
    seed: int
    first_player: str  # "A" or "B"
    vp_a: int
    vp_b: int
    turns_a: int
    turns_b: int
    result: str  # strategy_a's view: "win", "loss", "tie" or "turn_limit" (counted as tie)


type ControllerFactory = Callable[[int], Controller]


def vp_share(own: int, opponent: int) -> float:
    """
    own share of the victory points in one game, between 0 and 1.
    equals own / (own + opponent) for non-negative points, abs() keeps it
    within 0..1 when curses push a score below 0.
    """
    if own == 0 and opponent == 0:
        return 0.5
    return 0.5 + (own - opponent) / (2 * (abs(own) + abs(opponent)))


def big_money_controller_factory(seed: int) -> BigMoneyController:
    return BigMoneyController()


def make_evolutionary_factory(genome: Genome) -> ControllerFactory:
    """returns a factory that always builds a controller for this one genome"""
    return lambda seed: EvolutionaryController(genome)


def tournament(
    strategy_a_factory: ControllerFactory,
    strategy_b_factory: ControllerFactory,
    seeds: list[int],
    records: list[GameRecord] | None = None,
) -> TournamentResults:
    """win means strategy_a won, loss meant strategy b won, records (optional) gets one entry per game"""
    wins: int = 0
    losses: int = 0
    ties: int = 0
    turn_timer_reached: int = 0
    vp_share_sum: float = 0.0
    for seed in seeds:
        for i in range(2):
            rng = random.Random(seed)
            seed_a: int = int(rng.randrange(2**32))
            seed_b: int = int(rng.randrange(2**32))
            player_a = Player(name="A", controller=strategy_a_factory(seed_a))
            player_b = Player(name="B", controller=strategy_b_factory(seed_b))
            try:
                turn_order = (player_a, player_b)
                if i % 2 == 1:
                    turn_order = tuple(reversed(turn_order))
                game = Game(seed=seed, players=turn_order)
                result: tuple[Player, ...] = game.run()
                if len(result) > 1:
                    ties += 1
                    outcome = "tie"
                elif player_a in result:
                    wins += 1
                    outcome = "win"
                else:
                    losses += 1
                    outcome = "loss"
            except TurnLimitReached:
                turn_timer_reached += 1
                ties += 1
                outcome = "turn_limit"
            # also counted for turn limit games, the players keep their cards
            vp_share_sum += vp_share(player_a.state.victory_points, player_b.state.victory_points)
            if records is not None:
                records.append(
                    GameRecord(
                        seed=seed,
                        first_player="A" if i % 2 == 0 else "B",
                        vp_a=player_a.state.victory_points,
                        vp_b=player_b.state.victory_points,
                        turns_a=player_a.state.turn,
                        turns_b=player_b.state.turn,
                        result=outcome,
                    )
                )

    return TournamentResults(wins, losses, ties, turn_timer_reached, vp_share_sum)