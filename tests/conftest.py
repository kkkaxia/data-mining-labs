import os

import matplotlib
import psycopg
import pytest

from dmlabs import data, etl

matplotlib.use("Agg")


def pytest_collection_modifyitems(items):
    """Tests on the whole Online Retail II run only where the workbook has already been downloaded."""
    if (data.CACHE / "online_retail_II.xlsx").exists():
        return
    skip = pytest.mark.skip(reason="Online Retail II is not downloaded, run labs/01_transactions/run.py first")
    for item in items:
        if "retail" in item.keywords:
            item.add_marker(skip)


@pytest.fixture
def database():
    """An empty shop database. Without PostgreSQL these tests are skipped here, but fail in CI."""
    try:
        connection = etl.connect()
    except psycopg.OperationalError:
        if os.environ.get("CI"):
            raise
        pytest.skip("PostgreSQL is not running, start it with: docker compose up -d --wait")
    with connection:
        etl.start_empty(connection)
        yield connection
