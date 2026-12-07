"""
small draft:
population = N random genomes
repeat for G generations:
    fitness  = win rate of each genome against Big Money
    elite    = carry the best k over unchanged          (elitism)
    while the new population isn't full:
        parents = tournament selection (draw k at random, take the best)
        child   = crossover(parent1, parent2)            (mix the genes)
        child   = mutation(child)                        (small random changes)
    population = elite + children
"""

import random
from collections.abc import Callable

import attrs

from cards import (
    COPPER,
    COUNCIL_ROOM,
    DUCHY,
    ESTATE,
    FESTIVAL,
    GARDENS,
    GOLD,
    LABORATORY,
    MARKET,
    MERCHANT,
    MOAT,
    PROVINCE,
    SILVER,
    SMITHY,
    VILLAGE,
    WITCH,
    Card,
)
from genome import BuyRule, Genome
from tournament import big_money_controller_factory, make_evolutionary_factory, tournament

# every card of the default supply except CURSE
BUYABLE_CARDS: tuple[Card, ...] = (
    COPPER, SILVER, GOLD,
    ESTATE, DUCHY, PROVINCE,
    VILLAGE, SMITHY, MARKET, LABORATORY, FESTIVAL,
    COUNCIL_ROOM, MERCHANT, MOAT, WITCH, GARDENS,
)

# inclusive limits for random thresholds and for mutation
MAX_COINS = 16
MAX_COPIES = 12
MAX_PROVINCES = 8  # size of the province pile with 2 players
MAX_RULES = 12

THRESHOLD_LIMITS: dict[str, tuple[int, int]] = {
    "max_coins": (0, MAX_COINS),
    "max_copies": (0, MAX_COPIES),
    "max_provinces_left": (0, MAX_PROVINCES),
}

type Mutation = Callable[[Genome, random.Random], Genome]
type ScoredPopulation = list[tuple[Genome, float]]

def random_rule(rng: random.Random) -> BuyRule:
    card = rng.choice(BUYABLE_CARDS)
    return BuyRule(
        card=card,
        # cost + 1 so the rule can fire at all: the card is only offered with coins >= cost
        max_coins=rng.randint(card.cost + 1, MAX_COINS),
        max_copies=rng.randint(1, MAX_COPIES),
        max_provinces_left=rng.randint(0, MAX_PROVINCES),
    )


def random_genome(rng: random.Random) -> Genome:
    rule_count = rng.randint(3, 8)
    return Genome(rules=tuple(random_rule(rng) for _ in range(rule_count)))


def big_money_genome() -> Genome:
    """buy rules that play like BigMoneyController, optional seed for the population"""
    return Genome(
        rules=tuple(
            BuyRule(card, max_coins=MAX_COINS, max_copies=MAX_COPIES, max_provinces_left=MAX_PROVINCES)
            for card in (PROVINCE, GOLD, SILVER)
        )
    )


def _change_threshold(genome: Genome, rng: random.Random) -> Genome:
    rules = list(genome.rules)
    i = rng.randrange(len(rules))
    name = rng.choice(list(THRESHOLD_LIMITS))
    low, high = THRESHOLD_LIMITS[name]
    new_value = getattr(rules[i], name) + rng.choice((-1, 1))
    new_value = max(low, min(high, new_value))
    rules[i] = attrs.evolve(rules[i], **{name: new_value})
    return attrs.evolve(genome, rules=tuple(rules))


def _swap_rules(genome: Genome, rng: random.Random) -> Genome:
    rules = list(genome.rules)
    i, j = rng.sample(range(len(rules)), 2)
    rules[i], rules[j] = rules[j], rules[i]
    return attrs.evolve(genome, rules=tuple(rules))


def _insert_rule(genome: Genome, rng: random.Random) -> Genome:
    rules = list(genome.rules)
    rules.insert(rng.randint(0, len(rules)), random_rule(rng))
    return attrs.evolve(genome, rules=tuple(rules))


def _delete_rule(genome: Genome, rng: random.Random) -> Genome:
    rules = list(genome.rules)
    del rules[rng.randrange(len(rules))]
    return attrs.evolve(genome, rules=tuple(rules))


def mutate(genome: Genome, rng: random.Random) -> Genome:
    # only offer the operators that are valid for this genome
    operators: list[Mutation] = [_change_threshold]
    if len(genome.rules) < MAX_RULES:
        operators.append(_insert_rule)
    if len(genome.rules) >= 2:
        operators += [_swap_rules, _delete_rule]  # delete keeps at least 1 rule
    operator = rng.choice(operators)
    return operator(genome, rng)


