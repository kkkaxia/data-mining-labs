"""Lab 1: what is counted twice in two years of shop transactions, and what is not a sale at all.

python labs/01_transactions/run.py          (downloads Online Retail II once, 45 MB)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dmlabs import data, report, sales, synthetic
from dmlabs import style as kz

HERE = Path(__file__).parent
SHOPS = 20  # made-up shops with a known number of problems


def planted() -> dict[str, int]:
    """How many made-up shops are cleaned without a single wrong line."""
    exact = 0
    for seed in range(SHOPS):
        rows, known, truth = synthetic.two_sheets(np.random.default_rng(seed))
        steps = list(sales.revenue_steps(rows).values())[1:]
        same_counts = [step["removed"] for step in steps] == list(known.values())
        same_revenue = abs(sales.revenue(sales.clean(rows)) - sales.revenue(truth)) < 0.005
        exact += same_counts and same_revenue
    return {"shops": SHOPS, "cleaned exactly": exact}


def by_day_of_december(rows: pd.DataFrame) -> pd.Series:
    """Revenue of every day of December 2010."""
    rows = rows[rows["sold_at"].dt.to_period("M") == pd.Period("2010-12")]
    return (rows["quantity"] * rows["price"]).groupby(rows["sold_at"].dt.day).sum()


def as_text(moments: pd.Series) -> pd.Series:
    """Month first and without leading zeros, as in the CSV files used in class."""
    return pd.Series([f"{t.month}/{t.day}/{t.year} {t.hour}:{t.minute:02d}" for t in moments.unique()])


def returns_without_purchase(clean: pd.DataFrame) -> dict[str, int]:
    """Returned lines whose customer has no earlier line with the same product: the purchase is older than the data."""
    known = clean[clean["customer_id"].notna()]
    returned = sales.is_return(known)
    first = known[~returned].groupby(["customer_id", "stock_code"])["sold_at"].min().rename("bought_at")
    lines = known[returned].join(first, on=["customer_id", "stock_code"])
    return {"returned lines": len(lines), "no earlier purchase": int((~(lines["bought_at"] < lines["sold_at"])).sum())}


def figure(published: pd.Series, once: pd.Series, steps: dict) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 4.4), width_ratios=[1.6, 1])
    fig.subplots_adjust(wspace=0.42)
    left.bar(published.index, published / 1000, color=kz.SERIES[1], width=0.72)
    left.bar(once.index, once / 1000, color=kz.SERIES[0], width=0.72)
    twice = published.index[(published > once + 1)]
    left.annotate(
        "counted twice", (twice[-1] + 0.6, published[twice[-1]] / 1000 * 0.8), color=kz.SERIES[1], va="center"
    )
    left.annotate("every line once", (11.6, 60), color=kz.SERIES[0], va="center")
    left.set_xticks([1, 5, 10, 15, 20])
    left.set(xlabel="day of December 2010", ylabel="revenue, thousand pounds")
    left.grid(axis="y")
    short = {"sign does not match the invoice type": "wrong sign"}
    names = [name.removeprefix("without: ") for name in list(steps)[1:]]
    kz.hbar(right, [short.get(name, name) for name in names], [step["removed"] for step in list(steps.values())[1:]],
            fmt="{:,.0f}")  # fmt: skip
    right.set_title("lines removed by each step", loc="left", fontsize=11, color=kz.MUTED)
    kz.heading(
        fig,
        "The first days of December 2010 are in both sheets of the workbook",
        "Online Retail II, 1 067 371 lines from two years. Joining the two sheets counts those days twice.",
        x=left.get_position().x0,
        y=0.95,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    rows = data.retail()
    clean, steps = sales.clean(rows), sales.revenue_steps(rows)
    published, once = by_day_of_december(rows), by_day_of_december(rows[~sales.in_both_sheets(rows)])
    figure(published, once, steps)

    written = as_text(rows["sold_at"])
    unknown, returned = clean["customer_id"].isna(), sales.is_return(clean)
    sold = sales.revenue(clean[~returned])
    report.save(
        HERE,
        {
            "planted": planted(),
            "lines": len(rows),
            "problems": {name: int(count) for name, count in sales.problems(rows).sum().items()},
            "lines on returns": int(sales.is_return(rows).sum()),
            "lines without a customer": int(rows["customer_id"].isna().sum()),
            "steps": steps,
            "lines left": len(clean),
            "published revenue too high by": steps["all lines"]["revenue"] / sales.revenue(clean) - 1,
            "december 2010": {
                "as published": published.sum(),
                "every line once": once.sum(),
                "too high by": published.sum() / once.sum() - 1,
            },
            "share of sales without a customer": sales.revenue(clean[~returned & unknown]) / sold,
            "returns": returns_without_purchase(clean),
            "dates sorted as text": {"first": written.min(), "last": written.max()},
        },
    )


if __name__ == "__main__":
    main()
