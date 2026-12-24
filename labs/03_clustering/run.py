"""Lab 3, part one: k-means and DBSCAN on points whose groups are known.

python labs/03_clustering/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import clusters, report, synthetic
from dmlabs import style as kz

HERE = Path(__file__).parent
KINDS = ["round", "two moons", "different density"]
EPS = np.round(np.arange(0.05, 0.71, 0.05), 2)
SETS = 20  # sets of points per kind
STARTS = [1, 2, 5, 10]


def compare(kind: str) -> dict:
    """How well both methods find the true groups, and what the choice of eps costs. Mean over the sets."""
    scores = {name: [] for name in ("k-means", "best eps", "eps by score without noise", "eps by score with noise")}
    lost = {"eps by score without noise": [], "eps by score with noise": []}
    for seed in range(SETS):
        points, truth = synthetic.groups(kind, np.random.default_rng(seed))
        points = clusters.standardize(points)
        scores["k-means"].append(clusters.adjusted_rand(truth, clusters.kmeans(points, truth.max() + 1).labels_))
        labels = [clusters.dbscan(points, eps) for eps in EPS]
        right = [clusters.adjusted_rand(truth, found) for found in labels]
        scores["best eps"].append(max(right))
        for name, score in (
            ("eps by score without noise", clusters.silhouette_without_noise),
            ("eps by score with noise", clusters.silhouette_with_noise),
        ):
            chosen = int(np.argmax([-1 if (s := score(points, found)) is None else s for found in labels]))
            scores[name].append(right[chosen])
            lost[name].append(float((labels[chosen] == clusters.NOISE).mean()))
    return {
        "adjusted Rand": {
            name: {"mean": np.mean(found), "lowest": min(found), "sets below 0.5": sum(x < 0.5 for x in found)}
            for name, found in scores.items()
        },
        "share called noise": {name: np.mean(found) for name, found in lost.items()},
    }


def step_by_step(kind: str) -> dict:
    """k-means on the first set of points, from the start with the most steps. animate.py draws the same run."""
    points, truth = synthetic.groups(kind, np.random.default_rng(0))
    points = clusters.standardize(points)
    runs = clusters.kmeans_runs(points, truth.max() + 1)
    longest = max(runs, key=len)
    kept = clusters.kmeans(points, truth.max() + 1).labels_
    return {
        "sum of squares": [step.inertia for step in longest],
        "adjusted Rand": [clusters.adjusted_rand(truth, step.labels) for step in longest],
        "points": len(points),
        "points in the wrong group": int(clusters.in_wrong_group(truth, longest[-1].labels).sum()),
        "starts": len(runs),
        "starts that end in the groups of scikit-learn": sum(
            clusters.adjusted_rand(kept, run[-1].labels) == 1 for run in runs
        ),
    }


def random_starts() -> dict[int, float]:
    """In how many of 200 runs k-means finds all 25 separate groups, by the number of random starts."""
    points, truth = synthetic.grid_of_groups(np.random.default_rng(0), side=5)
    best = clusters.kmeans(points, 25, starts=50).inertia_
    return {
        starts: float(
            np.mean([clusters.kmeans(points, 25, starts, seed).inertia_ < best * 1.001 for seed in range(200)])
        )
        for starts in STARTS
    }


def figure(results: dict) -> None:
    fig, axes = plt.subplots(2, 3, figsize=(12.5, 7.6))
    fig.subplots_adjust(wspace=0.08, hspace=0.18)
    for column, kind in enumerate(KINDS):
        points, truth = synthetic.groups(kind, np.random.default_rng(0))
        points = clusters.standardize(points)
        found = [clusters.dbscan(points, eps) for eps in EPS]
        best = int(np.argmax([clusters.adjusted_rand(truth, labels) for labels in found]))
        for row, (name, labels) in enumerate(
            (
                ("k-means", clusters.kmeans(points, truth.max() + 1).labels_),
                (f"dbscan, eps {EPS[best]:.2f}", found[best]),
            )
        ):
            ax = axes[row, column]
            for color, label in zip(kz.SERIES, np.argsort(-np.bincount(labels[labels >= 0]))[:3], strict=False):
                ax.scatter(*points[labels == label].T, s=9, color=color, linewidths=0)
            other = (labels == clusters.NOISE) | ~np.isin(labels, np.argsort(-np.bincount(labels[labels >= 0]))[:3])
            ax.scatter(*points[other].T, s=9, color=kz.QUIET, linewidths=0)
            kz.frame(ax)
            kz.tag(ax, f"{name}: {clusters.adjusted_rand(truth, labels):.2f}", dark=row == 0)
            if row == 1:
                ax.set_xlabel(kind, fontsize=12, color=kz.INK, labelpad=8)
    kz.heading(
        fig,
        "k-means needs round groups of similar width, DBSCAN needs the right eps",
        "Tags: adjusted Rand index against the true groups, 1 is a perfect match. Grey points: noise. "
        "Here eps is picked with the truth known.",
        x=axes[0, 0].get_position().x0,
        y=0.93,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    results = {kind: compare(kind) for kind in KINDS}
    figure(results)
    report.save(
        HERE,
        {
            "sets": SETS,
            "eps": EPS,
            **results,
            "25 groups found, by random starts": random_starts(),
            "step by step": {kind: step_by_step(kind) for kind in ("round", "two moons")},
        },
    )


if __name__ == "__main__":
    main()
