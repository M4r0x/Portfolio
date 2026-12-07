import sys
from typing import TextIO, override

from attrs import field, frozen

from cards import CURSE, SILVER, MERCHANT, Card, CardType
from players import Player

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BOLD = "\033[1m"
RESET = "\033[0m"


@frozen
class GameView:
    seed: int
    turn: int
    supply: frozendict[Card, int] = field(converter=frozendict[Card, int])  # pyright: ignore[reportCallIssue, reportArgumentType, reportGeneralTypeIssues, reportUnknownVariableType]
    players: tuple[Player, ...] = field(converter=tuple[Player, ...])


class GameDisplay:
    """Base class: every event does nothing by default, so it is also the 'off' display."""

    def __init__(self, out: TextIO = sys.stdout) -> None:
        self._out = out

    def _write(self, message: str) -> None:
        print(message, file=self._out)

    def card_played(
        self, player: Player, card: Card, cards_drawn: tuple[Card, ...]
    ) -> None: ...
    def card_bought(self, player: Player, card: Card) -> None: ...
    def card_gained(self, player: Player, card: Card) -> None: ...
    def game_started(self, view: GameView) -> None: ...
    def show_game_state(self, view: GameView) -> None: ...
    def player_ran_out_of_actions(self, player: Player) -> None: ...
    def player_rated_out_of_buys(self, player: Player) -> None: ...
    def player_ran_out_of_coins(self, player: Player) -> None: ...
    def player_ran_out_of_cards(self, player: Player) -> None: ...
    def player_ended_turn(self, player: Player) -> None: ...
    


class ConsoleDisplay(GameDisplay):
    """A display that prints events to the console."""

    @override
    def card_played(
        self, player: Player, card: Card, cards_drawn: tuple[Card, ...]
    ) -> None:
        if CardType.TREASURE in card.types:
            self._write(f"{YELLOW}{card.name}{RESET} was auto played for {BOLD}{player.name}{RESET} ")
        else:
            self._write(f"{BOLD}{player.name}{RESET} played {YELLOW}{card.name}{RESET}")
        if card.actions > 0:
            self._write(f"    {GREEN}+{card.actions} actions{RESET}")
        if card.buys > 0:
            self._write(f"    {GREEN}+{card.buys} buys{RESET}")
        if card.coins > 0:
            self._write(f"    {GREEN}+{card.coins} coins{RESET}")
            if player.state.play_area.count(MERCHANT) > 0 and card == SILVER:
                self._write(
                    f"    {GREEN}+{player.state.play_area.count(MERCHANT)} coins from Merchant{RESET}"
                )

        if cards_drawn:
            self._write(f"    {GREEN}drew{RESET}: {', '.join(f'{YELLOW}{card.name}{RESET}' for card in cards_drawn)}")

    @override
    def card_bought(self, player: Player, card: Card) -> None:
        self._write(f"{BOLD}{player.name}{RESET} {GREEN}bought{RESET} {YELLOW}{card.name}{RESET}")

    @override
    def card_gained(self, player: Player, card: Card) -> None:
        if card is CURSE:
            self._write(f"{BOLD}{player.name}{RESET} {RED}gained{RESET} {YELLOW}{card.name}{RESET}")
        else:
            self._write(f"{BOLD}{player.name}{RESET} {GREEN}gained{RESET} {YELLOW}{card.name}{RESET}")

    @override
    def show_game_state(self, view: GameView) -> None:
        self._write(
            "-x--------------------------------------------------------------------------------------------x-"
        )
        self._write(f"Game state at turn {YELLOW}{view.turn}{RESET}, round {YELLOW}{view.turn // len(view.players)}{RESET}:")
        self._write(f"Supply:")
        for card, count in view.supply.items():
            self._write(
                f"    {YELLOW}{card.name}{RESET}: {YELLOW+str(count) if count > 0 else RED+str(count)}{RESET}"
            )
        self._write(f"Players:")
        for player in view.players:
            self._write(f"    {BOLD}{player.name}{RESET}:")
            self._write(
                f"        deck: {', '.join(f'{YELLOW}{count}* {item.name}{RESET}' for item, count in player.state.deck.items())}"
            )
            self._write(
                f"        hand: {', '.join(f'{YELLOW}{card.name}{RESET}' for card in player.state.hand)}"
            )
            self._write(
                f"        play area: {', '.join(f'{YELLOW}{card.name}{RESET}' for card in player.state.play_area)}"
            )
        self._write(
            "-x--------------------------------------------------------------------------------------------x-"
        )

    @override
    def game_started(self, view: GameView) -> None:
        self._write(
            f"{GREEN}Game started with seed {YELLOW}{view.seed}{RESET} and {YELLOW}{len(view.players)}{RESET} players{RESET}"
        )

    @override
    def player_ran_out_of_actions(self, player: Player) -> None:
        self._write(f"{RED}{BOLD}{player.name}{RESET} ran out of actions{RESET}")

    @override
    def player_rated_out_of_buys(self, player: Player) -> None:
        self._write(f"{RED}{BOLD}{player.name}{RESET} ran out of buys{RESET}")

    @override
    def player_ran_out_of_coins(self, player: Player) -> None:
        self._write(f"{RED}{BOLD}{player.name}{RESET} ran out of coins{RESET}")

    @override
    def player_ran_out_of_cards(self, player: Player) -> None:
        self._write(f"{RED}{BOLD}{player.name}{RESET} ran out of cards{RESET}")
        
    @override
    def player_ended_turn(self, player: Player) -> None:
        self._write(f"{YELLOW}{BOLD}{player.name}{RESET} ended their turn{RESET}")
