from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple


Items = Dict[str, Dict[str, int]]


DEFAULT_ITEMS: Items = {
    "pizza": {"cost": 50, "calories": 300},
    "hamburger": {"cost": 40, "calories": 250},
    "hot-dog": {"cost": 30, "calories": 200},
    "pepsi": {"cost": 10, "calories": 100},
    "cola": {"cost": 15, "calories": 220},
    "potato": {"cost": 25, "calories": 350},
}


def _validate_budget(budget: int) -> None:
    if budget < 0:
        raise ValueError("budget має бути невід'ємним числом")


def _validate_items(items: Items) -> None:
    if not isinstance(items, dict) or not items:
        raise ValueError("items має бути непорожнім словником")

    for name, meta in items.items():
        if not isinstance(name, str) or not name:
            raise TypeError("кожен ключ items має бути непорожнім рядком")
        if not isinstance(meta, dict):
            raise TypeError(f"items[{name!r}] має бути словником з cost/calories")

        if "cost" not in meta or "calories" not in meta:
            raise ValueError(f"items[{name!r}] має містити ключі 'cost' та 'calories'")

        cost = meta["cost"]
        calories = meta["calories"]
        if not isinstance(cost, int) or not isinstance(calories, int):
            raise TypeError(f"items[{name!r}]['cost'/'calories'] мають бути int")
        if cost <= 0:
            raise ValueError(f"items[{name!r}]['cost'] має бути > 0")
        if calories < 0:
            raise ValueError(f"items[{name!r}]['calories'] має бути >= 0")


@dataclass(frozen=True)
class SelectionResult:
    selected: List[str]
    total_cost: int
    total_calories: int


def greedy_algorithm(items: Items, budget: int) -> SelectionResult:
    """
    Жадібний алгоритм: обирає страви за максимальним співвідношенням calories/cost,
    доки не вичерпає бюджет
    """
    _validate_items(items)
    _validate_budget(budget)

    # (ratio, calories, -cost, name) — щоб стабільно/детерміновано сортувати при рівних ratio
    ranked: List[Tuple[float, int, int, str]] = []
    for name, meta in items.items():
        cost = meta["cost"]
        calories = meta["calories"]
        ratio = calories / cost if cost else 0.0
        ranked.append((ratio, calories, -cost, name))

    ranked.sort(reverse=True)

    selected: List[str] = []
    total_cost = 0
    total_calories = 0

    for _, calories, neg_cost, name in ranked:
        cost = -neg_cost
        if total_cost + cost <= budget:
            selected.append(name)
            total_cost += cost
            total_calories += calories

    return SelectionResult(selected=selected, total_cost=total_cost, total_calories=total_calories)


def dynamic_programming(items: Items, budget: int) -> SelectionResult:
    """
    DP (0/1 knapsack): знаходить оптимальний набір страв для максимуму калорій при бюджеті.
    Кожну страву можна взяти не більше 1 разу.
    """
    _validate_items(items)
    _validate_budget(budget)

    names = list(items.keys())
    n = len(names)

    # dp[i][b] = max calories, використовуючи перші i страв при бюджеті b
    dp = [[0] * (budget + 1) for _ in range(n + 1)]
    take = [[False] * (budget + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        name = names[i - 1]
        cost = items[name]["cost"]
        calories = items[name]["calories"]
        for b in range(budget + 1):
            # не беремо
            best = dp[i - 1][b]
            chosen = False

            # беремо, якщо влізає
            if cost <= b:
                cand = dp[i - 1][b - cost] + calories
                if cand > best:
                    best = cand
                    chosen = True

            dp[i][b] = best
            take[i][b] = chosen

    # Відновлення набору
    selected: List[str] = []
    b = budget
    total_cost = 0
    for i in range(n, 0, -1):
        if take[i][b]:
            name = names[i - 1]
            selected.append(name)
            cost = items[name]["cost"]
            total_cost += cost
            b -= cost

    selected.reverse()
    total_calories = dp[n][budget]
    return SelectionResult(selected=selected, total_cost=total_cost, total_calories=total_calories)


if __name__ == "__main__":
    items = DEFAULT_ITEMS
    budget = 100

    greedy_res = greedy_algorithm(items, budget)
    dp_res = dynamic_programming(items, budget)

    print(f"Budget: {budget}")
    print("Greedy:", greedy_res)
    print("DP    :", dp_res)


