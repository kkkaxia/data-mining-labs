"""Cleaning of shop transactions: what is counted twice, what is not a sale, and what that does to the revenue."""

from __future__ import annotations

import pandas as pd

LINE = ["invoice", "stock_code", "quantity", "price", "sold_at"]  # two equal lines of one invoice are a repeat


def in_both_sheets(rows: pd.DataFrame) -> pd.Series:
    """Lines of the first sheet from the days that the second sheet covers again."""
    second_starts = rows.loc[rows["sheet"] == 2, "sold_at"].min().normalize()
    return (rows["sheet"] == 1) & (rows["sold_at"] >= second_starts)


def is_return(rows: pd.DataFrame) -> pd.Series:
    """Invoice numbers of returns start with the letter C."""
    return rows["invoice"].str.startswith("C")


def is_product(rows: pd.DataFrame) -> pd.Series:
    """Goods have a code that starts with five digits. The rest is mostly postage, fees, corrections and vouchers.

    A few real products have other codes (DCGS..., SP1002, PADS) and are left out as well: 144 lines, 1133 pounds.
    """
    return rows["stock_code"].str.match(r"\d{5}")


def problems(rows: pd.DataFrame) -> pd.DataFrame:
    """One true/false column per problem, in the order in which clean() removes them."""
    twice = in_both_sheets(rows)
    repeat = pd.Series(False, index=rows.index)
    repeat[~twice] = rows[~twice].duplicated(LINE)
    return pd.DataFrame(
        {
            "in both sheets": twice,
            "repeated line": repeat,
            "price not above zero": rows["price"] <= 0,
            "sign does not match the invoice type": (rows["quantity"] < 0) != is_return(rows),
            "not a product": ~is_product(rows),
        }
    )


def clean(rows: pd.DataFrame) -> pd.DataFrame:
    """Lines with real products and prices, each counted once. Returns stay, with negative quantities."""
    return rows[~problems(rows).any(axis=1)].reset_index(drop=True)


def revenue(rows: pd.DataFrame) -> float:
    return float((rows["quantity"] * rows["price"]).sum())


def revenue_steps(rows: pd.DataFrame) -> dict[str, dict[str, float]]:
    """How many lines each step removes and what is left of the revenue."""
    steps = {"all lines": {"removed": 0, "revenue": revenue(rows)}}
    found, left = problems(rows), pd.Series(True, index=rows.index)
    for name in found:
        before = left.sum()
        left &= ~found[name]
        steps[f"without: {name}"] = {"removed": int(before - left.sum()), "revenue": revenue(rows[left])}
    return steps


def baskets(clean: pd.DataFrame) -> list[set[str]]:
    """Product codes of every invoice that is a sale."""
    sold = clean[~is_return(clean)]
    return [set(codes) for codes in sold.groupby("invoice")["stock_code"].unique()]


def product_names(clean: pd.DataFrame) -> pd.Series:
    """The most frequent description of every product, because the same code is described in several ways."""
    return clean.dropna(subset="description").groupby("stock_code")["description"].agg(lambda x: x.mode()[0].strip())
