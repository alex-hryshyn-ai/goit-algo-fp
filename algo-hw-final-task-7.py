from __future__ import annotations

import os
import random
import sys
from dataclasses import dataclass


SUM_MIN = 2
SUM_MAX = 12


def analytic_probabilities() -> dict[int, float]:
    """
    Аналітичні ймовірності сум для двох чесних кубиків (D6).
    К-сть комбінацій для суми 2..12: 1,2,3,4,5,6,5,4,3,2,1 (усього 36).
    """
    counts = {
        2: 1,
        3: 2,
        4: 3,
        5: 4,
        6: 5,
        7: 6,
        8: 5,
        9: 4,
        10: 3,
        11: 2,
        12: 1,
    }
    total = 36
    return {s: c / total for s, c in counts.items()}


def simulate_rolls(n_rolls: int, seed: int | None = 42) -> dict[int, int]:
    if n_rolls <= 0:
        raise ValueError("n_rolls має бути додатнім")

    rng = random.Random(seed)
    counts = {s: 0 for s in range(SUM_MIN, SUM_MAX + 1)}

    for _ in range(n_rolls):
        d1 = rng.randint(1, 6)
        d2 = rng.randint(1, 6)
        counts[d1 + d2] += 1

    return counts


@dataclass(frozen=True)
class DiceStats:
    n_rolls: int
    counts: dict[int, int]
    mc_probs: dict[int, float]
    analytic_probs: dict[int, float]
    abs_errors: dict[int, float]

    @property
    def max_abs_error(self) -> float:
        return max(self.abs_errors.values()) if self.abs_errors else 0.0

    @property
    def mean_abs_error(self) -> float:
        if not self.abs_errors:
            return 0.0
        return sum(self.abs_errors.values()) / len(self.abs_errors)


def compute_stats(n_rolls: int, seed: int | None = 42) -> DiceStats:
    counts = simulate_rolls(n_rolls, seed=seed)
    mc_probs = {s: counts[s] / n_rolls for s in range(SUM_MIN, SUM_MAX + 1)}
    analytic = analytic_probabilities()
    abs_errors = {s: abs(mc_probs[s] - analytic[s]) for s in range(SUM_MIN, SUM_MAX + 1)}
    return DiceStats(
        n_rolls=n_rolls,
        counts=counts,
        mc_probs=mc_probs,
        analytic_probs=analytic,
        abs_errors=abs_errors,
    )


def print_table(stats: DiceStats) -> None:
    print("=== Monte‑Carlo: 2 dice ===")
    print(f"Rolls: {stats.n_rolls}")
    print()
    print("Sum | Count   | MC prob    | Analytic  | Abs error")
    print("----+---------+------------+-----------+----------")
    for s in range(SUM_MIN, SUM_MAX + 1):
        print(
            f"{s:>3} | {stats.counts[s]:>7} | {stats.mc_probs[s]:>10.6f} | {stats.analytic_probs[s]:>9.6f} | {stats.abs_errors[s]:>8.6f}"
        )
    print()
    print(f"Max abs error : {stats.max_abs_error:.6f}")
    print(f"Mean abs error: {stats.mean_abs_error:.6f}")


def plot_probabilities(stats: DiceStats) -> None:
    # Matplotlib інколи не може писати кеші в середовищах без доступу до $HOME.
    # Тому:
    # - налаштовуємо MPLCONFIGDIR на папку в межах проєкту
    # - імпортуємо matplotlib "ледачо" (всередині функції)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    mpl_dir = os.path.join(base_dir, ".matplotlib")
    os.makedirs(mpl_dir, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", mpl_dir)
    os.environ.setdefault("XDG_CACHE_HOME", mpl_dir)

    try:
        import matplotlib

        matplotlib.use("Agg")  # без GUI; збережемо графік у файл
        import matplotlib.pyplot as plt
    except Exception as e:
        print(f"[plot skipped] Matplotlib is not available: {e}")
        return

    sums = list(range(SUM_MIN, SUM_MAX + 1))
    mc = [stats.mc_probs[s] for s in sums]
    an = [stats.analytic_probs[s] for s in sums]

    width = 0.4
    x = list(range(len(sums)))

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar([i - width / 2 for i in x], mc, width=width, label="Monte‑Carlo")
    ax.bar([i + width / 2 for i in x], an, width=width, label="Analytic")
    ax.set_xticks(x)
    ax.set_xticklabels([str(s) for s in sums])
    ax.set_xlabel("Sum of two dice")
    ax.set_ylabel("Probability")
    ax.set_title(f"Probabilities of sums (N={stats.n_rolls})")
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    plt.tight_layout()

    # Збереження в PNG (щоб працювало і в headless-середовищах)
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "algo-hw-final-task-7-probabilities.png")
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    print(f"Plot saved to: {out_path}")


def main() -> None:
    n_rolls = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42

    stats = compute_stats(n_rolls=n_rolls, seed=seed)
    print_table(stats)
    plot_probabilities(stats)


if __name__ == "__main__":
    main()


