import sys
from typing import TextIO, override

from attrs import field, frozen

from cards import SILVER, MERCHANT, Card
from players import Player


@frozen
class GameView:
    seed: int
    turn: int
    supply: frozendict[Card, int] = field(converter=frozendict[Card, int])  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
    players: tuple[Player, ...] = field(converter=tuple[Player, ...])


class GameDisplay:
    """Base class: every event does nothing by default, so it is also the 'off' display."""

    def __init__(self, out: TextIO = sys.stdout) -> None:
        self._out = out

    def _write(self, message: str) -> None:
        print(message, file=self._out)

    def card_played(self, player: Player, card: Card, cards_drawn: tuple[Card, ...]) -> None: ...
    def card_bought(self, player: Player, card: Card) -> None: ...
    def card_gained(self, player: Player, card: Card) -> None: ...


class ConsoleDisplay(GameDisplay):
    """A display that prints events to the console."""

    @override
    def card_played(self, player: Player, card: Card, cards_drawn: tuple[Card, ...]) -> None:
        self._write(f"{player.name} played {card.name}")
        if card.actions > 0:
            self._write(f"    +{card.actions} actions")
        if card.buys > 0:
            self._write(f"    +{card.buys} buys")
        if card.coins > 0:
            self._write(f"    +{card.coins} coins")
            if player.state.play_area.count(MERCHANT) > 0 and card == SILVER:
                self._write(f"    +{player.state.play_area.count(MERCHANT)} coins from Merchant")
                
        if cards_drawn:
            self._write(f"    drew: {', '.join(card.name for card in cards_drawn)}")
        

    @override
    def card_bought(self, player: Player, card: Card) -> None:
        self._write(f"{player.name} bought {card.name}")

    @override
    def card_gained(self, player: Player, card: Card) -> None:
        self._write(f"{player.name} gained {card.name}")
