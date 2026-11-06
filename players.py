import random

from cards import GARDENS, Card
from controllers import Controller


class NoCoinsRemainingError(Exception):
    pass


class NoBuysRemainingError(RuntimeError):
    """Raised when a buy is attempted with 0 buys left in the current turn."""

    pass


class NoActionsRemainingError(RuntimeError):
    """Raised when an action is attempted with 0 actions left in the current turn."""

    pass


class PlayerState:

    def __init__(
        self,
        hand: list[Card],
        draw_pile: list[Card],
        discard_pile: list[Card],
        play_area,
    ):
        self._hand = hand
        self._draw_pile = draw_pile
        self._discard_pile = discard_pile
        self._play_area = play_area
        self._buys = 1
        self._actions = 1
        self._turn = 0

    @property
    def turn(self) -> int:
        return self._turn  

    def turn_increment(self) -> None:
        self.turn += 1


    @property
    def buys(self) -> int:
        return self._buys

    @buys.setter
    def buys(self, amount: int) -> None:
        self._buys += amount
        if self._buys < 0:
            raise NoBuysRemainingError(
                f"tried buying despite amount of buys left being {self._buys!r}"
            )

    @property
    def actions(self) -> int:
        return self._actions

    @actions.setter
    def actions(self, amount: int) -> None:
        self._actions += amount
        if self._actions < 0:
            raise NoActionsRemainingError(
                f"tried an action despite amount of actions left being {self._buys!r}"
            )

    @property
    def coins(self) -> int:
        return self._coins

    @coins.setter
    def coins(self, value: int) -> None:
        self._actions += value
        if self._actions < 0:
            raise NoCoinsRemainingError(
                f"can't have negative coins, had {self._buys!r} coins"
            )

    @property
    def deck(self) -> list[Card]:
        return self._hand + self._draw_pile + self._discard_pile + self._play_area

    @property
    def victory_points(self) -> int:
        vp = 0
        gardens: int = 0
        for card in self.deck:
            if card is GARDENS:
                gardens += 1
            else:
                vp += card.vp
        # gardens are worth 1 vp for each 10 cards (rounded down)
        vp += gardens * len(self.deck)//10

    def draw(self, amount: int, rng: random):
        while amount > 0:
            if len(self._draw_pile) <= 0:
                self._draw_pile.extend(self._discard_pile)
                rng.shuffle(self._draw_pile)
                self._discard_pile.clear()
            self._hand.append(self._draw_pile.pop())
            amount -= 1

    def discard(self):
        # discards both hand cards and play area cards
        self._discard_pile.extend(self._play_area)
        self._play_area.clear()
        self._discard_pile.extend(self._hand)
        self._hand.clear()

    def cleanup(self, rng: random):
        self._actions = 1
        self._buy = 1
        self._coins = 0
        self.discard()
        self.draw(5, rng)


class Player:
    state: PlayerState
    controller: Controller
