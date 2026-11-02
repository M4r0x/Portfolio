from abc import ABC, abstractmethod
import random

#kingdom cards:

#village +2 action +1 draw cost 3
#smithy +3 draw cost 4
#market +1 action +1 buy +1 coin +1 draw cost 5
#laboratory +2 draw +1 action cost 5
#festival +2 action +1 buy +$2 cost 5


#council room +4 draw +1 buy +1 (draw for each other player) cost 5
#merchant +1 draw +1 action +(first time you play silver this turn +$1) cost 3
#moat +2 cards | (reaction - blocks all enemy attacks while in hand) cost 2
#witch +2 cards (attack - each other player gains a curse) cost 5
#gardens 1vp for every 10 cards in deck (rounded down) cost 4

#money cards
#copper +$1 cost 0
#silver +$2 cost 3
#gold +$3 cost 6

#vp cards
#estate +1vp cost 2
#duchy +3vp cost 5
#province +6vp cost 8

# curse -1vp cost 0


class Player:
    state: PlayerState
    controller: Controller


class PlayerState:
    total_vp: int
    deck: list
    hand: list
    draw_pile: list
    discard_pile: list



class Controller(ABC):
    # not yet sure how decisions will be passed to this and the chosen decision 
    # returned or does it resolve the effect here? unsure
    
    pass

class HumanController(Controller):
    pass

class AIController(Controller):
    pass

class Game():
    #needs to be able to be instantiated with 2 preconfigured players 
    # to be able to easily create unit test for stuff like moat vs witch
    def __init__(self, seed: int, players: list[Player]):
        # each game has a different seed
        random.seed(seed)
        # mix the order of players to determine who starts and subsequent turn order
        random.shuffle(players) 
        
        self.seed: int  = seed 
        self.players: list[Player] = players

        
        


        
        

    
