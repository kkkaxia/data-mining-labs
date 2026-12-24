import numpy as np
import pytest
from sklearn.metrics import adjusted_rand_score

from dmlabs import clusters, synthetic


def test_adjusted_rand_by_hand():
    assert clusters.adjusted_rand([0, 0, 1, 1], [5, 5, 3, 3]) == 1  # names of the groups do not matter
    assert clusters.adjusted_rand([0, 0, 1, 1], [0, 1, 0, 1]) == pytest.approx(-0.5)


def test_adjusted_rand_agrees_with_scikit_learn():
    rng = np.random.default_rng(0)
    for _ in range(100):
        first, second = rng.integers(0, 4, 60), rng.integers(0, 3, 60)
        assert clusters.adjusted_rand(first, second) == pytest.approx(adjusted_rand_score(first, second), abs=1e-12)


def test_the_score_without_noise_does_not_see_lost_points():
    points = np.array([[0, 0], [0, 1], [9, 0], [9, 1], [50, 50], [70, 20]], float)
    labels = np.array([0, 0, 1, 1, clusters.NOISE, clusters.NOISE])
    alone = clusters.silhouette_without_noise(points[:4], labels[:4])
    assert clusters.silhouette_without_noise(points, labels) == pytest.approx(alone)
    assert clusters.silhouette_with_noise(points, labels) == pytest.approx(alone * 4 / 6)
    assert clusters.silhouette_with_noise(points, np.zeros(6, int)) is None


def test_a_cloud_without_groups_keeps_the_columns_and_the_correlation():
    rng = np.random.default_rng(0)
    first = rng.exponential(size=3000)
    points = np.column_stack([first, first + rng.exponential(size=3000)])
    cloud = clusters.cloud_without_groups(points, rng)
    np.testing.assert_array_equal(np.sort(cloud, axis=0), np.sort(points, axis=0))
    ranks = [np.corrcoef(x.argsort(axis=0).argsort(axis=0).T)[0, 1] for x in (points, cloud)]
    assert ranks[1] == pytest.approx(ranks[0], abs=0.03)


def test_separate_groups_come_out_again_and_noise_does_not():
    rng = np.random.default_rng(0)
    points, truth = synthetic.groups("round", rng, spread=0.4)
    assert clusters.adjusted_rand(truth, clusters.kmeans(points, 3).labels_) == 1
    assert clusters.stability(points, 3, rng) == 1
    assert clusters.stability(rng.uniform(size=(600, 5)), 6, rng) < 0.7


def test_an_unknown_kind_of_groups_is_refused():
    with pytest.raises(ValueError, match="square"):
        synthetic.groups("square", np.random.default_rng(0))
