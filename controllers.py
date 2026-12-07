from abc import ABC, abstractmethod
import random

from attrs import frozen

from cards import GOLD, PROVINCE, SILVER, Card, CardType
from genome import Genome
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
    def choose_buy(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice: ...


class HumanController(Controller):

    def __init__(self):
        pass

    def choose_action(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice:
        print(
            f"{BLUE}Human ({context.name}) choose an action card to play with hand: {", ".join(card.name for card in context.private_view.hand)}){RESET}"
        )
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
        print(
            f"{BLUE}Human ({context.name}) choose a card to buy and add to deck. hand: {", ".join(card.name for card in context.private_view.hand)}, current deck: {", ".join(f'{count}* {item.name}' for item, count in context.player_views[context.name].deck.items())}{RESET}"
        )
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


class RandomController(Controller):
    def __init__(self, rng: random.Random):
        self.rng = rng

    def choose_action(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice:
        if not options:
            return None
        return self.rng.choice(options)

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        if not options:
            return None
        return self.rng.choice(options)


class BigMoneyController(Controller):
    """source: https://wiki.dominionstrategy.com/index.php/Money_strategies"""

    def __init__(self):
        pass

    def choose_action(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice:
        # BigMoney never buys action cards, therefore it will never play any
        return None

    def _safe_prio_buy(self, options: tuple[Card, ...], card: Card) -> Choice:
        if card not in options:
            if card == PROVINCE:
                return self._safe_prio_buy(options, GOLD)
            if card == GOLD: 
                return self._safe_prio_buy(options, SILVER)
            return None
        return card

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        current_coins = context.private_view.coins
        match current_coins:
            case c if c >= 8:
                return self._safe_prio_buy(options, PROVINCE)
            case c if c >= 6:
                return self._safe_prio_buy(options, GOLD)
            case c if c >= 3:
                return self._safe_prio_buy(options, SILVER)
            case _:
                return None


class EvolutionaryController(Controller):
    
    def __init__(self, genome: Genome):
            self._genome = genome
    
    def _action_priority(self, card: Card) -> tuple[bool, int, bool, int, int]:
        """Sort key for choose_action: the higher the tuple, the earlier the card is played."""
        return (
            card.actions >= 1,             # 1. non-terminal before terminal
            card.actions,                  # 2. more +actions first (villages before cantrips)
            CardType.ATTACK in card.types, # 3. attacks first among equals
            card.draw,                     # 4. more draw first
            card.coins,                    # 5. more coins as tiebreaker
        )
        
    def choose_action(
        self, context: DecisionContext, options: tuple[Card, ...]
    ) -> Choice:
        # simple heuristic
        if not options:
            return None
        return max(options, key=self._action_priority)

    def choose_buy(self, context: DecisionContext, options: tuple[Card, ...]) -> Choice:
        deck = context.player_views[context.name].deck
        for rule in self._genome.rules:
            if rule.card not in options:
                continue
            if context.private_view.coins >= rule.max_coins:
                continue
            if deck.get(rule.card, None) and deck[rule.card] >= rule.max_copies:
                continue
            if context.supply[PROVINCE] > rule.max_provinces_left:
                continue
            return rule.card
        return None
    
    

        
