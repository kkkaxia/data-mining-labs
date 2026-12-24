import numpy as np
import pytest
from sklearn.decomposition import PCA

from dmlabs import pca, synthetic
from dmlabs.clusters import standardize


def test_agrees_with_scikit_learn():
    points = np.random.default_rng(0).normal(size=(200, 4)) @ np.diag([4, 2, 1, 0.5])
    ours, theirs = pca.fit(points), PCA().fit(points)
    np.testing.assert_allclose(ours.share, theirs.explained_variance_ratio_)
    np.testing.assert_allclose(np.abs(ours.directions), np.abs(theirs.components_), atol=1e-9)


def test_new_coordinates_are_not_correlated():
    points = synthetic.ellipse(np.random.default_rng(0), 30)
    moved = pca.fit(points).transform(points)
    assert moved.mean(axis=0) == pytest.approx([0, 0], abs=1e-12)
    assert np.cov(moved.T)[0, 1] == pytest.approx(0, abs=1e-12)


def test_direction_has_no_sign():
    assert pca.angle(np.array([1, 1])) == pytest.approx(45)
    assert pca.angle(np.array([-1, -1])) == pytest.approx(45)


@pytest.mark.parametrize("degrees", [0, 20, 45, 70])
def test_after_standardization_the_share_follows_from_the_correlation(degrees):
    points = synthetic.ellipse(np.random.default_rng(1), degrees)
    correlation = np.corrcoef(points.T)[0, 1]
    assert pca.fit(standardize(points)).share[0] == pytest.approx((1 + abs(correlation)) / 2)
