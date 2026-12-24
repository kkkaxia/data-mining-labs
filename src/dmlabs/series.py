"""Autocorrelation of prices, returns and squared returns, on a series whose true values are known."""

from __future__ import annotations

import numpy as np

LAGS = [1, 5, 21, 63, 252]  # a day, a week, a month, a quarter and a year of trading days


def autocorrelation(values: np.ndarray, lag: int) -> float:
    """Correlation of a series with itself, shifted by the lag."""
    return float(np.corrcoef(values[lag:], values[:-lag])[0, 1])


def noise_band(length: int) -> float:
    """95% of the autocorrelations of pure noise are closer to zero than this."""
    return 1.96 / np.sqrt(length)


def garch_returns(days: int, rng: np.random.Generator, alpha: float, beta: float, daily: float = 0.017) -> np.ndarray:
    """Daily returns that cannot be predicted, but calm and nervous days come in runs (GARCH(1,1))."""
    warm_up = 1000
    noise = rng.standard_normal(days + warm_up)
    returns, variance = np.empty(days + warm_up), daily**2
    for day in range(days + warm_up):
        returns[day] = np.sqrt(variance) * noise[day]
        variance = daily**2 * (1 - alpha - beta) + alpha * returns[day] ** 2 + beta * variance
    return returns[warm_up:]


def garch_square_autocorrelation(alpha: float, beta: float, lag: int) -> float:
    """The exact autocorrelation of squared GARCH(1,1) returns."""
    both = alpha + beta
    return alpha * (1 - alpha * beta - beta**2) / (1 - 2 * alpha * beta - beta**2) * both ** (lag - 1)


def prices(returns: np.ndarray, start: float = 100.0) -> np.ndarray:
    return start * np.cumprod(1 + returns)
