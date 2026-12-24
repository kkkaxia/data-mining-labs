"""Lab 2, part two: autocorrelation of prices, returns and squared returns, on series with known answers.

python labs/02_autocorrelation/run.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from dmlabs import report, series
from dmlabs import style as kz

HERE = Path(__file__).parent
DAYS, SERIES = 1255, 200  # five years of trading days
ALPHA, BETA = 0.1, 0.85  # how strongly yesterday's surprise and yesterday's variance carry over


def simulate() -> dict[str, np.ndarray]:
    """Autocorrelations, one row per series and one column per lag."""
    rng = np.random.default_rng(0)
    found = {"price": [], "return": [], "squared return": []}
    for _ in range(SERIES):
        returns = series.garch_returns(DAYS, rng, ALPHA, BETA)
        for name, values in zip(found, (series.prices(returns), returns, returns**2), strict=True):
            found[name].append([series.autocorrelation(values, lag) for lag in series.LAGS])
    return {name: np.array(rows) for name, rows in found.items()}


def figure(found: dict[str, np.ndarray], exact: list[float]) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.4), sharey=True)
    fig.subplots_adjust(wspace=0.12)
    x = np.arange(len(series.LAGS))
    truth = {"price": None, "return": [0] * len(x), "squared return": exact}
    for ax, (name, rows), color in zip(axes, found.items(), kz.SERIES, strict=False):
        low, middle, high = np.quantile(rows, [0.05, 0.5, 0.95], axis=0)
        ax.axhline(0, color=kz.GRID, linewidth=1, zorder=0)
        ax.vlines(x, low, high, color=color, linewidth=7, alpha=0.3)
        ax.plot(x, middle, "o", color=color)
        if truth[name]:
            ax.plot(x, truth[name], "_", color=kz.INK, markersize=20, markeredgewidth=1.6)
        ax.set_xticks(x, series.LAGS)
        ax.set(ylim=(-0.45, 1.08), xlim=(-0.6, len(x) - 0.4), xlabel="lag, trading days")
        kz.tag(ax, name)
    axes[0].set_ylabel("autocorrelation")
    axes[0].annotate("no single true value:\nit depends on the length", (0, 0.05), color=kz.MUTED, fontsize=10)
    axes[1].annotate("true value: 0 at every lag", (0, 0.18), color=kz.MUTED, fontsize=10)
    axes[2].annotate("lines: true values", (1.2, 0.42), color=kz.MUTED, fontsize=10)
    kz.heading(
        fig,
        "Prices look predictable even when the returns are pure chance",
        f"{SERIES} simulated series of {DAYS} days. Dot: median, bar: from the 5th to the 95th percentile.",
        x=axes[0].get_position().x0,
        y=0.98,
    )
    kz.save(fig, HERE / "figure.png")


def main() -> None:
    kz.use()
    found = simulate()
    exact = [series.garch_square_autocorrelation(ALPHA, BETA, lag) for lag in series.LAGS]
    figure(found, exact)
    band = series.noise_band(DAYS)
    long = series.garch_returns(1_000_000, np.random.default_rng(1), ALPHA, BETA) ** 2
    report.save(
        HERE,
        {
            "lags": series.LAGS,
            "median": {name: np.median(rows, axis=0) for name, rows in found.items()},
            "5th percentile": {name: np.quantile(rows, 0.05, axis=0) for name, rows in found.items()},
            "95th percentile": {name: np.quantile(rows, 0.95, axis=0) for name, rows in found.items()},
            "exact for squared returns": exact,
            "one series of a million days": [series.autocorrelation(long, lag) for lag in series.LAGS],
            "band of pure noise": band,
            "returns outside the band": (np.abs(found["return"]) > band).mean(),
        },
    )


if __name__ == "__main__":
    main()
