"""Lab 2, part one: values are removed on purpose, filled in four ways, and a known correlation is measured again.

python labs/02_missing_values/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import data, missing, report
from dmlabs import style as kz

HERE = Path(__file__).parent
SHARES = [0.05, 0.1, 0.2, 0.3, 0.4]
ROUNDS = 50
HOLES = {"at random": missing.remove_at_random, "only large values": missing.remove_largest}


def experiment(houses) -> dict:
    """Correlation of the distance to the metro with the price, after removing and filling the distance."""
    distance, price = houses["distance_to_metro"].to_numpy(), houses["price_per_area"].to_numpy()
    place = houses[["latitude", "longitude", "house_age", "shops_nearby"]].to_numpy()
    weak = houses[["house_age", "shops_nearby"]].to_numpy()
    methods = {
        "row left out": lambda x: x,
        "median": missing.fill_with_median,
        "mean": missing.fill_with_mean,
        "5 neighbours": lambda x: missing.fill_from_neighbours(x, place),
        "5 neighbours, no coordinates": lambda x: missing.fill_from_neighbours(x, weak),
    }
    results = {"true": missing.correlation(distance, price)}
    for holes, remove in HOLES.items():
        results[holes] = {name: {"mean": [], "sd": []} for name in methods}
        for share in SHARES:
            damaged = [remove(distance, share, np.random.default_rng(seed)) for seed in range(ROUNDS)]
            for name, fill in methods.items():
                found = [missing.correlation(fill(x), price) for x in damaged]
                results[holes][name]["mean"].append(float(np.mean(found)))
                results[holes][name]["sd"].append(float(np.std(found)))
    return results


def figure(results: dict) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), sharey=True)
    fig.subplots_adjust(wspace=0.32)
    colors = {"row left out": kz.SERIES[2], "median": kz.SERIES[1], "5 neighbours": kz.SERIES[0]}
    for ax, holes in zip(axes, HOLES, strict=True):
        ax.axhline(results["true"], color=kz.QUIET, linewidth=1.5)
        for name, color in colors.items():
            mean, sd = (np.array(results[holes][name][part]) for part in ("mean", "sd"))
            x = np.array(SHARES) * 100
            ax.fill_between(x, mean - sd, mean + sd, color=color, alpha=0.15, linewidth=0)
            ax.plot(x, mean, color=color, marker="o", markersize=5)
        ax.set(xlabel="removed distances, %", xlim=(3, 42), ylim=(-0.74, -0.2))
        ax.grid(axis="y")
        kz.tag(ax, f"missing: {holes}")
    axes[0].set_ylabel("correlation of distance and price")
    last = {holes: {name: results[holes][name]["mean"][-1] for name in colors} for holes in HOLES}
    for ax, holes, moves in zip(axes, HOLES, ({"row left out": 9, "5 neighbours": -9}, {}), strict=True):
        for name in colors:
            ax.annotate(name, (40, last[holes][name]), xytext=(9, moves.get(name, 0)), textcoords="offset points",
                        va="center", annotation_clip=False)  # fmt: skip
    kz.heading(
        fig,
        "The median weakens a correlation, even when values are missing at random",
        f"414 houses, {ROUNDS} rounds, band of one standard deviation. Grey line: correlation before the removal.",
        x=axes[0].get_position().x0,
        y=0.97,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    houses = data.houses()
    results = experiment(houses)
    figure(results)
    report.save(HERE, {"houses": len(houses), "shares": SHARES, "rounds": ROUNDS, **results})


if __name__ == "__main__":
    main()
