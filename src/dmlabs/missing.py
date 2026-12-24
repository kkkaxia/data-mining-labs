"""Removes values on purpose, fills them in, and checks what is left of a known correlation."""

from __future__ import annotations

import numpy as np


def remove_at_random(values: np.ndarray, share: float, rng: np.random.Generator) -> np.ndarray:
    """Every value has the same chance to go missing."""
    gone = rng.choice(len(values), round(share * len(values)), replace=False)
    return _without(values, gone)


def remove_largest(values: np.ndarray, share: float, rng: np.random.Generator) -> np.ndarray:
    """Only the larger half can go missing, for example because nobody measured the distant houses."""
    larger = np.flatnonzero(values > np.median(values))
    gone = rng.choice(larger, min(len(larger), round(share * len(values))), replace=False)
    return _without(values, gone)


def fill_with_median(values: np.ndarray) -> np.ndarray:
    return np.where(np.isnan(values), np.nanmedian(values), values)


def fill_with_mean(values: np.ndarray) -> np.ndarray:
    return np.where(np.isnan(values), np.nanmean(values), values)


def fill_from_neighbours(values: np.ndarray, others: np.ndarray, count: int = 5) -> np.ndarray:
    """Mean of the most similar complete rows, judged by the other columns."""
    others = (others - others.mean(axis=0)) / others.std(axis=0)
    known, gone = np.flatnonzero(~np.isnan(values)), np.flatnonzero(np.isnan(values))
    distances = np.linalg.norm(others[gone, None] - others[None, known], axis=2)
    nearest = known[np.argsort(distances, axis=1)[:, :count]]
    filled = values.copy()
    filled[gone] = values[nearest].mean(axis=1)
    return filled


def correlation(first: np.ndarray, second: np.ndarray) -> float:
    """Pearson correlation of the rows where both values are known."""
    both = ~(np.isnan(first) | np.isnan(second))
    return float(np.corrcoef(first[both], second[both])[0, 1])


def _without(values: np.ndarray, gone: np.ndarray) -> np.ndarray:
    values = values.astype(float).copy()
    values[gone] = np.nan
    return values
