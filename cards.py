from enum import Enum, auto

from attrs import field, frozen


class CardType(Enum):
    ACTION = auto()
    TREASURE = auto()
    VICTORY = auto()
    CURSE = auto()
    ATTACK = auto()
    REACTION = auto()


@frozen
class Card:
    name: str
    types: frozenset[CardType] = field(converter=frozenset)
    victory_points: int = 0
    cost: int = 0
    coins: int = 0
    draw: int = 0
    buys: int = 0
    actions: int = 0


# treasure cards

COPPER = Card(
    victory_points=0, name="COPPER", cost=0, coins=1, types=[CardType.TREASURE]
)
SILVER = Card(
    victory_points=0, name="SILVER", cost=3, coins=2, types=[CardType.TREASURE]
)
GOLD = Card(victory_points=0, name="GOLD", cost=6, coins=3, types=[CardType.TREASURE])

# victory_points cards

ESTATE = Card(
    victory_points=1, name="ESTATE", cost=2, coins=0, types=[CardType.VICTORY]
)
DUCHY = Card(victory_points=3, name="DUCHY", cost=5, coins=0, types=[CardType.VICTORY])
PROVINCE = Card(
    victory_points=6, name="PROVINCE", cost=8, coins=0, types=[CardType.VICTORY]
)
CURSE = Card(victory_points=-1, name="CURSE", cost=0, coins=0, types=[CardType.CURSE])


# kingdom cards

## normal cases

VILLAGE = Card(
    name="VILLAGE",
    cost=3,
    types=[CardType.ACTION],
    draw=1,
    actions=2,
)
SMITHY = Card(
    name="SMITHY",
    cost=4,
    types=[CardType.ACTION],
    draw=3,
)
MARKET = Card(
    name="MARKET",
    cost=5,
    coins=1,
    types=[CardType.ACTION],
    draw=1,
    actions=1,
    buys=1,
)
LABORATORY = Card(
    name="LABORATORY",
    cost=5,
    types=[CardType.ACTION],
    draw=2,
    actions=1,
)
FESTIVAL = Card(
    name="FESTIVAL",
    cost=5,
    coins=2,
    types=[CardType.ACTION],
    actions=2,
    buys=1,
)

## special cases

COUNCIL_ROOM = Card(
    name="COUNCIL_ROOM",
    cost=5,
    types=[CardType.ACTION],
    draw=4,
    buys=1,
)
MERCHANT = Card(
    name="MERCHANT",
    cost=3,
    types=[CardType.ACTION],
    draw=1,
    actions=1,
)
MOAT = Card(
    name="MOAT",
    cost=2,
    types=[CardType.ACTION, CardType.REACTION],
    draw=2,
)
WITCH = Card(
    name="WITCH",
    cost=5,
    types=[CardType.ACTION, CardType.ATTACK],
    draw=2,
)
GARDENS = Card(name="GARDENS", cost=4, coins=0, types=[CardType.VICTORY])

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
