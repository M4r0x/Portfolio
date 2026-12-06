from abc import ABC, abstractmethod

from attrs import frozen

from cards import Card

type Choice = Card | None  # None = skip/end phase

BLUE = "\033[34m"
RESET = "\033[0m"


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
        print(f"{BLUE}Human ({context.name}) choose an action card to play with hand: {", ".join(card.name for card in context.private_view.hand)}){RESET}")
        if not options:
            print(f"    {BLUE}no action cards available to play{RESET}")
            return None
        
        print(f"    {BLUE}available actions: {context.private_view.actions}{RESET}")
        for i, card in enumerate(options):
            print(f"    {BLUE}{i}: {card.name}{RESET}")
        print(f"    {BLUE}or type either 'skip' or '' to skip the action phase{RESET}")
        
        while True:
            
            choice = input(f"    {BLUE}your choice: {RESET}")
            if choice == "skip" or choice == "":
                return None
            try:
                index = int(choice)
                if 0 <= index < len(options):
                    print(f"    {BLUE}you chose to play {options[index].name}{RESET}")
                    return options[index]
            except ValueError:
                pass
            print(f"    {BLUE}invalid choice, try again{RESET}")

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        print(f"{BLUE}Human ({context.name}) choose a card to buy and add to deck. hand: {", ".join(card.name for card in context.private_view.hand)}, current deck: {", ".join(f'{count}* {item.name}' for item, count in context.player_views[context.name].deck.items())}{RESET}")
        if not options:
            print(f"    {BLUE}no cards available to buy{RESET}")
            return None
        print(f"    {BLUE}available buys: {context.private_view.buys}{RESET}")
        print(f"    {BLUE}available coins: {context.private_view.coins}{RESET}")

        for i, card in enumerate(options):
            print(f"    {BLUE}{i}: {card.name} (cost: {card.cost}){RESET}")
        print(f"    {BLUE}or type either 'skip' or '' to skip the buy phase{RESET}")
        while True:
            choice = input(f"    {BLUE}your choice: {RESET}")
            if choice == "skip" or choice == "":
                return None
            try:
                index = int(choice)
                if 0 <= index < len(options):
                    print(f"    {BLUE}you chose to buy {options[index].name}{RESET}")
                    return options[index]
            except ValueError:
                pass
            print(f"    {BLUE}invalid choice, try again{RESET}")


class AIController(Controller):
    def choose_action(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        raise NotImplementedError
