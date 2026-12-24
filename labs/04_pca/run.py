"""Lab 4, part one: principal components of a cloud whose axes are known.

python labs/04_pca/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import pca, report, synthetic
from dmlabs import style as kz
from dmlabs.clusters import standardize

HERE = Path(__file__).parent
ANGLE = 40
TURNS = list(range(0, 91, 5))
HEIGHTS = [0.25, 0.5, 0.8, 0.95]  # the shorter half-axis; the longer one is 1
SIZES = [30, 100, 300, 1000]
ROUNDS = 300


def rotations() -> dict[str, list[float]]:
    """Share of the first component when one cloud is turned, without and with standardization."""
    cloud = synthetic.ellipse(np.random.default_rng(0), 0, points=1000)
    shares = {"as measured": [], "standardized": []}
    for degrees in TURNS:
        turned = synthetic.rotate(cloud, degrees)
        shares["as measured"].append(pca.fit(turned).share[0])
        shares["standardized"].append(pca.fit(standardize(turned)).share[0])
    return shares


def angle_errors() -> dict[str, dict[str, float]]:
    """Median error of the found direction in degrees, for flat and for almost round clouds."""
    errors = {}
    for height in HEIGHTS:
        for size in SIZES:
            rng = np.random.default_rng(size)
            found = [
                pca.angle(pca.fit(synthetic.ellipse(rng, ANGLE, size, height)).directions[0]) for _ in range(ROUNDS)
            ]
            off = np.abs(np.array(found) - ANGLE)
            errors.setdefault(f"half-axis {height}", {})[f"{size} points"] = np.median(np.minimum(off, 180 - off))
    return errors


def figure(shares: dict, errors: dict) -> None:
    fig, (first, second, third) = plt.subplots(1, 3, figsize=(12.5, 4.3), width_ratios=[1.05, 1, 1])
    fig.subplots_adjust(wspace=0.34)
    cloud = synthetic.ellipse(np.random.default_rng(0), ANGLE)
    found = pca.fit(cloud)
    first.scatter(*cloud.T, s=5, color=kz.SERIES[0], alpha=0.45, linewidths=0)
    for direction, share in zip(found.directions, found.share, strict=True):
        end = direction * np.sqrt(share) * (1 if direction[0] > 0 else -1)
        first.annotate(
            "", found.mean + end, found.mean, arrowprops={"arrowstyle": "-|>", "color": kz.ACCENT, "lw": 2.2}
        )
    first.set(aspect="equal", xlim=(-1, 1), ylim=(-1, 1))
    kz.frame(first)
    kz.tag(first, f"planted {ANGLE}, found {pca.angle(found.directions[0]):.1f} degrees")

    for values, color in zip(shares.values(), kz.SERIES, strict=False):
        second.plot(TURNS, values, color=color)
    second.annotate(
        "as measured", (45, shares["as measured"][9]), xytext=(0, 7), textcoords="offset points", ha="center"
    )
    second.annotate("standardized", (45, shares["standardized"][9]), xytext=(0, -24), textcoords="offset points",
                    ha="center")  # fmt: skip
    second.set(xlabel="turn of the cloud, degrees", ylim=(0.45, 1.02), xticks=[0, 30, 60, 90])
    second.set_ylabel("share of the first component")
    second.grid(axis="y")

    for (name, values), color in zip(list(errors.items())[::2], (kz.SERIES[0], kz.SERIES[1]), strict=False):
        third.plot(SIZES, list(values.values()), color=color, marker="o", markersize=5)
        third.annotate(name, (SIZES[1], list(values.values())[1]), xytext=(6, 6), textcoords="offset points")
    third.set(xscale="log", xlabel="points", ylim=(0, None))
    third.set_xticks(SIZES, SIZES)
    third.minorticks_off()
    third.set_ylabel("median error, degrees")
    third.grid(axis="y")
    kz.heading(
        fig,
        "Turning a cloud changes the shares only after standardization",
        "Points spread evenly over an ellipse. The rounder it is, the more points are needed to find its axis.",
        x=first.get_position().x0,
        y=0.97,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    shares, errors = rotations(), angle_errors()
    figure(shares, errors)
    cloud = synthetic.ellipse(np.random.default_rng(0), ANGLE)
    found = pca.fit(cloud)
    report.save(
        HERE,
        {
            "planted angle": ANGLE,
            "found angle": pca.angle(found.directions[0]),
            "share of the first component": found.share[0],
            "exact share": 1 / (1 + 0.25**2),
            "turns": TURNS,
            "share after a turn": shares,
            "median angle error": errors,
        },
    )


if __name__ == "__main__":
    main()
