"""Lab 4, part two: association rules on ten receipts, on baskets with planted rules, and on two years of a shop.

python labs/04_basket_rules/run.py          (downloads Online Retail II once, 45 MB)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dmlabs import data, report, rules, sales, synthetic
from dmlabs import style as kz

HERE = Path(__file__).parent
SPLIT = pd.Timestamp("2010-12-01")  # rules are found before this day and checked after it
SUPPORT, CONFIDENCE = 0.01, 0.5
BANDS = [0.5, 0.55, 0.6, 0.7, 1.01]
SHOPS = 20


def receipts() -> dict[str, float]:
    found = rules.apriori(synthetic.TEN_RECEIPTS, 0.3)
    return {" + ".join(items): support for items, support in found.items()}


def planted() -> dict:
    """Rules found in made-up shops, where only the planted ones are real."""
    expected = synthetic.planted_rules()
    all_rules, short, exact = [], [], 0
    for seed in range(SHOPS):
        found = rules.rules(rules.apriori(synthetic.baskets(np.random.default_rng(seed)), 0.02), CONFIDENCE)
        kept = rules.shortest(found)
        all_rules.append(len(found))
        short.append(len(kept))
        exact += {(rule.left, rule.right) for rule in kept} == expected
    return {
        "shops": SHOPS,
        "true rules": len(expected),
        "rules found": {"fewest": min(all_rules), "most": max(all_rules)},
        "after leaving out longer versions": {"fewest": min(short), "most": max(short)},
        "shops with exactly the true rules": exact,
    }


def second_year(clean: pd.DataFrame) -> tuple[list[tuple[rules.Rule, rules.Rule]], dict]:
    """Rules of the first year, each with its numbers in the second year."""
    first, second = (
        sales.baskets(part) for part in (clean[clean["sold_at"] < SPLIT], clean[clean["sold_at"] >= SPLIT])
    )
    everything = rules.rules(rules.apriori(first, SUPPORT), CONFIDENCE)
    kept = rules.shortest(everything)
    later = rules.measure(second, [(rule.left, rule.right) for rule in kept])
    pairs = [(rule, again) for rule, again in zip(kept, later, strict=True) if again]
    bands = {}
    for low, high in zip(BANDS, BANDS[1:], strict=False):
        inside = [again for rule, again in pairs if low <= rule.confidence < high]
        holds = sum(again.confidence >= CONFIDENCE for again in inside)
        bands[f"{low} to {min(high, 1)}"] = {"rules": len(inside), "still at least 0.5": holds}
    mixed = rules.apriori(rules.shuffled(first, np.random.default_rng(0)), SUPPORT)
    return pairs, {
        "invoices": {"first year": len(first), "second year": len(second)},
        "rules": len(everything),
        "after leaving out longer versions": len(kept),
        "with a product no longer sold": len(kept) - len(pairs),
        "still at least 0.5": sum(again.confidence >= CONFIDENCE for _, again in pairs),
        "still above both thresholds": sum(
            again.confidence >= CONFIDENCE and again.support >= SUPPORT for _, again in pairs
        ),
        "lift still above 1": sum(again.lift > 1 for _, again in pairs),
        "by confidence in the first year": bands,
        "rules in shuffled baskets": len(rules.rules(mixed, CONFIDENCE)),
    }


def figure(pairs: list[tuple[rules.Rule, rules.Rule]], bands: dict) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 4.8), width_ratios=[1.15, 1])
    fig.subplots_adjust(wspace=0.5)
    before, after = (np.array([rule.confidence for rule in side]) for side in zip(*pairs, strict=True))
    holds = after >= CONFIDENCE
    left.plot([0.5, 1], [0.5, 1], color=kz.QUIET, linewidth=1)
    left.axhline(CONFIDENCE, color=kz.QUIET, linewidth=1)
    for group, color in ((holds, kz.SERIES[0]), (~holds, kz.SERIES[1])):
        left.scatter(before[group], after[group], s=18, color=color, alpha=0.75, linewidths=0)
    common = sum(again.confidence >= CONFIDENCE and again.support >= SUPPORT for _, again in pairs)
    left.annotate(f"{holds.sum()} rules still reach 0.5,\n{common} also a support of 1%", (0.505, 0.98),
                  color=kz.SERIES[0], va="top")  # fmt: skip
    left.annotate(f"{(~holds).sum()} do not", (0.8, 0.3), color=kz.SERIES[1])
    left.annotate("no change", (0.885, 0.93), color=kz.MUTED, ha="right", fontsize=10)
    left.set(
        xlabel="confidence in the first year", ylabel="confidence in the second year", xlim=(0.49, 1), ylim=(0, 1.02)
    )
    shares = [band["still at least 0.5"] / band["rules"] * 100 for band in bands.values()]
    names = [f"{name}  ({band['rules']} rules)" for name, band in bands.items()]
    kz.hbar(right, names, shares, fmt="{:.0f}%")
    right.set_title("still at least 0.5 a year later, by first confidence", loc="left", fontsize=11, color=kz.MUTED)
    kz.heading(
        fig,
        "Rules just above the confidence threshold often drop below it a year later",
        f"Online Retail II. Rules with support of at least 1% and confidence of at least 50% in the first year, "
        f"{len(pairs)} of them.",
        x=left.get_position().x0,
        y=0.95,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    clean = sales.clean(data.retail())
    pairs, shop = second_year(clean)
    figure(pairs, shop["by confidence in the first year"])
    names, best = sales.product_names(clean), []
    for rule, again in pairs[:3]:
        text = " + ".join(names[code] for code in rule.left) + " -> " + " + ".join(names[code] for code in rule.right)
        best.append({"rule": text, "first year": numbers(rule), "second year": numbers(again)})
    report.save(HERE, {"ten receipts": receipts(), "planted": planted(), "shop": shop, "highest lift": best})


def numbers(rule: rules.Rule) -> dict[str, float]:
    return {"support": rule.support, "confidence": rule.confidence, "lift": rule.lift}


if __name__ == "__main__":
    main()
