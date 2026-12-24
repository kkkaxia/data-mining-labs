"""Reads the open datasets. Online Retail II is downloaded once from UCI and its checksum is verified."""

from __future__ import annotations

import hashlib
import io
import os
import urllib.request
import zipfile
from functools import cache
from pathlib import Path

import pandas as pd

CACHE = Path(os.environ.get("DMLABS_CACHE", Path.home() / ".cache" / "dmlabs"))
STORED = Path(__file__).resolve().parents[2] / "data"

RETAIL_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RETAIL_SHA256 = "bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980"
COLUMNS = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "sold_at",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def retail_path() -> Path:
    """Path to the Online Retail II workbook (45 MB); the first call downloads it."""
    path = CACHE / "online_retail_II.xlsx"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("downloading Online Retail II from archive.ics.uci.edu")
        with urllib.request.urlopen(RETAIL_URL) as answer:
            workbook = zipfile.ZipFile(io.BytesIO(answer.read())).read("online_retail_II.xlsx")
        if hashlib.sha256(workbook).hexdigest() != RETAIL_SHA256:
            raise RuntimeError("Online Retail II: the downloaded file has a different checksum, try again")
        path.write_bytes(workbook)
    return path


@cache
def _workbook() -> pd.DataFrame:
    text = {"Invoice": str, "StockCode": str, "Description": str}
    sheets = pd.read_excel(retail_path(), sheet_name=None, engine="calamine", dtype=text)
    return pd.concat([tidy(rows, number) for number, rows in enumerate(sheets.values(), 1)], ignore_index=True)


def retail() -> pd.DataFrame:
    """All 1 067 371 lines of Online Retail II as published, with the number of the sheet they come from."""
    return _workbook().copy()


def retail_sample() -> pd.DataFrame:
    """Lines of 40 customers and 40 anonymous invoices from the same workbook, stored in the repository."""
    rows = pd.read_csv(
        STORED / "online_retail_sample.csv",
        dtype={"invoice": str, "stock_code": str, "description": str, "customer_id": "Int64"},
        parse_dates=["sold_at"],
    )
    return rows


def tidy(rows: pd.DataFrame, sheet: int) -> pd.DataFrame:
    rows = rows.rename(columns=COLUMNS)
    rows["stock_code"] = rows["stock_code"].str.strip().str.upper()
    rows["customer_id"] = rows["customer_id"].astype("Int64")
    return rows.assign(sheet=sheet)


def customer_snapshots() -> dict[str, pd.DataFrame]:
    """Recency, frequency, money and later purchases of all customers on five dates, made by data/prepare.py."""
    table = pd.read_csv(STORED / "customers.csv")
    return {date: rows.drop(columns="date").set_index("customer_id") for date, rows in table.groupby("date")}


def houses() -> pd.DataFrame:
    """Prices of 414 houses in New Taipei with six features and no missing values."""
    return pd.read_csv(STORED / "real_estate.csv")
