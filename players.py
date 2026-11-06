import random

from cards import Card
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

    def __init__(self, hand: list[Card], draw_pile: list[Card], discard_pile: list[Card], play_area):
        self._hand = hand
        self._draw_pile = draw_pile
        self._discard_pile = discard_pile
        self._play_area = play_area
        self._buys = 1
        self._actions = 1

    @property
    def buys(self, amount: int) -> None:
        self._buys += amount
        if self._buys < 0:
            raise NoBuysRemainingError(f"tried buying despite amount of buys left being {self._buys!r}")

    @property
    def actions(self, amount: int) -> None:
        self._actions += amount
        if self._actions < 0:
            raise NoActionsRemainingError(f"tried an action despite amount of actions left being {self._buys!r}")

    @property
    def coins(self, value: int) -> None:
        self._actions += value
        if self._actions < 0:
            raise NoCoinsRemainingError(f"can't have negative coins, had {self._buys!r} coins")


    def draw(self, amount: int, rng: random):
        while (amount > 0):
            if len(self._draw_pile) <= 0:
                self._draw_pile.extend(self._discard_pile)
                rng.shuffle(self._draw_pile)
                self._discard_pile.clear()
            self._hand.append(self._draw_pile.pop())
            amount -= 1

    def discard(self):
        self._discard_pile.extend(self._hand)
        self._hand.clear()

class Player:
    state: PlayerState
    controller: Controller
    