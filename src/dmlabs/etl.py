"""Loads a text export of transactions into PostgreSQL: land, check, load, report.

The checks are in SQL (sql/check.sql). One run is one transaction: if anything fails, the database stays as it was.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import psycopg

SQL = Path(__file__).resolve().parent / "sql"
DSN = os.environ.get("DMLABS_DSN", "postgresql://postgres:postgres@localhost:55432/postgres")
COLUMNS = ["invoice", "stock_code", "description", "quantity", "sold_at", "price", "customer_id", "country"]


@dataclass(frozen=True)
class Run:
    read: int
    loaded: int
    known: int  # already in the database with the same content
    rejected: int


def connect() -> psycopg.Connection:
    return psycopg.connect(DSN, connect_timeout=5, autocommit=True)  # transactions only where the code opens them


def start_empty(connection: psycopg.Connection) -> None:
    """Drops what an earlier experiment left behind and creates the tables."""
    with connection.transaction():
        connection.execute("drop schema if exists staging, shop cascade")
        connection.execute((SQL / "schema.sql").read_text(encoding="utf-8"))


def load(connection: psycopg.Connection, export: Path, source: str) -> Run:
    """Loads one CSV file. Running it again with the same file adds nothing."""
    # a client-side cursor, because the SQL files have several statements with a parameter
    with connection.transaction(), psycopg.ClientCursor(connection) as cursor:
        cursor.execute("truncate staging.line restart identity")
        with (
            export.open("rb") as file,
            cursor.copy(f"copy staging.line ({', '.join(COLUMNS)}) from stdin (format csv, header match)") as copy,
        ):
            while block := file.read(1 << 20):
                copy.write(block)
        cursor.execute("analyze staging.line")
        cursor.execute((SQL / "check.sql").read_text(encoding="utf-8"), {"source": source})
        cursor.execute("analyze checked")
        cursor.execute((SQL / "load.sql").read_text(encoding="utf-8"), {"source": source})
        while cursor.nextset():
            pass
        return Run(*cursor.fetchone())


def write_export(rows: pd.DataFrame, path: Path) -> Path:
    rows[COLUMNS].to_csv(path, index=False)
    return path


def rejected(connection: psycopg.Connection, source: str) -> pd.DataFrame:
    """Rejected lines of one file, one row per reason."""
    found = connection.execute(
        "select source_row, unnest(reasons) from shop.rejected where source = %s order by 1, 2", [source]
    )
    return pd.DataFrame(found.fetchall(), columns=["source_row", "reason"])


def loaded(connection: psycopg.Connection) -> pd.DataFrame:
    found = connection.execute(
        "select invoice, stock_code, customer_id, country, quantity, price::float8, sold_at"
        " from shop.sale_line order by sold_at, invoice, line_no"
    )
    return pd.DataFrame(found.fetchall(), columns=[column.name for column in found.description])


def goods_revenue(connection: psycopg.Connection) -> float:
    """The same number as in lab 1, counted by the database."""
    query = (
        "select sum(quantity * price)::float8 from shop.sale_line join shop.product using (stock_code) where is_goods"
    )
    return connection.execute(query).fetchone()[0]
