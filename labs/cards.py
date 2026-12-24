"""Draws the pictures for the table in the main README: one per lab, all of the same size.

python labs/cards.py          (uses the saved results, nothing is downloaded or trained)
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import clusters, customers, data, pca, report, series, synthetic
from dmlabs import style as kz

LABS = Path(__file__).parent
OUT = LABS.parent / "docs" / "cards"
WIDTH, HEIGHT = 900, 600


def card(name: str, draw) -> None:
    fig, ax = plt.subplots(figsize=(WIDTH / 150, HEIGHT / 150))
    ax.set_axis_off()
    fig.subplots_adjust(0, 0, 1, 1)
    draw(ax)
    fig.savefig(OUT / f"{name}.jpg", dpi=150, pil_kwargs={"quality": 92})
    plt.close(fig)


def headline(ax, number: str, text: str, color: str = kz.ACCENT) -> None:
    ax.text(0.055, 0.93, number, transform=ax.transAxes, fontsize=34, fontweight="semibold", color=color, va="top")
    ax.text(0.06, 0.745, text, transform=ax.transAxes, fontsize=13, color=kz.INK, va="top")


def transactions(ax) -> None:
    december = report.load(LABS / "01_transactions")["december 2010"]
    headline(ax, f"+{december['too high by'] * 100:.0f}%", "too much revenue in December 2010")
    values = [december["as published"] / 1e6, december["every line once"] / 1e6]
    ax.barh([1, 0], values, height=0.62, color=[kz.SERIES[1], kz.SERIES[0]])
    for y, value, name in zip([1, 0], values, ["sheets joined", "every line once"], strict=True):
        ax.text(0.03, y, f"{name}: {value:.2f} million", color="white", fontsize=12.5, va="center_baseline")
    ax.set(xlim=(-0.07, 1.2), ylim=(-0.6, 3.6))


def missing(ax) -> None:
    results = report.load(LABS / "02_missing_values")
    x = np.array(results["shares"]) * 100
    ax.plot([0, 40], [results["true"]] * 2, color=kz.QUIET, linewidth=3)
    for name, color in (("median", kz.SERIES[1]), ("5 neighbours", kz.SERIES[0])):
        y = results["at random"][name]["mean"]
        ax.plot(x, y, color=color, marker="o", linewidth=4, markersize=11)
        ax.annotate(f"{y[-1]:.2f}", (x[-1], y[-1]), xytext=(14, 0), textcoords="offset points", fontsize=17,
                    va="center_baseline", color=color)  # fmt: skip
    ax.text(6, -0.53, "filled with\nthe median", fontsize=14, color=kz.SERIES[1])
    ax.text(6, -0.705, "filled from similar houses", fontsize=14, color=kz.SERIES[0], va="top")
    ax.text(
        0.06,
        0.93,
        "correlation left when\n5% to 40% of values are missing",
        transform=ax.transAxes,
        fontsize=14,
        va="top",
    )
    ax.set(xlim=(2.5, 48), ylim=(-0.76, -0.36))


def autocorrelation(ax) -> None:
    results = report.load(LABS / "02_autocorrelation")["median"]
    walk = series.prices(series.garch_returns(1255, np.random.default_rng(5), 0.1, 0.85))
    ax.plot(walk, color=kz.SERIES[0], linewidth=1.8)
    low, high = walk.min(), walk.max()
    ax.set(xlim=(0, 1255), ylim=(low - 0.05 * (high - low), high + 0.95 * (high - low)))
    headline(ax, f"{results['price'][0]:.3f}", "day-to-day autocorrelation of a made-up price")
    ax.text(0.06, 0.65, f"{abs(results['return'][0]):.2f} for its returns: they are pure chance",
            transform=ax.transAxes, fontsize=13, va="top", color=kz.MUTED)  # fmt: skip


def moons(ax) -> None:
    points, truth = synthetic.groups("two moons", np.random.default_rng(0))
    points = clusters.standardize(points)
    for side, (name, labels) in enumerate(
        (("k-means", clusters.kmeans(points, 2).labels_), ("DBSCAN", clusters.dbscan(points, 0.25)))
    ):
        for label, color in zip((0, 1), kz.SERIES, strict=False):
            ax.scatter(
                points[labels == label, 0] + 4.6 * side, points[labels == label, 1], s=13, color=color, linewidths=0
            )
        score = clusters.adjusted_rand(truth, labels)
        ax.text(4.6 * side, 2.35, f"{name}  {score:.2f}", ha="center", fontsize=17, fontweight="semibold")
    ax.axvline(2.3, color=kz.GRID, linewidth=1.5)
    ax.set(xlim=(-2.2, 6.8), ylim=(-2.7, 3.3), aspect="equal")


def shoppers(ax) -> None:
    table = data.customer_snapshots()["2011-06-01"]
    labels = clusters.kmeans(customers.scale(table), 4).labels_
    groups = customers.describe(table, labels, table["later"])
    jitter = np.random.default_rng(0).uniform(-0.5, 0.5, len(table))
    for group, color in zip(groups, [*kz.SERIES[:3], kz.QUIET], strict=True):
        inside = labels == group["label"]
        x, y = np.log10(table["recency"][inside] + 1 + jitter[inside]), np.log10(table["monetary"][inside])
        ax.scatter(x, y, s=6, color=color, alpha=0.6, linewidths=0)
    ax.set(xlim=(-0.4, 2.85), ylim=(0.6, 7.8))
    best = groups[0]
    share = f"{best['share of later revenue'] * 100:.0f}%"
    headline(ax, share, f"of later revenue from {best['customers']} of {len(table)} customers", kz.SERIES[0])


def axes_of_a_cloud(ax) -> None:
    cloud = synthetic.ellipse(np.random.default_rng(0), 40)
    found = pca.fit(cloud)
    ax.scatter(*cloud.T, s=9, color=kz.SERIES[0], alpha=0.5, linewidths=0)
    for direction, share in zip(found.directions, found.share, strict=True):
        end = direction * np.sqrt(share) * (1 if direction[0] > 0 else -1)
        ax.annotate("", found.mean + end, found.mean, arrowprops={"arrowstyle": "-|>", "color": kz.ACCENT, "lw": 4,
                                                                  "mutation_scale": 24})  # fmt: skip
    ax.set(aspect="equal", xlim=(-1.45, 0.95), ylim=(-0.75, 0.85))
    headline(ax, f"{pca.angle(found.directions[0]):.1f}°", "found, 40° planted")


def rules(ax) -> None:
    bands = report.load(LABS / "04_basket_rules")["shop"]["by confidence in the first year"]
    shares = [band["still at least 0.5"] / band["rules"] * 100 for band in bands.values()]
    kz.hbar(ax, [""] * 4, shares)
    for text in ax.texts:
        text.set_visible(False)
    for y, (name, share) in enumerate(zip(bands, shares, strict=True)):
        ax.text(3, y, name, color="white", fontsize=14, va="center_baseline")
        ax.text(share + 2, y, f"{share:.0f}%", fontsize=15, va="center_baseline", fontfamily=kz.MONO)
    ax.set(xlim=(-7, 121), ylim=(3.7, -2.0))
    ax.text(
        0.055,
        0.93,
        "rules that still hold a year later,\nby their first confidence",
        transform=ax.transAxes,
        fontsize=15,
        va="top",
    )


def loading(ax) -> None:
    results = report.load(LABS / "07_etl")
    first, again = results["shop"]["runs"]["second sheet"], results["shop"]["runs"]["second sheet again"]
    planted = results["planted"]
    headline(ax, f"{planted['refused for the planted reason']} of {planted['damaged']}",
             f"lines damaged in {planted['kinds of damage']} known ways are refused")  # fmt: skip
    parts = (("loaded", kz.SERIES[0]), ("known", kz.QUIET), ("refused", kz.SERIES[1]))
    for y, run in ((1, first), (0, again)):
        start = 0
        for part, color in parts:
            ax.barh(y, run[part], left=start, height=0.6, color=color)
            start += run[part]
    ax.text(12_000, 1, f"first run: {first['loaded']:,} loaded", color="white", fontsize=13, va="center_baseline")
    ax.text(
        12_000,
        0,
        f"second run: {again['loaded']} loaded, {again['known']:,} known",
        color=kz.INK,
        fontsize=13,
        va="center_baseline",
    )
    ax.set(xlim=(-32_000, 575_000), ylim=(-0.6, 3.6))


def main() -> None:
    kz.use()
    OUT.mkdir(parents=True, exist_ok=True)
    for name, draw in {
        "01_transactions": transactions,
        "02_missing_values": missing,
        "02_autocorrelation": autocorrelation,
        "03_clustering": moons,
        "03_customers": shoppers,
        "04_pca": axes_of_a_cloud,
        "04_basket_rules": rules,
        "07_etl": loading,
    }.items():
        card(name, draw)


if __name__ == "__main__":
    main()
