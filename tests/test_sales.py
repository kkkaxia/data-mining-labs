import numpy as np
import pandas as pd
import pytest

from dmlabs import data, sales, synthetic


def lines(*rows) -> pd.DataFrame:
    table = pd.DataFrame(rows, columns=["sheet", "invoice", "stock_code", "quantity", "price", "sold_at"])
    return table.assign(sold_at=pd.to_datetime(table["sold_at"]))


SMALL = lines(
    (1, "1", "20001", 2, 5.0, "2010-11-30 10:00"),
    (1, "1", "20001", 2, 5.0, "2010-11-30 10:00"),  # the same line again
    (1, "2", "20001", 1, 5.0, "2010-12-01 09:00"),  # also in the second sheet
    (2, "2", "20001", 1, 5.0, "2010-12-01 09:00"),
    (2, "C3", "20001", -1, 5.0, "2010-12-02 09:00"),  # a correct return
    (2, "4", "20001", -1, 5.0, "2010-12-02 10:00"),  # negative, but not a return
    (2, "5", "20001", 9, 0.0, "2010-12-02 11:00"),
    (2, "6", "POST", 1, 9.5, "2010-12-02 12:00"),
)


def test_every_problem_is_marked_on_its_own_line():
    found = sales.problems(SMALL)
    assert found["in both sheets"].tolist() == [False, False, True, False, False, False, False, False]
    assert found["repeated line"].tolist() == [False, True, False, False, False, False, False, False]
    assert found["price not above zero"].tolist() == [False] * 6 + [True, False]
    assert found["sign does not match the invoice type"].tolist() == [False] * 5 + [True, False, False]
    assert found["not a product"].tolist() == [False] * 7 + [True]


def test_revenue_after_every_step_adds_up_by_hand():
    steps = sales.revenue_steps(SMALL)
    assert [step["revenue"] for step in steps.values()] == [29.5, 24.5, 14.5, 14.5, 19.5, 10.0]
    assert [step["removed"] for step in steps.values()] == [0, 1, 1, 1, 1, 1]
    assert sales.clean(SMALL)["invoice"].tolist() == ["1", "2", "C3"]


@pytest.mark.parametrize("seed", range(5))
def test_a_made_up_shop_is_cleaned_exactly(seed):
    rows, planted, truth = synthetic.two_sheets(np.random.default_rng(seed))
    steps = list(sales.revenue_steps(rows).values())[1:]
    assert [step["removed"] for step in steps] == list(planted.values())
    columns = [*sales.LINE, "country"]
    left, right = (x[columns].sort_values(columns).reset_index(drop=True) for x in (sales.clean(rows), truth))
    pd.testing.assert_frame_equal(left, right)


def test_the_stored_sample_has_the_same_problems_as_the_whole_workbook():
    rows = data.retail_sample()
    assert len(rows) == 3000
    assert rows["customer_id"].nunique() == 40
    assert rows.loc[rows["customer_id"].isna(), "invoice"].nunique() == 40
    assert sales.problems(rows).sum().tolist() == [128, 19, 38, 22, 56]


def test_baskets_leave_out_returns():
    assert sales.baskets(sales.clean(SMALL)) == [{"20001"}, {"20001"}]


@pytest.mark.retail
def test_the_repeated_days_are_identical_in_both_sheets():
    rows = data.retail()
    twice = sales.in_both_sheets(rows)
    second = (rows["sheet"] == 2) & (rows["sold_at"] <= rows.loc[twice, "sold_at"].max())
    columns = [name for name in rows.columns if name != "sheet"]
    counted = [
        pd.util.hash_pandas_object(rows.loc[part, columns].astype(str), index=False).value_counts().sort_index()
        for part in (twice, second)
    ]
    assert counted[0].sum() == 22_523
    pd.testing.assert_series_equal(*counted)
