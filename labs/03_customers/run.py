"""Lab 3, part two: groups of real customers, whether they are really there, and whether they say anything new.

python labs/03_customers/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import clusters, customers, data, report, synthetic
from dmlabs import style as kz

HERE = Path(__file__).parent
LAST = "2011-06-01"
K, SIZES = 4, list(range(2, 9))
CLOUDS = 40  # clouds of each kind for every number of groups and every date
REPEATS = 20  # how many times the stability of the real customers is measured
CONTROL = {
    "spread": [0.6, 1.0, 2.0, 2.5],
    "sets": 10,
    "clouds": 10,
}  # planted groups, to see if the comparison works at all


def compare(points: np.ndarray, k: int) -> dict:
    """Stability of k-means on the customers and on two kinds of clouds without a special combination of the columns."""
    real = np.mean([clusters.stability(points, k, np.random.default_rng(seed)) for seed in range(REPEATS)])
    found = {"customers": real}
    for name, cloud in clusters.CLOUDS.items():
        rng = np.random.default_rng(k)
        values = [clusters.stability(cloud(points, rng), k, rng) for _ in range(CLOUDS)]
        found[name] = {
            "mean": np.mean(values),
            "lowest": min(values),
            "highest": max(values),
            "at least as stable": int(np.sum(np.array(values) >= real)),
        }
    return found


def notices_planted_groups() -> dict:
    """The same comparison where three groups are really there: how often do they beat every cloud?"""
    found = {}
    for spread in CONTROL["spread"]:
        beaten, right = dict.fromkeys(clusters.CLOUDS, 0), []
        shape = {name: [] for name in ("planted groups", *clusters.CLOUDS)}
        for seed in range(CONTROL["sets"]):
            rng = np.random.default_rng(seed)
            points, truth = synthetic.groups("round", rng, size=400, spread=spread)
            points = clusters.standardize(points)
            real = clusters.stability(points, 3, rng)
            shape["planted groups"].append(silhouette(points))
            for name, cloud in clusters.CLOUDS.items():
                clouds = [cloud(points, rng) for _ in range(CONTROL["clouds"])]
                beaten[name] += real > max(clusters.stability(rival, 3, rng) for rival in clouds)
                shape[name].append(silhouette(clouds[0]))
            right.append(clusters.adjusted_rand(truth, clusters.kmeans(points, 3).labels_))
        found[f"spread {spread}"] = {
            "sets that beat every cloud": beaten,
            "silhouette of three groups": {name: np.mean(values) for name, values in shape.items()},
            "k-means against the truth": np.mean(right),
        }
    return {"sets": CONTROL["sets"], "clouds per set": CONTROL["clouds"], **found}


def silhouette(points: np.ndarray) -> float:
    return clusters.silhouette_without_noise(points, clusters.kmeans(points, 3).labels_)


def against_ranking() -> dict[str, dict[str, float]]:
    """The best group against equally many customers who had simply spent the most or bought most often."""
    found = {}
    for date, table in data.customer_snapshots().items():
        groups = customers.describe(table, groups_of(table), table["later"])
        best = groups[0]
        found[date] = {"customers": len(table), "in the best group": best["customers"]}
        found[date]["best group"] = {
            "share of later revenue": best["share of later revenue"],
            "came back": best["came back"],
        }
        for column, name in (("monetary", "spent the most"), ("frequency", "bought most often")):
            later = table.loc[customers.best_by(table, column, best["customers"]), "later"]
            found[date][name] = {
                "share of later revenue": later.sum() / table["later"].sum(),
                "came back": (later > 0).mean(),
            }
    return found


def groups_of(table) -> np.ndarray:
    return clusters.kmeans(customers.scale(table), K).labels_


def figure(table, labels: np.ndarray, groups: list[dict], there: dict) -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(12.5, 5), width_ratios=[1.25, 1])
    fig.subplots_adjust(wspace=0.24)
    colors = [kz.SERIES[0], kz.SERIES[1], kz.SERIES[2], kz.QUIET]
    jitter = np.random.default_rng(0).uniform(-0.5, 0.5, len(table))
    for group, color in zip(groups, colors, strict=True):
        inside = labels == group["label"]
        left.scatter(table["recency"][inside] + 1 + jitter[inside], table["monetary"][inside], s=7, color=color,
                     alpha=0.5, linewidths=0)  # fmt: skip
    left.set(xscale="log", yscale="log", xlim=(0.4, 700), ylim=(8, 4e7))
    left.set_xticks([1, 10, 100], ["1", "10", "100"])
    left.set_yticks([10, 100, 1000, 10000, 100000], ["10", "100", "1000", "10 000", "100 000"])
    left.minorticks_off()
    left.set(xlabel="days since the last purchase", ylabel="money spent, pounds")
    left.set_title(f"{len(table)} customers on 1 June 2011, four groups", loc="left", fontsize=11, color=kz.MUTED)
    for row, (group, color) in enumerate(zip(groups, colors, strict=True)):
        y = 0.955 - 0.052 * row
        left.plot(0.025, y, "o", color=color, transform=left.transAxes)
        share = group["share of later revenue"] * 100
        text = f"{group['customers']} customers, {share:.0f}% of revenue in the next six months"
        left.text(0.05, y, text, transform=left.transAxes, va="center_baseline", fontsize=10)

    x = np.array(SIZES)
    names = {"same columns": "same values in each column,\nsame correlation", "one normal cloud": "one normal cloud"}
    kinds = list(zip(names, (kz.MUTED, kz.QUIET), (-0.17, 0.17), strict=True))
    for name, color, shift in kinds:
        low, high, mean = ([there[str(k)][name][end] for k in SIZES] for end in ("lowest", "highest", "mean"))
        right.vlines(x + shift, low, high, color=color, linewidth=7, alpha=0.6)
        right.plot(x + shift, mean, "_", color=kz.INK, markersize=9, markeredgewidth=1.8)
    right.plot(x, [there[str(k)]["customers"] for k in SIZES], "o", color=kz.SERIES[1])
    right.set(xlabel="number of groups", ylabel="stability (adjusted Rand index)", ylim=(0.3, 1.02), xticks=x)
    right.grid(axis="y")
    text = {"xytext": (12, 0), "textcoords": "offset points", "va": "center_baseline", "fontsize": 10}
    right.plot(1.9, 0.53, "o", color=kz.SERIES[1])
    right.annotate("customers", (1.9, 0.53), **text)
    for (name, color, _), y in zip(kinds, (0.45, 0.36), strict=True):
        right.vlines(1.9, y - 0.02, y + 0.02, color=color, linewidth=7, alpha=0.6)
        right.annotate(names[name], (1.9, y), **text)
    kz.heading(
        fig,
        "Four groups are more stable than a normal cloud, but not than clouds with the same columns",
        f"Stability: groups from random halves compared with the groups from everybody. {CLOUDS} clouds of each kind.",
        x=left.get_position().x0,
        y=0.96,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    table = data.customer_snapshots()[LAST]
    labels = groups_of(table)
    groups = customers.describe(table, labels, table["later"])
    there = {str(k): compare(customers.scale(table), k) for k in SIZES}
    dates = {day: compare(customers.scale(known), K) for day, known in data.customer_snapshots().items() if day != LAST}
    dates[LAST] = there[str(K)]
    figure(table, labels, groups, there)
    for group in groups:
        del group["label"]
    report.save(
        HERE,
        {
            "date": LAST,
            "customers with one invoice": (table["frequency"] == 1).mean(),
            "groups": groups,
            "clouds of each kind": CLOUDS,
            "stability": there,
            "stability of four groups by date": dates,
            "planted groups": notices_planted_groups(),
            "against a ranking": against_ranking(),
        },
    )


if __name__ == "__main__":
    main()
