from abc import ABC


class Controller(ABC):
    # not yet sure how decisions will be passed to this and the chosen decision
    # returned or does it resolve the effect here? unsure
    @abstract
    def play():
        pass


class HumanController(Controller):
    pass


class AIController(Controller):
    pass
