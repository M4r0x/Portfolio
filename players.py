import random

from attrs import define, field, validators

from cards import COPPER, ESTATE, GARDENS, MERCHANT, SILVER, Card, CardType
from controllers import Controller

DEFAULT_DECK = (
    COPPER,
    COPPER,
    COPPER,
    COPPER,
    COPPER,
    COPPER,
    COPPER,
    ESTATE,
    ESTATE,
    ESTATE,
)


class NoActionsLeft(RuntimeError): ...


class CardNotInHand(RuntimeError):
    """Raised when a card is attempted to be accessed from hand that wasn't found"""


@define(eq=False)
class PlayerState:
    """Default PlayerState has DEFAULT_DECK in discard_pile, unless overwritten"""
    _hand: list[Card] = field(factory=list[Card], converter=list, alias="hand")
    _draw_pile: list[Card] = field(factory=list[Card], converter=list, alias="draw_pile")
    _discard_pile: list[Card] = field(
        factory=lambda: list(DEFAULT_DECK), converter=list, alias="discard_pile"
    )
    _play_area: list[Card] = field(factory=list[Card], converter=list, alias="play_area")
    _buys: int = field(default=1, validator=validators.ge(0), alias="buys")
    _actions: int = field(default=1, validator=validators.ge(0), alias="actions")
    _coins: int = field(default=0, validator=validators.ge(0), alias="coins")
    _turn: int = field(default=0, validator=validators.ge(0), alias="turn")

    def gain(self, card: Card) -> None:
        self._discard_pile.append(card)

    def play(self, card: Card, rng: random.Random) -> tuple[Card, ...]:
        """ returns the cards drawn from playing the card, if any """
        if card not in self.hand:
            raise CardNotInHand(
                f"tried moving {card.name} to play area {self.play_area} even though its not in the players hand {self._hand}"
            )

        is_treasure = CardType.TREASURE in card.types
        is_action = CardType.ACTION in card.types

        if not (is_treasure or is_action):
            raise ValueError(f"{card.name} cannot be played")

        if is_action:
            if self._actions <= 0:
                raise NoActionsLeft(f"cannot play {card.name}: no actions left")
            self._actions -= 1

        self._actions += card.actions
        self._buys += card.buys
        self._coins += card.coins
        self._hand.remove(card)
        cards_drawn: list[Card] = self.draw(amount=card.draw, rng=rng)
        self._play_area.append(card)

        # Merchant: +1 coin per Merchant in play on the first Silver of the turn
        if card == SILVER:
            merchants_played = self.play_area.count(MERCHANT)
            silver_played = self.play_area.count(SILVER)
            if silver_played == 1:
                self._coins += merchants_played
        return tuple(cards_drawn)

    @property
    def play_area(self) -> tuple[Card, ...]:
        return tuple(self._play_area)

    @property
    def hand(self) -> tuple[Card, ...]:
        return tuple(self._hand)

    @property
    def turn(self) -> int:
        return self._turn

    def turn_increment(self) -> None:
        self._turn += 1

    @property
    def buys(self) -> int:
        return self._buys

    @property
    def actions(self) -> int:
        return self._actions

    @property
    def coins(self) -> int:
        return self._coins
    
    @property
    def draw_pile(self) -> tuple[Card, ...]:
        return tuple(self._draw_pile)

    @property
    def discard_pile(self) -> tuple[Card, ...]:
        return tuple(self._discard_pile)

    @property
    def deck(self) -> dict[Card, int]:
        # might want to optimize this in the future for performance and store it permanently instead of calculating it every time
        deck : dict[Card, int] = {}
        for card in self._hand + self._draw_pile + self._discard_pile + self._play_area:
            deck[card] = deck.get(card, 0) + 1
        return deck
    
    @property
    def victory_points(self) -> int:
        victory_points = 0
        gardens: int = 0
        deck = self.deck
        for card in deck.keys():
            if card == GARDENS:
                gardens += deck[card]
            else:
                victory_points += deck[card] * card.victory_points
        # gardens are worth 1 victory_points for each 10 cards (rounded down)
        total_cards_in_deck = sum(amount for amount in deck.values())
        victory_points += gardens * (total_cards_in_deck // 10)
        return victory_points

    def pay(self, cost: int) -> None:
        if self._buys <= 0 or self._coins < cost:
            raise ValueError(
                f"cannot pay {cost}: buys={self._buys}, coins={self._coins}"
            )
        self._buys -= 1
        self._coins -= cost

    def draw(self, amount: int, rng: random.Random) -> list[Card]:
        cards_drawn: list[Card] = []
        for _ in range(amount):
            if len(self._draw_pile) <= 0:
                self._draw_pile.extend(self._discard_pile)
                rng.shuffle(self._draw_pile)
                self._discard_pile.clear()

            # if the draw pile is still empty after shuffling the discard pile, we can't draw any more cards
            if len(self._draw_pile) == 0:
                break
            cards_drawn.append(self._draw_pile.pop())
        self._hand.extend(cards_drawn)
        return cards_drawn

    def cleanup(self, rng: random.Random) -> list[Card]:
        """ returns the cards drawn for the next turn """
        # reset turn counters
        self._actions = 1
        self._buys = 1
        self._coins = 0
        # discard hand cards and play area cards
        self._discard_pile.extend(self._play_area)
        self._play_area.clear()
        self._discard_pile.extend(self._hand)
        self._hand.clear()
        # draw new cards in advance for following turn (relevant for MOAT for example)
        return self.draw(5, rng)


class Player:
    _state: PlayerState
    _controller: Controller

    def __init__(self, name: str, controller: Controller, state: PlayerState | None = None):
        self._state = state if state is not None else PlayerState()
        self._controller = controller
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @property
    def state(self) -> PlayerState:
        return self._state

    @property
    def controller(self) -> Controller:
        return self._controller
