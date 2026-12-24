import numpy as np
import pandas as pd
import pytest

from dmlabs import customers, data, sales

ROWS = pd.DataFrame(
    [
        ("1", 7, 10, 2.0, "2011-01-01 12:00"),
        ("2", 7, 1, 5.0, "2011-01-11 12:00"),
        ("C3", 7, -1, 5.0, "2011-01-20 12:00"),  # lowers the money, is not a visit
        ("4", 8, 1, 3.0, "2011-01-05 12:00"),
        ("C5", 8, -1, 3.0, "2011-01-06 12:00"),  # everything returned
        ("6", pd.NA, 1, 99.0, "2011-01-07 12:00"),  # nobody knows whose
        ("7", 7, 1, 40.0, "2011-03-01 12:00"),  # later
        ("8", 9, 1, 60.0, "2011-03-01 12:00"),  # a new customer, not known on the date
    ],
    columns=["invoice", "customer_id", "quantity", "price", "sold_at"],
).astype({"customer_id": "Int64", "sold_at": "datetime64[ns]"})
DATE = pd.Timestamp("2011-02-01")


def test_recency_frequency_and_money_by_hand():
    table = customers.snapshot(ROWS, DATE)
    assert table.index.tolist() == [7]
    assert table.loc[7].tolist() == [20, 2, 20.0, 40.0]


def test_purchases_after_six_months_are_not_counted():
    late = ROWS.assign(sold_at=ROWS["sold_at"].where(ROWS["invoice"] != "7", pd.Timestamp("2011-08-01 00:00")))
    assert customers.snapshot(late, DATE).loc[7, "later"] == 0


def test_groups_are_described_from_the_biggest_spenders():
    table = pd.DataFrame({"recency": [1, 2, 3], "frequency": [9, 1, 1], "monetary": [100.0, 5.0, 7.0]})
    best, rest = customers.describe(table, np.array([1, 0, 0]), pd.Series([30.0, 10.0, 0.0]))
    assert (best["customers"], best["came back"], best["share of later revenue"]) == (1, 1.0, 0.75)
    assert (rest["customers"], rest["came back"], rest["median monetary"]) == (2, 0.5, 6.0)


def test_the_ranking_takes_the_largest_values():
    table = pd.DataFrame({"monetary": [5.0, 50.0, 20.0]}, index=[1, 2, 3])
    assert customers.best_by(table, "monetary", 2).tolist() == [2, 3]


@pytest.mark.retail
def test_the_stored_customers_follow_from_the_workbook():
    clean = sales.clean(data.retail())
    for date, stored in data.customer_snapshots().items():
        made = customers.snapshot(clean, pd.Timestamp(date)).round(2)
        assert made.index.tolist() == stored.index.tolist()
        np.testing.assert_allclose(made.to_numpy(float), stored.to_numpy(float), atol=0.011)
