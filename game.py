import random
from collections.abc import Callable

from cards import (
    COUNCIL_ROOM,
    CURSE,
    DUCHY,
    ESTATE,
    FESTIVAL,
    GARDENS,
    GOLD,
    LABORATORY,
    MARKET,
    MERCHANT,
    SILVER,
    COPPER,
    MOAT,
    PROVINCE,
    SMITHY,
    VILLAGE,
    WITCH,
    Card,
    CardType,
)
from game_display import GameDisplay, GameView
from players import Player, PlayerState
from controllers import DecisionContext, PublicPlayerView, PrivatePlayerView


class TurnLimitReached(RuntimeError): ...


class PileEmpty(RuntimeError): ...


class PileNotFound(RuntimeError): ...


class Game:
    # needs to be able to be instantiated with 2 preconfigured players
    # to be able to easily create unit test for stuff like moat vs witch
    def __init__(
        self,
        seed: int,
        players: tuple[Player, ...],
        kingdom: dict[Card, int] | None = None,
        victory_cards: dict[Card, int] | None = None,
        curses: dict[Card, int] | None = None,
        treasury: dict[Card, int] | None = None,
        display: GameDisplay | None = None,
    ):
        self._effects: dict[Card, Callable[[PlayerState], None]] = {
            COUNCIL_ROOM: self._evoke_council_room,
            WITCH: self._evoke_witch,
        }

        self._players = players
        self._victory_cards: dict[Card, int] = {}
        self._treasury: dict[Card, int] = {}
        self._curses: dict[Card, int] = {}
        self._kingdom: dict[Card, int] = {}
        self._supply: dict[Card, int] = {}
        self._rng = random.Random(seed)
        self._seed = seed
        self._turn: int = 0
        if display is None:
            self._display = GameDisplay()
        else:
            self._display = display
            
        self._setup_default_piles(kingdom, victory_cards, curses, treasury)
        self._check_state_validity()

    def _setup_default_piles(
        self,
        kingdom_cards: dict[Card, int] | None = None,
        victory_cards: dict[Card, int] | None = None,
        curse_cards: dict[Card, int] | None = None,
        treasury_cards: dict[Card, int] | None = None,
    ) -> None:
        treasury_default: dict[Card, int] = {}
        curses_default: dict[Card, int] = {}
        victory_default: dict[Card, int] = {}

        kingdom_default: dict[Card, int] = {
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
        }
        match len(self._players):
            case 2:
                victory_default = {PROVINCE: 8, DUCHY: 8, ESTATE: 8}
                treasury_default = {COPPER: 46, SILVER: 40, GOLD: 30}
            case 3:
                victory_default = {PROVINCE: 12, DUCHY: 12, ESTATE: 12}
                treasury_default = {COPPER: 39, SILVER: 40, GOLD: 30}
            case 4:
                victory_default = {PROVINCE: 12, DUCHY: 12, ESTATE: 12}
                treasury_default = {COPPER: 32, SILVER: 40, GOLD: 30}
            case 5:
                victory_default = {PROVINCE: 15, DUCHY: 12, ESTATE: 12}
                treasury_default = {COPPER: 85, SILVER: 80, GOLD: 60}
            case 6:
                victory_default = {PROVINCE: 18, DUCHY: 12, ESTATE: 12}
                treasury_default = {COPPER: 85, SILVER: 80, GOLD: 60}
            case _:
                raise ValueError("Number of players must be between 2 and 6")

        curses_default = {CURSE: len(self._players) * 10 - 10}

        self._victory_cards = victory_cards or victory_default
        self._treasury = treasury_cards or treasury_default
        self._curses = curse_cards or curses_default
        self._kingdom = kingdom_cards or kingdom_default
        self._supply = self._victory_cards | self._treasury | self._curses | self._kingdom

    def _check_state_validity(self):
        if PROVINCE not in self._victory_cards:
            raise ValueError(
                f"no provinces provided in given victory_cards: {[card.name for card in self._victory_cards.keys()]}"
            )

        if (player_count := len(self._players)) > 6 or player_count < 2:
            raise ValueError(
                f"incorrect amount of players provided for game: {player_count}"
            )

        # set implictely removes duplicates, works thanks to @define(eq=False)
        states = {player.state for player in self._players}
        if len(states) != len(self._players):
            raise ValueError("players must not share a PlayerState")

        # check for duplicate cards in supply groups e.g., GARDENS in victory_cards and kingdom and then one of them being overwritten silently
        supply: dict[Card, int] = {}
        for piles in (self._kingdom, self._treasury, self._victory_cards, self._curses):
            duplicates = supply.keys() & piles.keys()
            if duplicates:
                raise ValueError(
                    f"cards in multiple supply groups: {[card.name for card in duplicates]}"
                )
            supply.update(piles)

        # check for negative pile counts
        for card, count in supply.items():
            if count < 0:
                raise ValueError(f"negative pile count for {card.name}: {count})")

        player_names = set(player.name for player in self._players)
        if len(player_names) != len(self._players):
            raise ValueError("players must not share a name")

    # might want to move these somewhere else in the future, if the game class gets too big
    def _evoke_council_room(self, state: PlayerState) -> None:
        for player in self._get_other_players(state):
            player.state.draw(amount=1, rng=self._rng)

    def _evoke_witch(self, state: PlayerState) -> None:
        for player in self._get_other_players(state):
            # might want to move this logic into the player class in the future
            if MOAT not in player.state.hand:
                self.gain_card(player=player, card=CURSE)

    def _get_other_players(self, state: PlayerState) -> tuple[Player, ...]:
        """All other players in turn order, starting with the one to the left."""
        states = [player.state for player in self._players]
        me = states.index(state)
        return self._players[me + 1 :] + self._players[:me]

    def _get_pile_count(self, card: Card) -> int:
        if card not in self._supply:
            names = ", ".join(c.name for c in self._supply)
            raise PileNotFound(f"{card.name} is not in the supply ({names})")
        return self._supply[card]

    def _create_choice_context(self, me: Player) -> DecisionContext:
        player_views: dict[str, PublicPlayerView] = {}
        for player in self._players:
            player_views[player.name] = PublicPlayerView(
                deck=frozendict(player.state.deck),  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
                play_area=frozenset(player.state.play_area),
                victory_points=player.state.victory_points,
            )

        private_view = PrivatePlayerView(
            name=me.name,
            hand=me.state.hand,
            draw_pile=me.state.draw_pile,
            discard_pile=me.state.discard_pile,
            actions=me.state.actions,
            buys=me.state.buys,
            coins=me.state.coins,
        )

        return DecisionContext(
            name=me.name,
            supply=frozendict(self._supply),  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
            turn=self._turn,
            player_views=frozendict(player_views),  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
            private_view=private_view,
        )

    def run(self, max_player_turns: int = 200) -> tuple[Player, ...]:
        # runs one full game and returns the winner(s), multiple players on a shared win
        # tests can skip this and call a single phase with prepared players

        self._display.game_started(
            GameView(
                seed=self._seed,
                turn=self._turn,
                supply=frozendict(self._supply),  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
                players=tuple(self._players),
            )
        )

        for player in self._players:
            is_already_prepared = len(player.state.hand) > 0
            if is_already_prepared:
                continue
            self.launch_cleanup_phase(player)

        # the end condition is only checked between turns, as in the rules
        while not self.is_game_over():

            if self._turn % len(self._players) == 0:
                self._display.show_game_state(
                    GameView(
                        seed=self._seed,
                        turn=self._turn,
                        supply=frozendict(self._supply),  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
                        players=tuple(self._players),
                    )
                )

            if self._turn >= max_player_turns:
                raise TurnLimitReached(
                    f"no game end after {max_player_turns} player turns"
                )
            # the player list stays fixed, so the turn counter tells whose turn it is
            current_player = self._players[self._turn % len(self._players)]
            self.play_turn(current_player)
            self._turn += 1

        return tuple(self.determine_winners())

    def play_turn(self, player: Player) -> None:
        player.state.turn_increment()
        self.launch_action_phase(player)
        self.launch_buy_phase(player)
        self.launch_cleanup_phase(player)

    def launch_action_phase(self, player: Player) -> None:
        # let the player play action cards until they run out of actions or choose to stop
        while player.state.actions > 0:

            actionable_cards: list[Card] = []
            for card in player.state.hand:
                if CardType.ACTION in card.types:
                    actionable_cards.append(card)

            context = self._create_choice_context(player)
            chosen_action = player.controller.choose_action(
                context, tuple(actionable_cards)
            )
            if chosen_action is None:
                break

            self.play_card(player, card=chosen_action)

    def launch_buy_phase(self, player: Player) -> None:
        # first auto play all treasure cards in hand
        for card in player.state.hand:
            if CardType.TREASURE in card.types:
                self.play_card(player, card=card)

        # then let the player buy cards until they run out of buys or choose to stop
        while player.state.buys > 0:

            buyable_cards: list[Card] = []
            for card, count in self._supply.items():
                if count <= 0:
                    continue
                if player.state.coins >= card.cost:
                    buyable_cards.append(card)

            context = self._create_choice_context(player)
            chosen_buy = player.controller.choose_buy(context, tuple(buyable_cards))
            if chosen_buy is None:
                break

            self.buy_card(player, card=chosen_buy)

    def launch_cleanup_phase(self, player: Player) -> None:
        player.state.cleanup(self._rng)

    def is_game_over(self) -> bool:
        # the game ends if the provinces are empty
        if self._get_pile_count(PROVINCE) <= 0:
            return True

        # or any 3 supply piles are empty
        empty_piles = 0
        for count in self._supply.values():
            if count <= 0:
                empty_piles += 1

        if len(self._players) < 5:
            return empty_piles >= 3

        return empty_piles >= 4

    def determine_winners(self) -> list[Player]:
        # calculate each player's victory_points from all their cards, most victory_points wins
        # tie: the player with fewer turns wins, equal turns means a shared win
        winners = []
        for player in self._players:

            if len(winners) == 0:
                winners = [player]
                continue

            more_vp = player.state.victory_points > winners[0].state.victory_points
            same_vp = player.state.victory_points == winners[0].state.victory_points
            fewer_turns = player.state.turn < winners[0].state.turn
            same_turns = player.state.turn == winners[0].state.turn

            if more_vp or (same_vp and fewer_turns):
                winners = [player]
            elif same_vp and same_turns:
                winners.append(player)
        return winners

    def play_card(self, player: Player, card: Card) -> None:
        cards_drawn: tuple[Card, ...] = player.state.play(card=card, rng=self._rng)
        if (effect := self._effects.get(card)) is not None:
            effect(player.state)
        self._display.card_played(player, card, cards_drawn)

    def gain_card(self, player: Player, card: Card) -> None:
        if self._get_pile_count(card) <= 0:
            return
        player.state.gain(card)
        self._supply[card] -= 1
        self._display.card_gained(player, card)

    def buy_card(self, player: Player, card: Card) -> None:
        if self._get_pile_count(card) <= 0:
            raise PileEmpty(
                f"tried buying {card.name} from empty pile - supply count: {self._supply[card]}"
            )
        player.state.pay(card.cost)
        self._display.card_bought(player=player, card=card)
        self.gain_card(player, card)
