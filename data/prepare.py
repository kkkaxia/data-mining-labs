"""Makes the three small files in this folder from the published datasets. They are in the repository already.

python data/prepare.py
"""

import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from dmlabs import customers, data, sales

HERE = Path(__file__).parent
DATES = ["2010-06-01", "2010-09-01", "2010-12-01", "2011-03-01", "2011-06-01"]
HOUSES_URL = "https://archive.ics.uci.edu/static/public/477/real+estate+valuation+data+set.zip"
HOUSES_SHA256 = "aa437bdac3ca23200258a0a58d251c0af90651aeaf7c7a07aaa714f0f9f25e2c"
HOUSE_COLUMNS = ["number", "transaction_date", "house_age", "distance_to_metro", "shops_nearby", "latitude",
                 "longitude", "price_per_area"]  # fmt: skip


def sample(rows: pd.DataFrame) -> pd.DataFrame:
    """All lines of 40 customers and 40 invoices without a customer; both halves reach into the repeated days."""
    rng = np.random.default_rng(0)
    twice = sales.in_both_sheets(rows)
    lines = rows["customer_id"].value_counts()
    small = lines.index[(lines >= 5) & (lines <= 150)]
    repeated = small.intersection(rows.loc[twice, "customer_id"].dropna().unique())
    people = {16321, *rng.choice(repeated.sort_values(), 12, replace=False)}
    people |= set(rng.choice(small.difference(people).sort_values(), 40 - len(people), replace=False))

    unknown = rows[rows["customer_id"].isna()]
    size = unknown.groupby("invoice").size()
    short = size.index[size <= 25]
    december = short.intersection(rows.loc[twice, "invoice"].unique())
    invoices = set(rng.choice(december, 10, replace=False))
    invoices |= set(rng.choice(short.difference(invoices), 30, replace=False))
    return rows[rows["customer_id"].isin(people) | rows["invoice"].isin(invoices)]


def snapshots(rows: pd.DataFrame) -> pd.DataFrame:
    clean = sales.clean(rows)
    tables = [customers.snapshot(clean, pd.Timestamp(date)).reset_index().assign(date=date) for date in DATES]
    return pd.concat(tables)[["date", "customer_id", *customers.FEATURES, "later"]].round(2)


def houses() -> pd.DataFrame:
    with urllib.request.urlopen(HOUSES_URL) as answer:
        archive = answer.read()
    if hashlib.sha256(archive).hexdigest() != HOUSES_SHA256:
        raise RuntimeError("Real estate valuation: the downloaded file has a different checksum, try again")
    with zipfile.ZipFile(io.BytesIO(archive)) as folder:
        table = pd.read_excel(folder.open(folder.namelist()[0]), engine="calamine")
    return table.set_axis(HOUSE_COLUMNS, axis=1).drop(columns="number")


def main() -> None:
    rows = data.retail()
    sample(rows).to_csv(HERE / "online_retail_sample.csv", index=False)
    snapshots(rows).to_csv(HERE / "customers.csv", index=False)
    houses().to_csv(HERE / "real_estate.csv", index=False)


if __name__ == "__main__":
    main()
