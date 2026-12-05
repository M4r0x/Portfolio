from abc import ABC, abstractmethod

from attrs import frozen

from cards import Card

type Choice = Card | None  # None = skip/end phase


@frozen
class PublicPlayerView:
    name: str
    deck: frozendict[Card, int]
    play_area: frozenset[Card]
    victory_points: int

@frozen
class PrivatePlayerView:
    name: str
    hand: frozenset[Card]
    draw_pile: frozenset[Card]
    discard_pile: frozenset[Card]
    actions: int
    buys: int
    coins: int

@frozen
class DecisionContext:
    name: str
    supply: frozendict[Card, int]
    turn: int
    player_views: frozenset[PublicPlayerView]
    private_view: PrivatePlayerView
    


class Controller(ABC):
    @abstractmethod
    def choose_action(
        self, context: DecisionContext, options: list[Card]
    ) -> Choice: ...
    @abstractmethod
    def choose_buy(self, context: DecisionContext, options: list[Card]) -> Choice: ...


class HumanController(Controller):

    def __init__(self):
        pass

    def choose_action(self, context: DecisionContext, options: list[Card]) -> Choice:
        print("choose an action card to play:")
        for i, card in enumerate(options):
            print(f"{i}: {card.name}")
            print("or type either 'skip' or '' to skip the action phase")

        while True:
            choice = input("your choice: ")
            if choice == "skip" or choice == "":
                return None
            try:
                index = int(choice)
                if 0 <= index < len(options):
                    return options[index]
            except ValueError:
                pass
            print("invalid choice, try again")

    def choose_buy(self, context: DecisionContext, options: list[Card]) -> Choice:
        print("choose a card to buy:")
        for i, card in enumerate(options):
            print(f"{i}: {card.name} (cost: {card.cost})")
        print("or type either 'skip' or '' to skip the buy phase")
        while True:
            choice = input("your choice: ")
            if choice == "skip" or choice == "":
                return None
            try:
                index = int(choice)
                if 0 <= index < len(options):
                    return options[index]
            except ValueError:
                pass
            print("invalid choice, try again")


class AIController(Controller):
    def choose_action(self, context: DecisionContext, options: list[Card]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, context: DecisionContext, options: list[Card]) -> Choice:
        raise NotImplementedError
