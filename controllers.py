from abc import ABC, abstractmethod

from attrs import frozen

from cards import Card

type Choice = Card | None  # None = skip/end phase


@frozen
class PublicPlayerView:
    deck: frozendict[Card, int]
    play_area: frozenset[Card]
    victory_points: int

@frozen
class PrivatePlayerView:
    name: str
    hand: tuple[Card, ...]
    draw_pile: tuple[Card, ...]
    discard_pile: tuple[Card, ...]
    actions: int
    buys: int
    coins: int

@frozen
class DecisionContext:
    name: str
    supply: frozendict[Card, int]
    turn: int
    player_views: frozendict[str, PublicPlayerView]
    private_view: PrivatePlayerView
    


class Controller(ABC):
    @abstractmethod
    def choose_action(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice: ...
    @abstractmethod
    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice: ...


class HumanController(Controller):

    def __init__(self):
        pass

    def choose_action(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        print(f"Human ({context.name}) choose an action card to play with hand: {", ".join(card.name for card in context.private_view.hand)})")
        if not options:
            print("no action cards available to play")
            return None
        
        print(f"available actions: {context.private_view.actions}")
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
                    print(f"you chose to play {options[index].name}")
                    return options[index]
            except ValueError:
                pass
            print("invalid choice, try again")

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        print(f"Human ({context.name}) choose a card to buy and add to deck. hand: {", ".join(card.name for card in context.private_view.hand)}, current deck: {", ".join(f'{count}* {item.name}' for item, count in context.player_views[context.name].deck.items())}")
        if not options:
            print("no cards available to buy")
            return None
        print(f"available buys: {context.private_view.buys}")
        print(f"available coins: {context.private_view.coins}")
        
        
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
                    print(f"you chose to buy {options[index].name}")
                    return options[index]
            except ValueError:
                pass
            print("invalid choice, try again")


class AIController(Controller):
    def choose_action(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        raise NotImplementedError
