import random
from collections.abc import Callable

from cards import COUNCIL_ROOM, CURSE, MOAT, PROVINCE, WITCH, Card, CardType
from players import Player, PlayerState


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
        kingdom: dict[Card, int],
        treasury: dict[Card, int],
        victory_cards: dict[Card, int],
        curses: dict[Card, int],
    ):
        # value validity checks

        if PROVINCE not in victory_cards:
            raise ValueError(
                f"no provinces provided in given victory_cards: {[card.name for card in victory_cards.keys()]}"
            )

        if (player_count := len(players)) > 6 or player_count < 2:
            raise ValueError(
                f"incorrect amount of players provided for game: {player_count}"
            )

        ## set implictely removes duplicates, works thanks to @define(eq=False)
        states = {player.state for player in players}
        if len(states) != len(players):
            raise ValueError("players must not share a PlayerState")

        ## check for duplicate cards in supply groups e.g., GARDENS in victory_cards and kingdom and then one of them being overwritten silently
        supply: dict[Card, int] = {}
        for piles in (kingdom, treasury, victory_cards, curses):
            duplicates = supply.keys() & piles.keys()
            if duplicates:
                raise ValueError(
                    f"cards in multiple supply groups: {[card.name for card in duplicates]}"
                )
            supply.update(piles)

        # value assignments

        self._effects: dict[Card, Callable[[PlayerState], None]] = {
            COUNCIL_ROOM: self._council_room,
            WITCH: self._witch,
        }
        self._supply = supply
        self._players = players
        self._rng = random.Random(seed)
        self._seed = seed
        self._turn: int = 0

    @property
    def seed(self) -> int:
        return self._seed

    def _other_players(self, my_state: PlayerState) -> tuple[Player, ...]:
        """All other players in turn order, starting with the one to the left."""
        states = [player.state for player in self._players]
        me = states.index(my_state)
        return self._players[me + 1 :] + self._players[:me]

    def _council_room(self, my_state: PlayerState) -> None:
        for player in self._other_players(my_state):
            player.state.draw(amount=1, rng=self._rng)

    def _witch(self, my_state: PlayerState) -> None:
        for player in self._other_players(my_state):
            if MOAT not in player.state.hand:
                self.gain_card(player_state=player.state, card=CURSE)

    def _pile_count(self, card: Card) -> int:
        if card not in self._supply:
            names = ", ".join(c.name for c in self._supply)
            raise PileNotFound(f"{card.name} is not in the supply ({names})")
        return self._supply[card]

    def run(self, max_player_turns: int = 200) -> list[Player]:
        # runs one full game and returns the winner(s), multiple players on a shared win
        # tests can skip this and call a single phase with prepared players
        for player in self._players:
            is_already_prepared = len(player.state.hand) > 0
            if is_already_prepared:
                continue
            self.cleanup_phase(player)

        # the end condition is only checked between turns, as in the rules
        while not self.is_game_over():
            if self._turn >= max_player_turns:
                raise TurnLimitReached(
                    f"no game end after {max_player_turns} player turns"
                )
            # the player list stays fixed, so the turn counter tells whose turn it is
            current_player = self._players[self._turn % len(self._players)]
            self.play_turn(current_player)
            self._turn += 1

        return self.determine_winners()

    def play_turn(self, player: Player) -> None:
        player.state.turn_increment()
        self.action_phase(player)
        self.buy_phase(player)
        self.cleanup_phase(player)

    def action_phase(self, player: Player) -> None:
        # let the player play action cards until they run out of actions or choose to stop
        while player.state.actions > 0:
            action_cards = [
                card
                for card in player.state.hand
                if CardType.ACTION in card.types and player.state.coins >= card.cost
            ]
            affordable_cards = [
                card for card in action_cards if player.state.coins >= card.cost
            ]
            chosen_action = player.controller.choose_action(affordable_cards)
            if chosen_action is None:
                break
            self.play_card(player_state=player.state, card=chosen_action)

    def buy_phase(self, player: Player) -> None:
        # first auto play all treasure cards in hand
        for card in player.state.hand:
            if CardType.TREASURE in card.types:
                self.play_card(player_state=player.state, card=card)

        # then let the player buy cards until they run out of buys or choose to stop
        while player.state.buys > 0:

            affordable_cards = [
                card
                for card in self._supply
                if player.state.coins >= card.cost and self._pile_count(card) > 0
            ]
            chosen_buy = player.controller.choose_buy(affordable_cards)
            if chosen_buy is None:
                break
            self.buy_card(player_state=player.state, card=chosen_buy)

    def cleanup_phase(self, player: Player) -> None:
        player.state.cleanup(self._rng)

    def is_game_over(self) -> bool:
        # the game ends if the provinces are empty
        if self._supply[PROVINCE] <= 0:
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

    def play_card(self, player_state: PlayerState, card: Card) -> None:
        player_state.play(card=card, rng=self._rng)
        if (effect := self._effects.get(card)) is not None:
            effect(player_state)

    def gain_card(self, player_state: PlayerState, card: Card) -> None:
        if self._pile_count(card) <= 0:
            return
        player_state.gain(card)
        self._supply[card] -= 1

    def buy_card(self, player_state: PlayerState, card: Card) -> None:
        if self._pile_count(card) <= 0:
            raise PileEmpty(
                f"tried buying {card.name} from empty pile - supply count: {self._supply[card]}"
            )
        player_state.pay(card.cost)
        self.gain_card(player_state, card)
