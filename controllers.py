from abc import ABC, abstractmethod


class Controller(ABC):
    # not yet sure how decisions will be passed to this and the chosen decision
    # returned or does it resolve the effect here? unsure
    @abstractmethod
    def play():
        pass


class HumanController(Controller):
    pass


class AIController(Controller):
    pass
