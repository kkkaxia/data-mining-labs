"""Lab 7: a dirty text export goes into PostgreSQL. Every refused line keeps its reason, a second run adds nothing.

docker compose up -d --wait
python labs/07_etl/run.py          (downloads Online Retail II once, 45 MB)
"""

import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from dmlabs import data, etl, report, sales, synthetic
from dmlabs import style as kz

HERE = Path(__file__).parent
SHOPS = 5
UNSEEN = 25  # lines damaged in every way that the checks do not notice


def planted(connection, folder: Path) -> dict:
    """Made-up exports with an answer key: refused lines must be the damaged ones, for the planted reason."""
    totals = {
        "exports": SHOPS,
        "kinds of damage": len(synthetic.FAULTS),
        "lines": 0,
        "damaged": 0,
        "refused": 0,
        "refused for the planted reason": 0,
    }
    totals |= {"correct lines": 0, "correct lines loaded": 0, "added by a second run": 0}
    for seed in range(SHOPS):
        lines, key, truth = synthetic.text_export(np.random.default_rng(seed))
        export = etl.write_export(lines, folder / "export.csv")
        etl.start_empty(connection)
        first, second = etl.load(connection, export, "export"), etl.load(connection, export, "export")
        refused = etl.rejected(connection, "export")
        totals["lines"] += first.read
        totals["damaged"] += len(key)
        totals["refused"] += first.rejected
        totals["refused for the planted reason"] += len(refused.merge(key))
        totals["correct lines"] += len(truth)
        totals["correct lines loaded"] += len(etl.loaded(connection).merge(truth.drop(columns="description")))
        totals["added by a second run"] += second.loaded
    return totals


def unseen(connection, folder: Path) -> dict:
    """Damage that leaves every line looking correct. Each kind is planted alone in the same shop."""
    refused = {}
    for name in ("decimal point lost", "comma for thousands", "year 2999", "day and month swapped", "unknown code"):
        rng = np.random.default_rng(0)
        rows = synthetic.shop(rng)
        text = rows.assign(sold_at=rows["sold_at"].dt.strftime("%Y-%m-%d %H:%M"), price=rows["price"].astype(str))
        day, month = rows["sold_at"].dt.day, rows["sold_at"].dt.month
        picked = rng.choice(rows.index[(day <= 12) & (day != month)], UNSEEN, replace=False)
        if name == "decimal point lost":  # 2.55 as 255
            text.loc[picked, "price"] = (rows.loc[picked, "price"] * 100).round().astype(int).astype(str)
        elif name == "comma for thousands":  # 1234 pounds as 1,234, which is read as 1.234
            text.loc[picked, "price"] = [f"1,{number}" for number in rng.integers(100, 1000, UNSEEN)]
        elif name == "year 2999":
            text.loc[picked, "sold_at"] = "2999" + text.loc[picked, "sold_at"].str[4:]
        elif name == "day and month swapped":
            text.loc[picked, "sold_at"] = rows.loc[picked, "sold_at"].dt.strftime("%Y-%d-%m %H:%M")
        else:
            text.loc[picked, "stock_code"] = "99999"
        etl.start_empty(connection)
        refused[name] = etl.load(connection, etl.write_export(text, folder / "unseen.csv"), "unseen").rejected
    return {"damaged in each way": UNSEEN, "refused": refused}


def shop(connection, folder: Path) -> dict:
    """Both sheets of Online Retail II as two files, then the second one again."""
    rows = data.retail()
    etl.start_empty(connection)
    runs = {}
    for name, sheet in (("first sheet", 1), ("second sheet", 2), ("second sheet again", 2)):
        part = rows[rows["sheet"] == sheet]
        text = part.assign(sold_at=part["sold_at"].dt.strftime("%Y-%m-%d %H:%M"))
        run = etl.load(connection, etl.write_export(text, folder / f"{sheet}.csv"), f"sheet {sheet}")
        runs[name] = {"read": run.read, "loaded": run.loaded, "known": run.known, "refused": run.rejected}
    refused = pd.concat([etl.rejected(connection, f"sheet {sheet}") for sheet in (1, 2)])
    return {
        "runs": runs,
        "reasons": {reason: int(count) for reason, count in refused["reason"].value_counts().items()},
        "revenue in the database": etl.goods_revenue(connection),
        "revenue in lab 1": sales.revenue(sales.clean(rows)),
    }


def figure(found: dict) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 3.9), width_ratios=[1.5, 1])
    fig.subplots_adjust(wspace=0.55)
    parts = {"loaded": kz.SERIES[0], "known": kz.QUIET, "refused": kz.SERIES[1]}
    names = {"loaded": "new, loaded", "known": "already in the database", "refused": "refused, with a reason"}
    for y, run in enumerate(found["runs"].values()):
        start = 0
        for part, color in parts.items():
            left.barh(y, run[part] / 1000, left=start, color=color, height=0.5)
            start += run[part] / 1000
        text = f"{run['loaded']:,} loaded, {run['known']:,} known, {run['refused']:,} refused"
        left.annotate(text, (0, y - 0.33), fontfamily=kz.MONO, fontsize=9.5, va="bottom")
    left.set_yticks(range(3), list(found["runs"]), color=kz.INK, va="center_baseline")
    left.set(ylim=(2.5, -0.75), xticks=[])
    left.spines[["left", "bottom"]].set_visible(False)
    x = 0.006
    for part, color in parts.items():
        left.plot(x, -0.09, "s", color=color, transform=left.transAxes, clip_on=False, markersize=8)
        left.text(x + 0.024, -0.09, names[part], transform=left.transAxes, va="center_baseline", fontsize=10.5)
        x += 0.08 + 0.018 * len(names[part])
    short = {"sign does not match the invoice type": "wrong sign"}
    kz.hbar(right, [short.get(name, name) for name in found["reasons"]], list(found["reasons"].values()), fmt="{:,.0f}",
            color=kz.SERIES[1])  # fmt: skip
    right.set_title("reasons, some lines have two", loc="left", fontsize=11, color=kz.MUTED)
    kz.heading(
        fig,
        "The second sheet repeats 1 to 9 December 2010, and nothing is loaded twice",
        "Online Retail II loaded into PostgreSQL as two files. Revenue in the database agrees with lab 1 to the penny.",
        x=left.get_position().x0 - 0.105,
        y=0.97,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    with etl.connect() as connection, tempfile.TemporaryDirectory() as folder:
        results = {"planted": planted(connection, Path(folder)), "not noticed": unseen(connection, Path(folder))}
        results["shop"] = shop(connection, Path(folder))
    figure(results["shop"])
    report.save(HERE, results)


if __name__ == "__main__":
    main()
