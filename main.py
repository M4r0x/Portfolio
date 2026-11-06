from abc import ABC, abstractmethod
import random
from cards import Card
from players import Player, PlayerState



class Game():
    #needs to be able to be instantiated with 2 preconfigured players 
    # to be able to easily create unit test for stuff like moat vs witch
    def __init__(self, seed: int, players: list[Player], kingdom: dict[Card, list[Card]], treasury: dict[Card, list[Card]], victory_cards: dict[Card, list[Card]], curses: list[Card]):
        # each game has a different seed
        self._rng = random.Random(seed)
        self._seed = seed 
        self._players = players
        self._turn : int = 0
        self._kingdom = kingdom
        self._treasury = treasury
        self._victory_cards = victory_cards
        self._curses = curses
        

    def play_game(self) -> list[Player]:
        # runs one full game and returns the winner(s), two players on a shared win
        # tests can skip this and call a single phase with prepared players
        self.start()

        # the end condition is only checked between turns, as in the rules
        while not self.is_game_over():
            # the player list stays fixed, so the turn counter tells whose turn it is
            current_player = self._players[self._turn % len(self._players)]
            self.play_turn(current_player)
            self._turn += 1

        return self.determine_winners()

    def start(self) -> None:
        # every player draws their first 5 cards
        # (not in __init__, so that prepared hands in tests stay untouched)
        raise NotImplementedError

    def play_turn(self, player: Player) -> None:
        # TODO
        player.state.actions = 1
        player.state.buy = 1
        player.state.coins = 0
        self.action_phase(player)
        self.buy_phase(player)
        self.cleanup_phase(player)

    def action_phase(self, player: Player) -> None:
        
        # while the player has actions left and an action card in hand:
        #   ask the controller which action to play (None ends the phase)
        #   spend 1 action, move the card from hand to play area, resolve its effect
        raise NotImplementedError

    def buy_phase(self, player: Player) -> None:
        # play all treasures from hand automatically and add up the coins
        # while the player has buys left:
        #   ask the controller what to buy (None ends the phase)
        #   spend 1 buy and the coins, gain the card from the supply
        raise NotImplementedError

    def cleanup_phase(self, player: Player) -> None:
        # move all cards from hand and play area to the discard pile
        # draw 5 new cards now, so that Moat is in hand during the opponent's turn
        raise NotImplementedError

    def is_game_over(self) -> bool:
        # the game ends if the provinces are empty or any 3 supply piles are empty
        # VP don't matter here
        raise NotImplementedError

    def determine_winners(self) -> list[Player]:
        # calculate each player's VP from all their cards, most VP wins
        # tie: the player with fewer turns wins, equal turns means a shared win
        raise NotImplementedError

    def draw(playerState: PlayerState, amount: int) -> None:
        pass

    def discard(playerState: PlayerState, cards: list[Card]) -> None:
        pass

    def buy(playerState: PlayerState, card: Card) -> None:
        # reference playerState
        # reference kingdom
        pass




        
        


        
        

    