def crossover(parent_a: Genome, parent_b: Genome, rng: random.Random) -> Genome:
    """one-point crossover: front part of parent_a + back part of parent_b"""
    cut_a = rng.randint(1, len(parent_a.rules))  # at least 1: the child is never empty
    cut_b = rng.randint(0, len(parent_b.rules))
    rules = parent_a.rules[:cut_a] + parent_b.rules[cut_b:]
    return Genome(rules=rules[:MAX_RULES])


def fitness(genome: Genome, seeds: list[int]) -> float:
    """average VP share against Big Money: unlike the win rate it also separates narrow from heavy losses"""
    result = tournament(make_evolutionary_factory(genome), big_money_controller_factory, seeds)
    return result.vp_share


def select_parent(scored: ScoredPopulation, rng: random.Random, k: int) -> Genome:
    """tournament selection (unrelated to tournament.py): draw k at random, take the best"""
    contestants = rng.sample(scored, k)
    best_genome, _ = max(contestants, key=lambda pair: pair[1])
    return best_genome


def run_evolution(
    rng: random.Random,
    population_size: int = 20,
    generations: int = 25,
    seeds_per_generation: int = 50,  # tournament plays 2 games per seed
    elite_count: int = 2,
    selection_size: int = 3,
    use_crossover: bool = True,
    seed_genomes: tuple[Genome, ...] = (),
    history: list[tuple[int, Genome, float]] | None = None,
) -> ScoredPopulation:
    """
    returns the last generation as (genome, fitness) pairs, best first.
    history (optional) gets (generation, genome, fitness) for every evaluated genome
    """
    population = list(seed_genomes)
    while len(population) < population_size:
        population.append(random_genome(rng))

    scored: ScoredPopulation = []
    for generation in range(generations):
        # new seeds every generation, but the SAME seeds for every genome in it
        seeds = [rng.getrandbits(32) for _ in range(seeds_per_generation)]
        scored = [(genome, fitness(genome, seeds)) for genome in population]
        scored.sort(key=lambda pair: pair[1], reverse=True)
        if history is not None:
            history.extend((generation, genome, score) for genome, score in scored)

        mean = sum(score for _, score in scored) / len(scored)
        print(f"generation {generation}: best {scored[0][1]:.3f}, mean {mean:.3f}")

        if generation == generations - 1:
            break  # last generation: keep it as evaluated, no new children

        elite = [genome for genome, _ in scored[:elite_count]]
        children: list[Genome] = []
        while len(elite) + len(children) < population_size:
            child = select_parent(scored, rng, selection_size)
            if use_crossover:
                other_parent = select_parent(scored, rng, selection_size)
                child = crossover(child, other_parent, rng)
            children.append(mutate(child, rng))
        population = elite + children

    return scored


if __name__ == "__main__":
    import time

    import rawdata
    from evaluation import (
        ablation,
        evaluate,
        make_test_seeds,
        measure_games_per_second,
        remove_unreachable,
    )
    from tournament import GameRecord

    # seeded with a Big Money genome: from purely random genomes the EA found no winning strategy
    history: list[tuple[int, Genome, float]] = []
    final = run_evolution(random.Random(1), seed_genomes=(big_money_genome(),), history=history)
    best_genome, _ = final[0]
    print(best_genome)
    seeds = make_test_seeds(n=5000, seed=999)
    games: list[GameRecord] = []
    start = time.perf_counter()
    evaluate(best_genome, seeds, games)
    games_per_second = len(games) / (time.perf_counter() - start)

    # without the rules that never fire it has to play exactly the same games
    simplified = remove_unreachable(best_genome)
    print(simplified)
    simplified_games: list[GameRecord] = []
    simplified_result = evaluate(simplified, seeds, simplified_games)
    print(f"simplified genome plays identical games: {simplified_games == games}")
    ablation_results = ablation(simplified, seeds)

    rawdata.write_evolution(history)
    rawdata.write_genomes(found=best_genome, simplified=simplified)
    rawdata.write_games(games)
    rawdata.write_ablation(ablation_results, simplified_result)
    rawdata.write_throughput(
        [
            ("BM vs BM", 1000, measure_games_per_second(seed_count=500)),
            ("found genome vs BM", len(games), games_per_second),
        ]
    )