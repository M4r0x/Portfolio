from abc import abstractmethod
from collections.abc import Callable
from enum import Enum
from dataclasses import dataclass
from main import Game
from players import Player, PlayerState

# TODO: Where do card effects get resolved?


class CardType(Enum):
    ACTION: 0
    TREASURE: 1
    VICTORY: 2
    CURSE: 3
    ATTACK: 4
    REACTION: 5


@dataclass(frozen=True)
class Card:
    vp: int = 0
    name: str
    cost: int = 0
    coins: int = 0

    draw: int = 0
    buys: int = 0
    actions: int = 0

    types: list[CardType]
    effect: Callable | None = None
    
def council_room(game: Game, my_state: PlayerState):
    pass

def merchant():
    pass

def moat():
    pass

def witch():
    pass

def gardens():
    pass




# treasure cards

COPPER = Card(vp=0, name="Copper", cost=0, coins=1, types=[CardType.TREASURE])
SILVER = Card(vp=0, name="Silver", cost=3, coins=2, types=[CardType.TREASURE])
GOLD = Card(vp=0, name="Gold", cost=6, coins=3, types=[CardType.TREASURE])

# VP cards

ESTATE = Card(vp=1, name="Estate", cost=2, coins=0, types=[CardType.VICTORY])
DUCHY = Card(vp=3, name="Estate", cost=5, coins=0, types=[CardType.VICTORY])
PROVINCE = Card(vp=6, name="Province", cost=8, coins=0, types=[CardType.VICTORY])
CURSE = Card(vp=-1, name="Curse", cost=0, coins=0, types=[CardType.CURSE])


"""
kingdom cards:

council room +4 draw +1 buy +1 (draw for each other player) cost 5
merchant +1 draw +1 action +(first time you play silver this turn +$1) cost 3
moat +2 cards | (reaction - blocks all enemy attacks while in hand) cost 2
witch +2 cards (attack - each other player gains a curse) cost 5
gardens 1vp for every 10 cards in deck (rounded down) cost 4


"""

# kingdom cards

## normal cases

VILLAGE = Card(
    vp=0, name="Village", cost=3, coins=0, types=[CardType.ACTION], draw=1, actions=2
)
SMITHY = Card(
    vp=0,
    name="Smithy",
    cost=4,
    coins=0,
    types=[CardType.ACTION],
    draw=3,
)
MARKET = Card(
    vp=0,
    name="Market",
    cost=5,
    coins=1,
    types=[CardType.ACTION],
    draw=1,
    actions=1,
    buys=1,
)
LABORATORY = Card(
    vp=0, 
    name="Laboratory", 
    cost=5, 
    coins=0, 
    types=[CardType.ACTION], 
    draw=2, 
    actions=1
)
FESTIVAL = Card(
    vp=0, 
    name="Festival", 
    cost=5, 
    coins=2, 
    types=[CardType.ACTION], 
    actions=2, 
    buys=1
)

## special cases

#TODO: add special functions

COUNCIL_ROOM = Card(
    vp=0, 
    name="Council Room", 
    cost=5, 
    coins=0, 
    types=[CardType.ACTION],
    draw=4,
    buys=1,
    )
MERCHANT = Card(vp=0, name="Merchant", cost=3, coins=0, types=[CardType.ACTION])
MOAT = Card(
    vp=0, name="Moat", cost=2, coins=0, types=[CardType.ACTION, CardType.REACTION]
)
WITCH = Card(
    vp=0, name="Witch", cost=5, coins=0, types=[CardType.ACTION, CardType.ATTACK]
)
GARDENS = Card(vp=0, name="Gardens", cost=4, coins=0, types=[CardType.VICTORY])

DEFAULT_DECK = [COPPER, COPPER, COPPER, COPPER, COPPER, COPPER, COPPER, ESTATE, ESTATE, ESTATE]
