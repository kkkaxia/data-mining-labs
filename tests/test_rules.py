import numpy as np
import pandas as pd
import pytest
from mlxtend.frequent_patterns import apriori, association_rules

from dmlabs import rules, synthetic


def test_ten_receipts_have_twelve_frequent_sets():
    """Counted by hand: six single products, five pairs and one triple. The notebook says eleven."""
    found = rules.apriori(synthetic.TEN_RECEIPTS, 0.3)
    assert [sum(len(items) == size for items in found) for size in (1, 2, 3)] == [6, 5, 1]
    assert found[("phone",)] == 0.7
    assert found[("case", "phone", "screen glass")] == 0.3


def test_confidence_and_lift_by_hand():
    found = rules.rules(rules.apriori(synthetic.TEN_RECEIPTS, 0.3), 0.5)
    by_sides = {(rule.left, rule.right): rule for rule in found}
    there, back = by_sides[(("case",), ("screen glass",))], by_sides[(("screen glass",), ("case",))]
    assert (there.confidence, back.confidence) == pytest.approx((0.8, 1.0))
    assert there.lift == pytest.approx(2.0) == back.lift


@pytest.mark.parametrize("seed", range(3))
def test_agrees_with_mlxtend(seed):
    baskets = synthetic.baskets(np.random.default_rng(seed), count=400, others=12)
    names = sorted(set().union(*baskets))
    table = pd.DataFrame([[name in basket for name in names] for basket in baskets], columns=names)
    theirs = apriori(table, 0.03, use_colnames=True)
    ours = rules.apriori(baskets, 0.03)
    assert ours == pytest.approx(
        {tuple(sorted(s)): v for s, v in zip(theirs["itemsets"], theirs["support"], strict=True)}
    )

    expected = {
        (tuple(sorted(rule.antecedents)), tuple(sorted(rule.consequents))): (rule.confidence, rule.lift)
        for rule in association_rules(theirs, metric="confidence", min_threshold=0.5).itertuples()
    }
    found = {(rule.left, rule.right): (rule.confidence, rule.lift) for rule in rules.rules(ours, 0.5)}
    assert found.keys() == expected.keys()
    for sides, numbers in found.items():
        assert numbers == pytest.approx(expected[sides])


def test_the_planted_rules_remain_after_leaving_out_longer_versions():
    found = rules.rules(rules.apriori(synthetic.baskets(np.random.default_rng(0)), 0.02), 0.5)
    kept = {(rule.left, rule.right) for rule in rules.shortest(found)}
    assert len(found) > len(kept)
    assert kept == synthetic.planted_rules()


def test_rules_are_measured_in_other_baskets():
    again, gone = rules.measure([{"a", "b"}, {"a"}, {"c"}, {"b"}], [(("a",), ("b",)), (("a",), ("x",))])
    assert (again.support, again.confidence, again.lift) == (0.25, 0.5, 1.0)
    assert gone is None


def test_shuffling_keeps_how_often_every_item_is_sold():
    baskets = synthetic.baskets(np.random.default_rng(0), count=300)
    mixed = rules.shuffled(baskets, np.random.default_rng(1))
    before, after = ({k: v.bit_count() for k, v in rules.item_masks(x).items()} for x in (baskets, mixed))
    assert before == after
    assert mixed != baskets
