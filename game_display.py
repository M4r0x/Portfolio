
from attrs import field, frozen

from cards import Card
from players import Player

@frozen
class GameView:
    seed: int
    turn: int
    supply: Mapping[Card, int] = field(converter=MappingProxyType)
    players: tuple[Player, ...] = field(converter=tuple[Player, ...])


class GameDisplay:
    """Base class: every event does nothing by default, so it is also the 'off' display."""
    def card_played(self, player: Player, card: Card) -> None: ...        
    def card_bought(self, player: Player, card: Card) -> None: ...


class ConsoleDisplay(GameDisplay):
    """A display that prints events to the console."""
    def card_played(self, player: Player, card: Card) -> None:
        print(f"{player.name} played {card.name}")

    def card_bought(self, player: Player, card: Card) -> None:
        print(f"{player.name} bought {card.name}")


