import math
import random
import time

import attrs

from genome import Genome
from tournament import (
    TournamentResults,
    big_money_controller_factory,
    make_evolutionary_factory,
    tournament,
)


def make_test_seeds(n: int, seed: int) -> list[int]:
    """seeds from their own rng, separate from the rng of the EA run"""
    rng = random.Random(seed)
    return [rng.getrandbits(32) for _ in range(n)]


def confidence_interval(p: float, n: int) -> tuple[float, float]:
    """95 % CI: p ± 1.96 * sqrt(p(1-p)/n)"""
    margin = 1.96 * math.sqrt(p * (1 - p) / n)
    return p - margin, p + margin


def evaluate(genome: Genome, seeds: list[int]) -> TournamentResults:
    result = tournament(make_evolutionary_factory(genome), big_money_controller_factory, seeds)
    low, high = confidence_interval(result.win_rate, result.games)
    print(
        f"win rate vs BM: {result.win_rate:.3f} (95 % CI {low:.3f}-{high:.3f}), "
        f"VP share {result.vp_share:.3f}, "
        f"over {result.games} games, turn limit hit {result.turn_timer_reached} times"
    )
    return result


def ablation(genome: Genome, seeds: list[int]) -> None:
    """remove one rule at a time, compare against the full genome on the same seeds"""
    baseline = evaluate(genome, seeds).win_rate
    for i, rule in enumerate(genome.rules):
        reduced = attrs.evolve(genome, rules=genome.rules[:i] + genome.rules[i + 1 :])
        result = tournament(make_evolutionary_factory(reduced), big_money_controller_factory, seeds)
        print(f"without rule {i} ({rule}): {result.win_rate:.3f} ({result.win_rate - baseline:+.3f})")


def measure_games_per_second(seed_count: int = 50) -> float:
    """BM vs BM: games/s, and a sanity check, the win rate should be close to 0.5"""
    start = time.perf_counter()
    result = tournament(big_money_controller_factory, big_money_controller_factory, make_test_seeds(seed_count, seed=0))
    elapsed = time.perf_counter() - start
    games_per_second = result.games / elapsed
    print(f"{games_per_second:.1f} games/s, BM vs BM win rate {result.win_rate:.3f}")
    return games_per_second