from dataclasses import dataclass, field
from typing import List, Optional, Set

RANKS_32 = ["7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["S", "H", "D", "C"]  # пики, червы, бубны, трефы
SUIT_LABELS = {"S": "♠", "H": "♥", "D": "♦", "C": "♣"}
CARD_POINTS = {"A": 11, "10": 10, "K": 4, "Q": 3, "J": 2,
               "9": 0, "8": 0, "7": 0}


def valid_card(card: str) -> bool:
    return isinstance(card, str) and len(card) >= 2 and card[0] in SUITS and card[1:] in RANKS_32


@dataclass
class TableRules:
    deck_size: int = 32
    egg_threshold: int = 60
    egg_eyes_reward: int = 4
    target_eyes: int = 12
    eggs_enabled: bool = True
    eyes_enabled: bool = True
    dump_ace_enabled: bool = True
    hidden_score_or_tricks: bool = True


@dataclass
class HelperState:
    rules: TableRules = field(default_factory=TableRules)
    my_eyes: int = 0
    opp_eyes: int = 0
    trump_suit: Optional[str] = None
    my_hand: List[str] = field(default_factory=list)
    trick_cards: List[str] = field(default_factory=list)
    played_cards: Set[str] = field(default_factory=set)

    def total_points_in_deck(self) -> int:
        return sum(CARD_POINTS.values()) * 4

    def remaining_points(self) -> int:
        known = self.played_cards | set(self.my_hand) | set(self.trick_cards)
        return max(0, self.total_points_in_deck() -
                   sum(CARD_POINTS.get(c[1:], 0) for c in known if valid_card(c)))

    def remaining_trumps(self) -> List[str]:
        if not self.trump_suit:
            return []
        known = self.played_cards | set(self.my_hand) | set(self.trick_cards)
        return [f"{self.trump_suit}{r}" for r in RANKS_32
                if f"{self.trump_suit}{r}" not in known]

    def commit_trick_to_played(self) -> int:
        cards = [c for c in self.trick_cards if valid_card(c)]
        points = sum(CARD_POINTS[c[1:]] for c in cards)
        self.played_cards.update(cards)
        self.trick_cards.clear()
        return points

    def new_round(self) -> None:
        self.trump_suit = None
        self.my_hand.clear()
        self.trick_cards.clear()
        self.played_cards.clear()
        self.my_eyes = 0
        self.opp_eyes = 0


def card_points(card: str) -> int:
    return CARD_POINTS.get(card[1:], 0) if valid_card(card) else 0


def suggest_move(state: HelperState) -> str:
    hand = [c for c in state.my_hand if valid_card(c)]
    table = [c for c in state.trick_cards if valid_card(c)]
    if not hand:
        return "Укажите карты в руке для подсказки."

    trick_pts = sum(card_points(c) for c in table)
    rem_pts = state.remaining_points()
    rem_trumps = state.remaining_trumps()
    need = max(0, state.rules.target_eyes - state.my_eyes)
    lead_suit = table[0][0] if table else None
    in_suit = [c for c in hand if lead_suit and c[0] == lead_suit]
    trumps = [c for c in hand if state.trump_suit and c[0] == state.trump_suit]
    egg_finisher = (state.rules.eggs_enabled and state.rules.eyes_enabled
                    and need <= state.rules.egg_eyes_reward)

    meta = (f"Глаза {state.my_eyes}/{state.rules.target_eyes} "
            f"(соп. {state.opp_eyes}) | Осталось очков ~{rem_pts} | "
            f"Неизвестных козырей: {len(rem_trumps)}")
    if state.rules.hidden_score_or_tricks:
        meta += " | Счёт скрыт"

    if not table:
        non_trumps = [c for c in hand if c[0] != state.trump_suit]
        if len(rem_trumps) <= 2 and non_trumps:
            chosen = max(non_trumps, key=card_points)
            return f"Рассмотрите ход {chosen}. [{meta}]"
        chosen = min(hand, key=lambda c: (c[0] == state.trump_suit, card_points(c)))
        return f"Рассмотрите ход {chosen}, сохраняя сильные карты. [{meta}]"

    if in_suit:
        chosen = (max if trick_pts >= 10 or egg_finisher else min)(in_suit, key=card_points)
        return f"Играйте в масть: {chosen}. [{meta}]"

    aces = [c for c in hand if c[1:] == "A" and c[0] != state.trump_suit]
    if state.rules.dump_ace_enabled and aces and trick_pts < 10:
        return f"Можно рассмотреть {aces[0]}. [{meta}]"
    if trumps and (trick_pts >= 10 or egg_finisher):
        chosen = min(trumps, key=card_points)
        return f"Рассмотрите козырь {chosen}. [{meta}]"
    chosen = min(hand, key=lambda c: (c[0] == state.trump_suit, card_points(c)))
    return f"Рассмотрите сброс {chosen}. [{meta}]"


def format_played_table(state: HelperState) -> str:
    rows = []
    for suit in SUITS:
        mark = " ★" if suit == state.trump_suit else ""
        seen = [r for r in RANKS_32 if f"{suit}{r}" in state.played_cards]
        left = [r for r in RANKS_32
                if f"{suit}{r}" not in state.played_cards
                and f"{suit}{r}" not in state.my_hand
                and f"{suit}{r}" not in state.trick_cards]
        rows.append(f"{SUIT_LABELS[suit]}{mark}: сыграны [{','.join(seen) or '-'}] | "
                    f"неизвестны [{','.join(left) or '-'}]")
    return "\n".join(rows)
