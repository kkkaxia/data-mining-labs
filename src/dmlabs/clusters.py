"""k-means and DBSCAN, and two questions about any grouping: is it right, and does it come out again?"""

from __future__ import annotations

import numpy as np
from scipy.stats import norm, rankdata
from sklearn.cluster import DBSCAN, KMeans
from sklearn.metrics import silhouette_score

NOISE = -1


def standardize(points: np.ndarray) -> np.ndarray:
    return (points - points.mean(axis=0)) / points.std(axis=0)


def kmeans(points: np.ndarray, k: int, starts: int = 10, seed: int = 0) -> KMeans:
    """k-means keeps the best of several random starts. One start often stops in a worse solution."""
    return KMeans(k, n_init=starts, random_state=seed).fit(points)


def dbscan(points: np.ndarray, eps: float, min_points: int = 5) -> np.ndarray:
    """Group of every point; NOISE marks points without enough neighbours."""
    return DBSCAN(eps=eps, min_samples=min_points).fit_predict(points)


def adjusted_rand(first: np.ndarray, second: np.ndarray) -> float:
    """Share of point pairs on which two groupings agree, corrected for chance: 1 is the same, 0 is random."""
    _, a = np.unique(first, return_inverse=True)
    _, b = np.unique(second, return_inverse=True)
    table = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(table, (a, b), 1)

    def pairs(counts: np.ndarray) -> float:
        return float((counts * (counts - 1) / 2).sum())

    together, in_a, in_b = pairs(table), pairs(table.sum(axis=1)), pairs(table.sum(axis=0))
    by_chance = in_a * in_b / pairs(np.array([len(a)]))
    best = (in_a + in_b) / 2
    return 1.0 if best == by_chance else (together - by_chance) / (best - by_chance)


def stability(points: np.ndarray, k: int, rng: np.random.Generator, rounds: int = 10) -> float:
    """Groups found on random halves are compared with the groups found on all points; the mean adjusted Rand index."""
    everyone = kmeans(points, k, starts=5)
    scores = []
    for _ in range(rounds):
        half = rng.choice(len(points), len(points) // 2, replace=False)
        scores.append(adjusted_rand(everyone.labels_, kmeans(points[half], k, starts=5).predict(points)))
    return float(np.mean(scores))


def cloud_with_same_columns(points: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """The same values in every column and nearly the same correlation, but the columns are combined anew.

    A clump in a single column stays, for example the many customers with one invoice. Groups that can be seen in single
    columns therefore survive in part. What is lost is any special combination of the columns.
    """
    size = len(points)
    normal = norm.ppf((rankdata(points, axis=0) - 0.5) / size)
    cloud = rng.multivariate_normal(np.zeros(points.shape[1]), np.corrcoef(normal.T), size, method="cholesky")
    order = cloud.argsort(axis=0).argsort(axis=0)
    return np.take_along_axis(np.sort(points, axis=0), order, axis=0)


def normal_cloud(points: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """One smooth normal cloud with the means and the covariance of the points: no groups and no clumps."""
    return rng.multivariate_normal(points.mean(axis=0), np.cov(points.T), len(points), method="cholesky")


CLOUDS = {"same columns": cloud_with_same_columns, "one normal cloud": normal_cloud}


def silhouette_without_noise(points: np.ndarray, labels: np.ndarray) -> float | None:
    """The score from the first version of the lab: it does not see how many points were thrown away."""
    kept = labels != NOISE
    if len(np.unique(labels[kept])) < 2:
        return None
    return float(silhouette_score(points[kept], labels[kept]))


def silhouette_with_noise(points: np.ndarray, labels: np.ndarray) -> float | None:
    """The same score with 0 for every point that was thrown away."""
    score = silhouette_without_noise(points, labels)
    return None if score is None else score * float((labels != NOISE).mean())
