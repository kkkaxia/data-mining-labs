"""Data with a planted answer: a shop with a known number of errors, groups, axes, rules."""

from __future__ import annotations

import numpy as np
import pandas as pd

from dmlabs import sales

COUNTRIES = ["United Kingdom", "Germany", "France", "Poland"]


# A shop


def shop(rng: np.random.Generator, invoices: int = 1200, products: int = 150, customers: int = 250) -> pd.DataFrame:
    """Correct transactions of one year: every line is a sale or a return of a real product."""
    codes = [f"{number}" for number in 20_000 + rng.choice(9_000, products, replace=False)]
    price = np.round(rng.uniform(0.4, 25, products), 2)
    home = rng.choice(COUNTRIES, customers, p=[0.7, 0.1, 0.1, 0.1])
    minutes = np.sort(rng.choice(330 * 24 * 60, invoices, replace=False))
    lines = []
    for number, minute in enumerate(minutes):
        returned = rng.random() < 0.06
        customer = None if rng.random() < 0.2 else int(rng.integers(customers))
        for item in rng.choice(products, 1 + rng.poisson(4), replace=False):
            lines.append(
                {
                    "invoice": f"{'C' if returned else ''}{500_000 + number}",
                    "stock_code": codes[item],
                    "description": f"PRODUCT {item:03d}",
                    "quantity": int(rng.integers(1, 25)) * (-1 if returned else 1),
                    "sold_at": pd.Timestamp("2010-01-04 08:00") + pd.Timedelta(minutes=int(minute)),
                    "price": price[item],
                    "customer_id": pd.NA if customer is None else 12_000 + customer,
                    "country": COUNTRIES[0] if customer is None else home[customer],
                }
            )
    rows = pd.DataFrame(lines)
    return rows.assign(customer_id=rows["customer_id"].astype("Int64"))


def two_sheets(rng: np.random.Generator, each: int = 40) -> tuple[pd.DataFrame, dict[str, int], pd.DataFrame]:
    """The shop as a workbook of two sheets with planted problems.

    Returns the lines, the number of planted lines per problem, and the lines a correct cleaning must leave.
    """
    truth = shop(rng)
    rows = truth.copy()
    chosen = rng.choice(len(rows), 3 * each, replace=False).reshape(3, each)
    zero, repeat, sign = (rows.index[picked] for picked in chosen)
    rows.loc[zero, "price"] = 0.0
    rows.loc[sign, "quantity"] *= -1
    fees = rows.sample(each, random_state=int(rng.integers(2**31))).assign(stock_code="POST", quantity=1, price=9.5)
    fees = fees[~sales.is_return(fees)].drop_duplicates("invoice")
    rows = pd.concat([rows, rows.loc[repeat], fees], ignore_index=True).sort_values("sold_at", kind="stable")

    days = rows["sold_at"].dt.normalize()
    first_end, second_start = pd.Timestamp("2010-09-20"), pd.Timestamp("2010-09-10")
    overlap = (days >= second_start) & (days <= first_end)
    sheets = [rows[days <= first_end].assign(sheet=1), rows[days >= second_start].assign(sheet=2)]
    planted = {
        "in both sheets": int(overlap.sum()),
        "repeated line": each,
        "price not above zero": each,
        "sign does not match the invoice type": each,
        "not a product": len(fees),
    }
    return pd.concat(sheets, ignore_index=True), planted, truth.drop(index=[*zero, *sign])


# A text export of the shop for the ETL lab

FAULTS = {
    "no invoice number": ("invoice", None),
    "no stock code": ("stock_code", "  "),
    "quantity is not a whole number": ("quantity", "2.5"),
    "price is not a number": ("price", "n/a"),
    "price is not above zero": ("price", "-1.50"),
    "date does not exist": ("sold_at", "2010-02-30 10:15"),
    "customer number is not a whole number": ("customer_id", "12x46"),
    "sign does not match the invoice type": ("quantity", "flip"),
    "repeats an earlier line": ("", "copy"),
}


def text_export(rng: np.random.Generator, each: int = 25) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """The shop as untidy text, as an old till would export it.

    Returns the text lines, the answer key (source_row, reason) and the typed lines that must reach the database.
    Half of the correct lines are written in another way that is still readable: a decimal comma, a date
    with dots, spaces, small letters. Rejecting one of them is as wrong as loading a damaged one.
    """
    truth = shop(rng)
    text = truth.astype({"quantity": str, "price": str, "customer_id": "string"}).assign(
        sold_at=truth["sold_at"].dt.strftime("%Y-%m-%d %H:%M")
    )
    chosen = rng.choice(len(text), len(FAULTS) * each, replace=False).reshape(len(FAULTS), each)
    damaged = np.zeros(len(text), bool)
    damaged[chosen[:-1].ravel()] = True

    odd = (rng.random(len(text)) < 0.5) & ~damaged
    text.loc[odd, "price"] = text.loc[odd, "price"].str.replace(".", ",")
    text.loc[odd, "sold_at"] = truth.loc[odd, "sold_at"].dt.strftime("%d.%m.%Y %H:%M")
    text.loc[odd, "stock_code"] = " " + text.loc[odd, "stock_code"]
    text.loc[odd, "country"] = text.loc[odd, "country"] + " "
    text.loc[odd, "invoice"] = text.loc[odd, "invoice"].str.lower()

    reasons = pd.Series(pd.NA, index=text.index, dtype="object")
    copies = pd.DataFrame()
    for picked, (reason, (column, value)) in zip(chosen, FAULTS.items(), strict=True):
        if value == "copy":
            copies = text.loc[picked].assign(reason=reason)
            continue
        text.loc[picked, column] = (truth.loc[picked, "quantity"] * -1).astype(str) if value == "flip" else value
        reasons[picked] = reason
    lines = pd.concat([text.assign(reason=reasons), copies]).sort_index(kind="stable").reset_index(drop=True)
    lines.insert(0, "source_row", range(1, len(lines) + 1))
    key = lines.loc[lines["reason"].notna(), ["source_row", "reason"]].reset_index(drop=True)
    return lines.drop(columns=["reason", "source_row"]), key, truth[~damaged].reset_index(drop=True)


