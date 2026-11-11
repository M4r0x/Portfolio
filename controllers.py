from abc import ABC, abstractmethod

from cards import Card

type Choice = Card | None  # None = skip/end phase


class Controller(ABC):
    @abstractmethod
    def choose_action(self, options: list[Card]) -> Choice: ...
    @abstractmethod
    def choose_buy(self, options: list[Card]) -> Choice: ...


class HumanController(Controller):
    def choose_action(self, options: list[Card]) -> Choice:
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

    def choose_buy(self, options: list[Card]) -> Choice:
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
    def choose_action(self, options: list[Card]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, options: list[Card]) -> Choice:
        raise NotImplementedError
