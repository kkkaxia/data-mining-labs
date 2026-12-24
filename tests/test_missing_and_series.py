import numpy as np
import pytest

from dmlabs import data, missing, series

GAPS = np.array([1.0, np.nan, 3.0, 8.0])


def test_filling_by_hand():
    assert missing.fill_with_median(GAPS).tolist() == [1, 3, 3, 8]
    assert missing.fill_with_mean(GAPS).tolist() == [1, 4, 3, 8]
    similar = np.array([[0.0], [2.9], [3.0], [2.8]])  # the last two rows are closest to the gap
    assert missing.fill_from_neighbours(GAPS, similar, count=2).tolist() == [1, 5.5, 3, 8]


def test_the_right_number_of_values_disappears():
    values, rng = np.arange(100.0), np.random.default_rng(0)
    assert np.isnan(missing.remove_at_random(values, 0.3, rng)).sum() == 30
    left = missing.remove_largest(values, 0.3, rng)
    assert np.isnan(left).sum() == 30
    assert not np.isnan(left[:50]).any()


def test_correlation_leaves_out_unknown_pairs():
    assert missing.correlation(GAPS, np.array([2.0, 99.0, 6.0, 16.0])) == pytest.approx(1)


def test_houses_are_complete():
    houses = data.houses()
    assert houses.shape == (414, 7)
    assert not houses.isna().any().any()


def test_autocorrelation_by_hand():
    assert series.autocorrelation(np.array([1.0, 2, 3, 4, 5]), 1) == pytest.approx(1)
    assert series.autocorrelation(np.array([1.0, -1, 1, -1, 1]), 1) == pytest.approx(-1)


def test_prices_are_compounded():
    assert series.prices(np.array([0.1, -0.5])) == pytest.approx([110, 55])


def test_a_long_series_agrees_with_the_exact_formula():
    returns = series.garch_returns(300_000, np.random.default_rng(1), 0.1, 0.8)
    for lag in (1, 5, 21):
        exact = series.garch_square_autocorrelation(0.1, 0.8, lag)
        assert series.autocorrelation(returns**2, lag) == pytest.approx(exact, abs=0.02)
        assert series.autocorrelation(returns, lag) == pytest.approx(0, abs=0.01)
