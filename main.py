import random

from cards import PROVINCE, Card
from players import Player, player_state

class PileEmpty(RuntimeError): ...
class PileNotFound(RuntimeError): ...


class Game:
    # needs to be able to be instantiated with 2 preconfigured players
    # to be able to easily create unit test for stuff like moat vs witch
    def __init__(
        self,
        seed: int,
        players: tuple[Player],
        kingdom: dict[Card, int],
        treasury: dict[Card, int],
        victory_cards: dict[Card, int],
        curses: dict[Card, int],
    ):
        # each game has a different seed

        self.players = players

        self._rng = random.Random(seed)
        self._seed = seed
        self._turn: int = 0
        self._supply = dict(kingdom | treasury | victory_cards | curses)

    def _pile_count(self, card: Card) -> int:
        if card not in self._supply.keys():
            raise PileNotFound(f"tried buying {card.name} from supply that isn't in supply: {self._supply}")
        return self._supply[card]

    @property
    def rng(self):
        return self._rng

    def play_game(self) -> list[Player]:
        # runs one full game and returns the winner(s), two players on a shared win
        # tests can skip this and call a single phase with prepared players
        for player in self.players:
            self.cleanup_phase(player)

        # the end condition is only checked between turns, as in the rules
        while not self.is_game_over():
            # the player list stays fixed, so the turn counter tells whose turn it is
            current_player = self.players[self._turn % len(self.players)]
            self.play_turn(current_player)
            self._turn += 1

        return self.determine_winners()

    def play_turn(self, player: Player) -> None:
        player.state.turn_increment()
        self.action_phase(player)
        self.buy_phase(player)
        self.cleanup_phase(player)

    def action_phase(self, player: Player) -> None:
        # TODO: give controller list of valid choices with skip? unsure

        # while the player has actions left and an action card in hand:
        #   ask the controller which action to play (None ends the phase)
        #   spend 1 action, move the card from hand to play area, resolve its effect
        raise NotImplementedError

    def buy_phase(self, player: Player) -> None:
        # TODO: give controller list of valid choices with skip? unsure

        # play all treasures from hand automatically and add up the coins
        # while the player has buys left:
        #   ask the controller what to buy (None ends the phase)
        #   spend 1 buy and the coins, gain the card from the supply
        raise NotImplementedError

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
        return empty_piles >= 3

    def determine_winners(self) -> list[Player]:
        # calculate each player's VP from all their cards, most VP wins
        # tie: the player with fewer turns wins, equal turns means a shared win
        winners = []
        for player in self.players:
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

    def resolve_card_play(self, player_state: player_state, card: Card) -> None:
        player_state.play_card(card=card, rng=self.rng)
        if card.effect is not None:
            card.effect(self, player_state)

    def resolve_card_gain(self, player_state: player_state, card: Card) -> None:
        if self._pile_count(Card) <= 0:
            return False
        player_state.gain(card)
        self._supply[card] -= 1
        return True
        
    def resolve_card_buy(self, player_state: player_state, card: Card) -> None:
        if self._pile_count(card) <= 0:
            raise PileEmpty(f"{player_state!r} tried buying {card.name} from empty pile - supply count: {self._supply[card]}")
        player_state.pay(card.cost)
        self.resolve_card_gain(player_state, card)

