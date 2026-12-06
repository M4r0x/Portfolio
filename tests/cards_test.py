import itertools
import random
import pytest
from controllers import RandomController
from game import Game
from players import Player, PlayerState
from cards import (
    Card,
    CardType,
    COPPER,
    SILVER,
    GOLD,
    VILLAGE,
    SMITHY,
    MARKET,
    LABORATORY,
    FESTIVAL,
    COUNCIL_ROOM,
    MERCHANT,
    WITCH,
    MOAT,
    CURSE,
    PROVINCE,
    DUCHY,
    ESTATE,
    GARDENS,
)

ALL_CARDS = [
    VILLAGE,
    SMITHY,
    MARKET,
    LABORATORY,
    FESTIVAL,
    COUNCIL_ROOM,
    MERCHANT,
    WITCH,
    MOAT,
    COPPER,
    SILVER,
    GOLD,
    VILLAGE,
    SMITHY,
    MARKET,
    LABORATORY,
    FESTIVAL,
    MOAT,
    CURSE,
    PROVINCE,
    DUCHY,
    ESTATE,
    GARDENS,
    WITCH,
    MERCHANT,
    COUNCIL_ROOM,
]

SEED = 42
RNG = random.Random(SEED)
player_counter = itertools.count(1)


def make_player(state: PlayerState | None = None) -> Player:
    if state is None:
        state = PlayerState()
    n = next(player_counter)
    controller = RandomController(RNG)
    return Player(name=f"TestPlayer{n}", controller=controller, state=state)


def make_game(player1: Player, player2: Player) -> Game:
    return Game(
        players=(player1, player2),
        kingdom={
            VILLAGE: 10,
            SMITHY: 10,
            MARKET: 10,
            LABORATORY: 10,
            FESTIVAL: 10,
            COUNCIL_ROOM: 10,
            MERCHANT: 10,
            MOAT: 10,
            WITCH: 10,
            GARDENS: 10,
        },
        victory_cards={PROVINCE: 8, DUCHY: 8, ESTATE: 8},
        display=None,
        seed=SEED,
    )


@pytest.mark.parametrize(
    "card",
    ALL_CARDS,
)
def test_card_play_changes_own_state(card: Card):
    """Test that playing a card changes the player's own state correctly"""
    player = make_player(PlayerState(hand=[card], buys=0))
    
      
    try:
        player.state.play(card, RNG)
        assert len(player.state.play_area) == 1
        assert player.state.play_area[-1] == card
        assert len(player.state.hand) == card.draw
    except ValueError:
        if frozenset([CardType.ACTION, CardType.TREASURE]) & card.types:
            # action and treasure cards should never raise value errors
            assert False
    
    assert player.state.actions == (
        1 + card.actions - 1 if CardType.ACTION in card.types else 1
    )
    assert player.state.coins == card.coins
    assert player.state.buys == card.buys
    if card != GARDENS:
        assert (
            player.state.victory_points == card.victory_points + 3
        )  # 3 from ESTATES in DEFAULT_DECK


@pytest.mark.parametrize(
    "hand, play_area",
    [
        ([SILVER], [MERCHANT]),
        ([SILVER, SILVER, SILVER], [MERCHANT, MERCHANT]),
        ([SILVER, SILVER], [MERCHANT, MERCHANT, MERCHANT]),
    ],
)
def test_merchant_silver_bonus(hand: list[Card], play_area: list[Card]):
    """Test that playing a Silver card with a Merchant in play gives the correct bonus"""
    player = make_player(PlayerState(hand=hand, discard_pile=[], play_area=play_area))
    player.state.play(SILVER, RNG)
    expected_coin_value = SILVER.coins + player.state.play_area.count(MERCHANT)
    # the first silver gets all the boni from MERCHANTS in play_area
    assert player.state.coins == expected_coin_value
    while SILVER in player.state.hand:
        player.state.play(SILVER, RNG)
        expected_coin_value += SILVER.coins
    # subsequently played SILVER shouldnt benefit from any boni afterwards
    assert player.state.coins == expected_coin_value


def test_witch():
    """Test that playing a Witch card adds a Curse to the opponent's discard pile"""
    attacker = make_player(PlayerState(hand=[WITCH, WITCH], actions=2, discard_pile=[]))
    defender = make_player(PlayerState(discard_pile=[], actions=0))
    game = make_game(attacker, defender)
    game.play_card(player=attacker, card=WITCH)
    assert defender.state.discard_pile.count(CURSE) == 1 
    assert defender.state.deck[CURSE] == 1
    game.gain_card(defender, MOAT)
    defender.state.cleanup(RNG)  # defenders hand should contain 1 CURSE and 1 MOAT now
    game.play_card(player=attacker, card=WITCH)
    assert (
        defender.state.deck[CURSE] == 1
    )  # MOAT should've prevented additional CURSE from being added


def test_council_room():
    """Test that playing a Council Room card adds a card draw to the opponents hand"""
    player1 = make_player(
        PlayerState(hand=[COUNCIL_ROOM], discard_pile=[GOLD, GOLD, GOLD, GOLD, GOLD])
    )
    player2 = make_player(PlayerState(hand=[], discard_pile=[GOLD]))
    game = make_game(player1, player2)
    assert len(player1.state.hand) == 1
    assert len(player2.state.hand) == 0
    game.play_card(player1, COUNCIL_ROOM)
    assert (
        len(player1.state.hand) == 4
    )  # council room gives 4 draw, make sure we dont have more from additional draw effect
    assert len(player2.state.hand) == 1


def test_gardens():
    """Test that gardens correctly affect victory points"""
    player1 = make_player(PlayerState(discard_pile=[GOLD]))
    player2 = make_player(PlayerState())
    assert player1.state.victory_points == 0
    assert player2.state.victory_points == 3
    player1.state.gain(GARDENS)
    assert player1.state.victory_points == 0
    player2.state.gain(GARDENS)
    assert player2.state.victory_points == 4
    for _ in range(11):
        player1.state.gain(GARDENS)
    assert (
        player1.state.victory_points == 12
    )  # vp = total_cards_amount // 10 * gardens_amount => 13 * (12//10)
