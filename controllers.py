from abc import ABC, abstractmethod

from cards import Card

# TODO: implement these

type Choice = Card | None  # None = skip/end phase


class Controller(ABC):
    @abstractmethod
    def choose_action(self, options: list[Card]) -> Choice: ...
    @abstractmethod
    def choose_buy(self, options: list[Card]) -> Choice: ...


class HumanController(Controller):
    def choose_action(self, options: list[Card]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, options: list[Card]) -> Choice:
        raise NotImplementedError


class AIController(Controller):
    def choose_action(self, options: list[Card]) -> Choice:
        raise NotImplementedError

    def choose_buy(self, options: list[Card]) -> Choice:
        raise NotImplementedError
