"""Recency, frequency and monetary value of customers, and what the groups do later."""

from __future__ import annotations

import numpy as np
import pandas as pd

from dmlabs.sales import is_return

FEATURES = ["recency", "frequency", "monetary"]
LATER = pd.DateOffset(months=6)


def rfm(rows: pd.DataFrame, until: pd.Timestamp) -> pd.DataFrame:
    """Per customer, from lines before the date: whole days since the last purchase, number of invoices, money spent.

    Returns lower the money, but are not a purchase. Customers who returned everything they paid for are left out.
    """
    known = rows[rows["customer_id"].notna() & (rows["sold_at"] < until)]
    bought = known[~is_return(known)].groupby("customer_id")
    paid = (known["quantity"] * known["price"]).groupby(known["customer_id"]).sum()
    table = pd.DataFrame(
        {
            "recency": (until - bought["sold_at"].max()).dt.days,
            "frequency": bought["invoice"].nunique(),
            "monetary": paid,
        }
    ).dropna()
    table = table.astype({"recency": int, "frequency": int})
    return table[table["monetary"].round(2) > 0]


def snapshot(rows: pd.DataFrame, until: pd.Timestamp) -> pd.DataFrame:
    """What was known about every customer on the date, and the money spent in the next six months."""
    table = rfm(rows, until)
    window = rows[rows["sold_at"] < until + LATER]
    return table.assign(later=later_purchases(window, table.index, until))


def scale(table: pd.DataFrame) -> np.ndarray:
    """Logarithm, then mean 0 and deviation 1, so that no feature wins only because of its unit."""
    logs = np.log1p(table[FEATURES].to_numpy(float))
    return (logs - logs.mean(axis=0)) / logs.std(axis=0)


def later_purchases(rows: pd.DataFrame, customers: pd.Index, since: pd.Timestamp) -> pd.Series:
    """Money spent from the date on, zero for customers who did not come back."""
    later = rows[(rows["sold_at"] >= since) & ~is_return(rows) & rows["customer_id"].notna()]
    spent = (later["quantity"] * later["price"]).groupby(later["customer_id"]).sum()
    return spent.reindex(customers, fill_value=0.0)


def describe(table: pd.DataFrame, labels: np.ndarray, later: pd.Series) -> list[dict[str, float]]:
    """Size, medians and later behaviour of every group, the biggest spenders first."""
    groups = []
    for label in np.unique(labels):
        inside = labels == label
        groups.append(
            {
                "customers": int(inside.sum()),
                **{f"median {name}": float(table.loc[inside, name].median()) for name in FEATURES},
                "came back": float((later[inside] > 0).mean()),
                "share of later revenue": float(later[inside].sum() / later.sum()),
                "label": int(label),
            }
        )
    return sorted(groups, key=lambda group: -group["median monetary"])


def best_by(table: pd.DataFrame, column: str, count: int) -> pd.Index:
    """The simplest rival of any grouping: the customers with the largest value of one column."""
    return table[column].sort_values(ascending=False, kind="stable").index[:count]
