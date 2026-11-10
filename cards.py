from collections.abc import Callable
from enum import Enum, auto
from typing import TYPE_CHECKING

from attrs import field, frozen

from players import PlayerState

if (
    TYPE_CHECKING
):  # only imported for the type checker, so no circular import at runtime
    from main import Game


class CardNotFound(RuntimeError):
    """Raised when a card is attempted to be accessed that wasn't found"""


type Effect = Callable[[Game, PlayerState], None]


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
    effect: Effect | None = field(default=None, eq=False)

# TODO: refactor these functions with Game class to accomodate gain

def council_room(game: Game, my_state: PlayerState) -> None:
    for player in game.players:
        if player.state is not my_state:
            player.state.draw(amount=1, rng=game.rng)


def witch(game: Game, my_state: PlayerState) -> None:
    for player in game.players:
        if player.state is not my_state and MOAT not in player.state.hand:
            game.gain_card(player_state=player.state, card=CURSE)


# treasure cards

COPPER = Card(
    victory_points=0, name="Copper", cost=0, coins=1, types=[CardType.TREASURE]
)
SILVER = Card(
    victory_points=0, name="Silver", cost=3, coins=2, types=[CardType.TREASURE]
)
GOLD = Card(victory_points=0, name="Gold", cost=6, coins=3, types=[CardType.TREASURE])

# victory_points cards

ESTATE = Card(victory_points=1, name="Estate", cost=2, coins=0, types=[CardType.VICTORY])
DUCHY = Card(victory_points=3, name="DUCHY", cost=5, coins=0, types=[CardType.VICTORY])
PROVINCE = Card(
    victory_points=6, name="Province", cost=8, coins=0, types=[CardType.VICTORY]
)
CURSE = Card(victory_points=-1, name="Curse", cost=0, coins=0, types=[CardType.CURSE])


# kingdom cards

## normal cases

VILLAGE = Card(
    name="Village",
    cost=3,
    types=[CardType.ACTION],
    draw=1,
    actions=2,
)
SMITHY = Card(
    name="Smithy",
    cost=4,
    types=[CardType.ACTION],
    draw=3,
)
MARKET = Card(
    name="Market",
    cost=5,
    coins=1,
    types=[CardType.ACTION],
    draw=1,
    actions=1,
    buys=1,
)
LABORATORY = Card(
    name="Laboratory",
    cost=5,
    types=[CardType.ACTION],
    draw=2,
    actions=1,
)
FESTIVAL = Card(
    name="Festival",
    cost=5,
    coins=2,
    types=[CardType.ACTION],
    actions=2,
    buys=1,
)

## special cases

COUNCIL_ROOM = Card(
    name="Council Room",
    cost=5,
    types=[CardType.ACTION],
    draw=4,
    buys=1,
    effect=council_room,
)
MERCHANT = Card(
    name="Merchant",
    cost=3,
    types=[CardType.ACTION],
    draw=1,
    actions=1,
)
MOAT = Card(
    name="Moat",
    cost=2,
    types=[CardType.ACTION, CardType.REACTION],
    draw=2,
)
WITCH = Card(
    name="Witch",
    cost=5,
    types=[CardType.ACTION, CardType.ATTACK],
    draw=2,
    effect=witch,
)
GARDENS = Card(
    name="Gardens", cost=4, coins=0, types=[CardType.VICTORY]
)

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
