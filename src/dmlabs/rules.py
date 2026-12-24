"""Apriori and association rules.

Every set of items keeps a bit mask with one bit per basket. The support of a larger set is then one AND
and a count of ones, so a year of invoices takes seconds.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import combinations

import numpy as np

Itemset = tuple[str, ...]  # always sorted


@dataclass(frozen=True)
class Rule:
    left: Itemset
    right: Itemset
    support: float
    confidence: float
    lift: float


def item_masks(baskets: list[Iterable[str]]) -> dict[str, int]:
    """Bit n of the mask of an item says whether basket n contains it."""
    positions: dict[str, list[int]] = {}
    for number, basket in enumerate(baskets):
        for item in set(basket):
            positions.setdefault(item, []).append(number)
    masks = {}
    for item, where in positions.items():
        present = np.zeros(len(baskets), bool)
        present[where] = True
        masks[item] = int.from_bytes(np.packbits(present, bitorder="little").tobytes(), "little")
    return masks


def apriori(baskets: list[Iterable[str]], min_support: float) -> dict[Itemset, float]:
    """Support of every set of items that occurs in at least the given share of baskets."""
    total = len(baskets)
    needed = min_support * total - 1e-9
    level = {(item,): mask for item, mask in sorted(item_masks(baskets).items()) if mask.bit_count() >= needed}
    found: dict[Itemset, float] = {}
    while level:
        found |= {items: mask.bit_count() / total for items, mask in level.items()}
        level = _next_level(level, needed)
    return found


def _next_level(level: dict[Itemset, int], needed: float) -> dict[Itemset, int]:
    """Joins sets that differ in the last item. A set can be frequent only if all its subsets are."""
    by_prefix: dict[Itemset, list[Itemset]] = {}
    for items in level:
        by_prefix.setdefault(items[:-1], []).append(items)
    larger = {}
    for group in by_prefix.values():
        for first, second in combinations(group, 2):
            items = (*first, second[-1])
            if len(items) > 2 and any(part not in level for part in combinations(items, len(items) - 1)):
                continue
            mask = level[first] & level[second]
            if mask.bit_count() >= needed:
                larger[items] = mask
    return larger


def rules(supports: dict[Itemset, float], min_confidence: float) -> list[Rule]:
    """All rules from the frequent sets, the highest lift first."""
    found = []
    for items, support in supports.items():
        for size in range(1, len(items)):
            for left in combinations(items, size):
                right = tuple(item for item in items if item not in left)
                confidence = support / supports[left]
                if confidence >= min_confidence - 1e-12:
                    found.append(Rule(left, right, support, confidence, confidence / supports[right]))
    return sorted(found, key=lambda rule: (-rule.lift, rule.left, rule.right))


def shortest(found: list[Rule]) -> list[Rule]:
    """Leaves out a rule if a rule with fewer items on the left leads to the same right side."""
    by_right: dict[Itemset, list[set[str]]] = {}
    for rule in found:
        by_right.setdefault(rule.right, []).append(set(rule.left))
    return [rule for rule in found if not any(left < set(rule.left) for left in by_right[rule.right])]


def measure(baskets: list[Iterable[str]], pairs: Iterable[tuple[Itemset, Itemset]]) -> list[Rule | None]:
    """Support, confidence and lift of given rules in other baskets; None if one side never occurs."""
    masks, total = item_masks(baskets), len(baskets)

    def count(items: Itemset) -> int:
        together = (1 << total) - 1
        for item in items:
            together &= masks.get(item, 0)
        return together.bit_count()

    measured = []
    for left, right in pairs:
        n_left, n_right, n_both = count(left), count(right), count(left + right)
        if not n_left or not n_right:
            measured.append(None)
            continue
        confidence = n_both / n_left
        measured.append(Rule(left, right, n_both / total, confidence, confidence / (n_right / total)))
    return measured


def shuffled(baskets: list[Iterable[str]], rng: np.random.Generator) -> list[set[str]]:
    """Every item keeps its number of baskets, but lands in random ones, so no real rule survives."""
    mixed: list[set[str]] = [set() for _ in baskets]
    counts: dict[str, int] = {}
    for basket in baskets:
        for item in set(basket):
            counts[item] = counts.get(item, 0) + 1
    for item in sorted(counts):
        for number in rng.choice(len(baskets), counts[item], replace=False):
            mixed[number].add(item)
    return mixed
