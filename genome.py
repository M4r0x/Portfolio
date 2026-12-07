from attrs import frozen

from cards import Card


@frozen
class BuyRule:
    card: Card
    max_coins: int
    max_copies: int
    max_provinces_left: int

    def __str__(self) -> str:
        return (
            f"buy {self.card.name} if coins < {self.max_coins}, "
            f"copies < {self.max_copies}, provinces left <= {self.max_provinces_left}"
        )


@frozen
class Genome:
    rules: tuple[BuyRule, ...]  # priority based on order of buy rules

    def __str__(self) -> str:
        return "\n".join(f"{i}: {rule}" for i, rule in enumerate(self.rules))