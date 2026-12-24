"""Principal components from the covariance matrix."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Components:
    directions: np.ndarray  # one row per component, the widest first
    share: np.ndarray  # part of the variance along each direction
    mean: np.ndarray

    def transform(self, points: np.ndarray) -> np.ndarray:
        return (points - self.mean) @ self.directions.T


def fit(points: np.ndarray) -> Components:
    """Directions of the largest variance are the eigenvectors of the covariance matrix."""
    values, vectors = np.linalg.eigh(np.cov(points.T))
    order = np.argsort(values)[::-1]
    return Components(vectors[:, order].T, values[order] / values.sum(), points.mean(axis=0))


def angle(direction: np.ndarray) -> float:
    """Direction of a 2D vector in degrees, from 0 to 180; the sign of a component has no meaning."""
    return float(np.degrees(np.arctan2(direction[1], direction[0])) % 180)