# Points


def groups(kind: str, rng: np.random.Generator, size: int = 200, spread: float = 0.6) -> tuple[np.ndarray, np.ndarray]:
    """Points with the true group of each: round groups, two moons, or groups of different density.

    The centres of the round groups are 4 apart, so a spread of 2 makes them overlap heavily.
    """
    if kind == "two moons":
        turn = rng.uniform(0, np.pi, 2 * size)
        truth = np.repeat([0, 1], size)
        x = np.where(truth == 0, np.cos(turn), 1 - np.cos(turn))
        y = np.where(truth == 0, np.sin(turn), 0.5 - np.sin(turn))
        return np.column_stack([x, y]) + rng.normal(0, 0.07, (2 * size, 2)), truth
    if kind == "round":
        centers, spreads = np.array([[0, 0], [4, 0], [2, 3.5]]), np.full(3, spread)
    elif kind == "different density":
        centers, spreads = np.array([[0, 0], [1.2, 0], [4.5, 3.5]]), np.array([0.15, 0.15, 1.1])
    else:
        raise ValueError(f"unknown kind of groups: {kind}")
    truth = np.repeat([0, 1, 2], size)
    return centers[truth] + rng.normal(size=(3 * size, 2)) * spreads[truth, None], truth


def grid_of_groups(rng: np.random.Generator, side: int = 3, size: int = 60) -> tuple[np.ndarray, np.ndarray]:
    """side x side well separated round groups."""
    centers = np.array([(x, y) for x in range(side) for y in range(side)], float) * 3
    truth = np.repeat(np.arange(len(centers)), size)
    return centers[truth] + rng.normal(0, 0.4, (len(truth), 2)), truth


def ellipse(rng: np.random.Generator, degrees: float, points: int = 1000, height: float = 0.25) -> np.ndarray:
    """Points spread evenly over an ellipse of half-axes 1 and height, turned by the angle."""
    turn, radius = rng.uniform(0, 2 * np.pi, points), np.sqrt(rng.uniform(0, 1, points))
    flat = np.column_stack([radius * np.cos(turn), height * radius * np.sin(turn)])
    return rotate(flat, degrees)


def rotate(points: np.ndarray, degrees: float) -> np.ndarray:
    a = np.radians(degrees)
    return points @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


# Baskets

TEN_RECEIPTS = [
    {"phone", "case", "screen glass"},
    {"phone", "case", "screen glass", "charger"},
    {"phone", "headphones", "power bank"},
    {"phone", "case", "power bank"},
    {"phone", "case", "screen glass", "headphones"},
    {"phone", "charger", "power bank"},
    {"watch", "headphones", "charger"},
    {"case", "screen glass"},
    {"phone", "watch", "headphones"},
    {"power bank", "charger"},
]
PLANTED_RULES = {("tea", "teapot"): "strainer", ("candle",): "matches"}


def baskets(rng: np.random.Generator, count: int = 2000, others: int = 30) -> list[set[str]]:
    """Independent items, except for two rules: the right side is added to 80% of baskets with the left side."""
    names = [f"item {number:02d}" for number in range(others)] + ["tea", "teapot", "strainer", "candle", "matches"]
    share = np.concatenate([rng.uniform(0.05, 0.25, others), [0.3, 0.3, 0.05, 0.15, 0.05]])
    made = [
        {name for name, inside in zip(names, row, strict=True) if inside}
        for row in rng.random((count, len(names))) < share
    ]
    for basket in made:
        for left, right in PLANTED_RULES.items():
            if basket.issuperset(left) and rng.random() < 0.8:
                basket.add(right)
    return made


def planted_rules() -> set[tuple[tuple[str, ...], tuple[str, ...]]]:
    """What a correct search must find: the planted rules, and what they imply when read from right to left."""
    both_ways = {(left, (right,)) for left, right in PLANTED_RULES.items()}
    both_ways |= {(right, left) for left, right in both_ways}
    return both_ways | {(("strainer",), ("tea",)), (("strainer",), ("teapot",))}
