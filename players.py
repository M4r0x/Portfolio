import random

from attrs import define, field, validators

from cards import DEFAULT_DECK, GARDENS, MERCHANT, SILVER, Card, CardNotFound, CardType
from controllers import Controller



@define(eq=False)
class PlayerState:
    _hand : list[Card] = field(factory=list, converter=list)
    _draw_pile : list[Card] = field(factory=list, converter=list)
    _discard_pile : list[Card] = field(factory=lambda: list(DEFAULT_DECK), converter=list)
    _play_area : list[Card] = field(factory=list, converter=list)
    _buys = field(default=1, init=False, validator=validators.ge(0))
    _actions = field(default=1, init=False, validator=validators.ge(0))
    _coins = field(default=0, init=False, validator=validators.ge(0))
    _turn = field(default=0, init=False)

    def gain(self, card: Card) -> None:
        self._discard_pile.append(card)

    def play_card(self, card: Card, rng: random.Random) -> None:
        
        if card not in self.hand:
            raise CardNotFound(
                f"tried moving {card.name} to play area {self.play_area} even though its not in the players hand {self._hand}"
            )
            
        if CardType.TREASURE not in card.types:
            self._actions -= 1

        self._actions += card.actions
        self._buys += card.buys
        self._coins += card.coins
        self.draw(amount=card.draw, rng=rng)
        self._hand.remove(card)
        self._play_area.append(card)
        
        # code correctness here depends on MERCHANT not being playable in the same turn after SILVER
        if card is SILVER:
            merchants_played = self.play_area.count(MERCHANT)
            silver_played = self.play_area.count(SILVER)
            if silver_played == 1:
                self._coins += merchants_played
    
    @property
    def play_area(self) -> list[Card]:
        return self._play_area

    @property
    def hand(self) -> list[Card]:
        return self._hand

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
    def deck(self) -> list[Card]:
        return self._hand + self._draw_pile + self._discard_pile + self._play_area

    @property
    def victory_points(self) -> int:
        victory_points = 0
        gardens: int = 0
        for card in self.deck:
            if card is GARDENS:
                gardens += 1
            else:
                victory_points += card.victory_points
        # gardens are worth 1 victory_points for each 10 cards (rounded down)
        victory_points += gardens * (len(self.deck) // 10)
        return victory_points

    def pay(self, cost: int) -> None:
        if self._buys <= 0 or self._coins < cost:
            raise ValueError(f"cannot pay {cost}: buys={self._buys}, coins={self._coins}")
        self._buys -= 1
        self._coins -= cost
        
    
    def draw(self, amount: int, rng: random.Random) -> None:
        for _ in range(amount):
            if len(self._draw_pile) <= 0:
                self._draw_pile.extend(self._discard_pile)
                rng.shuffle(self._draw_pile)
                self._discard_pile.clear()
        
            if len(self._draw_pile) == 0:
                return
            self._hand.append(self._draw_pile.pop())


    def cleanup(self, rng: random.Random):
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
        self.draw(5, rng)


class Player:
    _state: PlayerState
    _controller: Controller
    
    def __init__(self, controller: Controller, state: PlayerState | None = None):
        self._state = state if state is not None else PlayerState()
        self._controller = controller
        
    @property
    def state(self):
        return self._state
    
    @property
    def controller(self):
        return self._controller
    
        
