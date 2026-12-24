import numpy as np
import pandas as pd
import psycopg
import pytest

from dmlabs import data, etl, sales, synthetic


def line(
    invoice="1",
    stock_code="20001",
    quantity="2",
    price="5.00",
    sold_at="2010-03-05 14:20",
    customer_id="7",
    country="Poland",
):
    return {"invoice": invoice, "stock_code": stock_code, "description": "TEA", "quantity": quantity,
            "sold_at": sold_at, "price": price, "customer_id": customer_id, "country": country}  # fmt: skip


def send(database, tmp_path, *lines, source="file") -> etl.Run:
    return etl.load(database, etl.write_export(pd.DataFrame(lines), tmp_path / f"{source}.csv"), source)


@pytest.mark.parametrize("seed", range(3))
def test_exactly_the_damaged_lines_are_refused(database, tmp_path, seed):
    lines, key, truth = synthetic.text_export(np.random.default_rng(seed))
    run = etl.load(database, etl.write_export(lines, tmp_path / "export.csv"), "export")
    assert (run.read, run.loaded, run.rejected) == (len(lines), len(truth), len(key))
    refused = etl.rejected(database, "export")
    assert refused.to_numpy().tolist() == key.to_numpy().tolist()
    columns = ["invoice", "stock_code", "quantity", "price", "sold_at", "customer_id", "country"]
    stored, correct = (
        x[columns].sort_values(columns).reset_index(drop=True) for x in (etl.loaded(database), truth)
    )  # fmt: skip
    pd.testing.assert_frame_equal(stored, correct, check_dtype=False)


def test_a_second_run_adds_nothing(database, tmp_path):
    lines, key, truth = synthetic.text_export(np.random.default_rng(0))
    export = etl.write_export(lines, tmp_path / "export.csv")
    etl.load(database, export, "export")
    before = etl.loaded(database)
    assert etl.load(database, export, "export") == etl.Run(len(lines), 0, len(truth), len(key))
    pd.testing.assert_frame_equal(etl.loaded(database), before)
    assert len(etl.rejected(database, "export")) == len(key)


def test_different_ways_of_writing_the_same_line_are_read(database, tmp_path):
    run = send(
        database, tmp_path, line(price="5,00", sold_at="05.03.2010 14:20", stock_code=" 85206a ", customer_id="")
    )
    assert run.loaded == 1
    stored = etl.loaded(database).iloc[0]
    assert (stored["stock_code"], stored["price"], stored["sold_at"]) == ("85206A", 5, pd.Timestamp("2010-03-05 14:20"))
    assert pd.isna(stored["customer_id"])


def test_a_line_can_have_two_reasons_and_keeps_its_text(database, tmp_path):
    send(database, tmp_path, line(invoice="", price="n/a"))
    assert etl.rejected(database, "file")["reason"].tolist() == ["no invoice number", "price is not a number"]
    assert database.execute("select line ->> 'price' from shop.rejected").fetchone() == ("n/a",)


def test_an_invoice_sent_again_in_another_order_is_known(database, tmp_path):
    first, second = line(), line(stock_code="20002")
    send(database, tmp_path, first, second)
    assert send(database, tmp_path, second, first, source="later") == etl.Run(2, 0, 2, 0)


def test_a_changed_line_of_a_stored_invoice_is_refused(database, tmp_path):
    send(database, tmp_path, line())
    assert send(database, tmp_path, line(quantity="3"), source="later") == etl.Run(1, 0, 0, 1)
    assert etl.rejected(database, "later")["reason"].tolist() == ["stored earlier with other values"]


A, B, C = line(), line(stock_code="20002"), line(stock_code="20003")
CHANGED = "stored earlier with other values"


@pytest.mark.parametrize("change", [{"quantity": "3"}, {"price": "6"}, {"customer_id": "8"}, {"customer_id": ""},
                                    {"country": "France"}, {"sold_at": "2010-03-06 14:20"}])  # fmt: skip
@pytest.mark.parametrize("others", [[], [B], [A, B], [B, A, C]])
def test_a_change_of_a_stored_product_is_refused_wherever_it_stands(database, tmp_path, change, others):
    send(database, tmp_path, A, B)
    send(database, tmp_path, *others, line(**change), source="later")
    reason = "repeats an earlier line" if A in others and change.keys() & {"customer_id", "country"} else CHANGED
    assert etl.rejected(database, "later")["reason"].tolist() == [reason]
    stored = etl.loaded(database)
    assert len(stored) == 2 + (C in others)
    assert stored.query("stock_code == '20001'")[
        ["quantity", "price", "customer_id", "country"]
    ].to_numpy().tolist() == [[2, 5, 7, "Poland"]]


