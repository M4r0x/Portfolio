import csv
import json
import platform
from itertools import groupby
from pathlib import Path

from cards import Card
from genome import BuyRule, Genome
from tournament import GameRecord, TournamentResults

DATA_DIR = Path(__file__).parent / "data"


def rule_to_text(rule: BuyRule) -> str:
    """CARD:max_coins:max_copies:max_provinces_left, short enough for one csv cell"""
    return f"{rule.card.name}:{rule.max_coins}:{rule.max_copies}:{rule.max_provinces_left}"


def write_evolution(history: list[tuple[int, Genome, float]], path: Path = DATA_DIR / "evolution.csv") -> None:
    """one row per evaluated genome, rank 0 is the best of its generation"""
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["generation", "rank", "fitness", "rules"])
        for generation, entries in groupby(history, key=lambda entry: entry[0]):
            for rank, (_, genome, fitness) in enumerate(entries):
                writer.writerow([generation, rank, fitness, " ".join(rule_to_text(rule) for rule in genome.rules)])


def write_games(records: list[GameRecord], path: Path = DATA_DIR / "evaluation_games.csv") -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(GameRecord._fields)
        writer.writerows(records)


def write_ablation(
    results: list[tuple[BuyRule, TournamentResults]],
    baseline: TournamentResults,
    path: Path = DATA_DIR / "ablation.csv",
) -> None:
    """first row is the complete genome, then one row per removed rule, all on the same seeds"""
    path.parent.mkdir(exist_ok=True)
    rows = [("", "", baseline)] + [(i, rule_to_text(rule), result) for i, (rule, result) in enumerate(results)]
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["removed_rule", "rule", "win_rate", "delta_win_rate", "vp_share", "wins", "losses", "ties", "turn_limit"]
        )
        for removed, rule, result in rows:
            writer.writerow(
                [
                    removed,
                    rule,
                    result.win_rate,
                    round(result.win_rate - baseline.win_rate, 6),
                    result.vp_share,
                    result.wins,
                    result.losses,
                    result.ties,
                    result.turn_timer_reached,
                ]
            )


def write_throughput(rows: list[tuple[str, int, float]], path: Path = DATA_DIR / "throughput.csv") -> None:
    """rows are (pairing, games, games per second)"""
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["pairing", "games", "games_per_second", "python", "platform"])
        for pairing, games, games_per_second in rows:
            writer.writerow([pairing, games, round(games_per_second, 1), platform.python_version(), platform.platform()])


def _rules_to_json(genome: Genome) -> list[dict[str, str | int]]:
    return [
        {
            "card": rule.card.name,
            "max_coins": rule.max_coins,
            "max_copies": rule.max_copies,
            "max_provinces_left": rule.max_provinces_left,
        }
        for rule in genome.rules
    ]


def write_genomes(found: Genome, simplified: Genome, path: Path = DATA_DIR / "best_genome.json") -> None:
    path.parent.mkdir(exist_ok=True)
    data = {"found": _rules_to_json(found), "simplified": _rules_to_json(simplified)}
    path.write_text(json.dumps(data, indent=2) + "\n")


def read_genome(name: str, cards: tuple[Card, ...], path: Path = DATA_DIR / "best_genome.json") -> Genome:
    """name is "found" or "simplified", cards are all cards a rule may refer to"""
    by_name = {card.name: card for card in cards}
    rules = json.loads(path.read_text())[name]
    return Genome(
        rules=tuple(
            BuyRule(by_name[rule["card"]], rule["max_coins"], rule["max_copies"], rule["max_provinces_left"])
            for rule in rules
        )
    )