def test_a_refused_change_stays_refused_when_it_is_sent_again(database, tmp_path):
    send(database, tmp_path, A)
    for _ in range(3):
        assert send(database, tmp_path, A, line(quantity="3"), source="later") == etl.Run(2, 0, 1, 1)


def test_a_new_product_of_a_stored_invoice_is_added_wherever_it_stands(database, tmp_path):
    send(database, tmp_path, A, B)
    assert send(database, tmp_path, C, A, B, source="later") == etl.Run(3, 1, 2, 0)
    assert sorted(etl.loaded(database)["stock_code"]) == ["20001", "20002", "20003"]


def test_a_repaired_line_may_stand_next_to_another_line_of_the_product(database, tmp_path):
    send(database, tmp_path, A, line(quantity="3", price="n/a"))
    assert send(database, tmp_path, line(quantity="4"), line(quantity="3")).rejected == 2  # A is missing: a change
    send(database, tmp_path, A, line(quantity="3", price="n/a"))
    assert send(database, tmp_path, A, line(quantity="3"), line(quantity="4")).rejected == 2  # one refused, two sent
    send(database, tmp_path, A, line(quantity="3", price="n/a"))
    assert send(database, tmp_path, A, line(quantity="3")) == etl.Run(2, 1, 1, 0)


ODD = ["12346.0", "12x46", "-5", "ABC", "1e3", "12345678901", "5.123456", "nan", "NULL", "?", "0x1F", "٣",
       "2010-03-05", "2010-03-05 14:20 BC", "2010-03-05 14:20+05", "05/03/2010 14:20", "2010-03-05T14:20"]  # fmt: skip


@pytest.mark.parametrize("column", etl.COLUMNS)
def test_no_value_becomes_empty_without_a_reason(database, tmp_path, column):
    """Every odd value is either refused or stored as it was written."""
    for value in ODD:
        etl.start_empty(database)
        if send(database, tmp_path, line() | {column: value}).rejected:
            assert not etl.rejected(database, "file").empty
            continue
        query = f"select {column}::text from shop.sale_line join shop.product using (stock_code)"
        stored = database.execute(query).fetchone()[0]
        assert stored in (value, value.upper()) or float(stored) == float(value)


def test_an_unreadable_customer_does_not_hide_the_readable_copy(database, tmp_path):
    assert send(database, tmp_path, line(customer_id="12x46"), line()) == etl.Run(2, 1, 0, 1)
    assert etl.loaded(database)["customer_id"].tolist() == [7]


def test_a_description_that_comes_later_is_kept(database, tmp_path):
    send(database, tmp_path, line() | {"description": ""})
    send(database, tmp_path, line(invoice="2"), source="later")
    assert database.execute("select description from shop.product").fetchone() == ("TEA",)


def test_a_repaired_file_adds_only_the_missing_line(database, tmp_path):
    send(database, tmp_path, line(), line(stock_code="20002", price="n/a"))
    assert send(database, tmp_path, line(), line(stock_code="20002")) == etl.Run(2, 1, 1, 0)


def test_a_failed_run_leaves_the_database_as_it_was(database, tmp_path):
    send(database, tmp_path, line())
    broken = tmp_path / "broken.csv"
    broken.write_text("invoice,something else\n1,2\n", encoding="utf-8")
    with pytest.raises(psycopg.Error):
        etl.load(database, broken, "broken")
    assert len(etl.loaded(database)) == 1
    assert database.execute("select count(*) from shop.run").fetchone() == (1,)


def test_revenue_in_the_database_agrees_with_pandas(database, tmp_path):
    """The stored sample of Online Retail II, sent as two files with 128 lines in both."""
    rows = data.retail_sample()
    known = 0
    for sheet, part in rows.groupby("sheet"):
        text = part.assign(sold_at=part["sold_at"].dt.strftime("%Y-%m-%d %H:%M"))
        known += etl.load(database, etl.write_export(text, tmp_path / "part.csv"), f"sheet {sheet}").known
    assert known > 100
    assert etl.goods_revenue(database) == pytest.approx(sales.revenue(sales.clean(rows)), abs=0.001)


def test_a_repaired_line_disappears_from_the_refused_ones(database, tmp_path):
    send(database, tmp_path, line(price="n/a"))
    send(database, tmp_path, line())
    assert len(etl.loaded(database)) == 1
    assert etl.rejected(database, "file").empty
