"""The numbers written on the last frame of docs/kmeans.gif."""

import json
import runpy
from pathlib import Path

import pytest
from PIL import Image

from dmlabs import report

ROOT = Path(__file__).parents[1]
LAB = ROOT / "labs" / "03_clustering"
SAVED = report.load(LAB)["step by step"]


@pytest.fixture(scope="module")
def animate() -> dict:
    return runpy.run_path(str(LAB / "animate.py"))


@pytest.mark.parametrize("kind", SAVED)
def test_every_step_agrees_with_the_saved_numbers(animate, kind):
    run, saved = animate["Run"](kind), SAVED[kind]
    assert [step.inertia for step in run.steps] == pytest.approx(saved["sum of squares"], rel=0.002)
    assert run.shown_at_the_end() == expected(kind)


def test_the_file_was_drawn_from_the_same_numbers():
    with Image.open(ROOT / "docs" / "kmeans.gif") as picture:
        assert json.loads(picture.info["comment"]) == {kind: expected(kind) for kind in SAVED}
        assert picture.width == 900


def expected(kind: str) -> dict:
    saved = SAVED[kind]
    return {
        "steps": len(saved["sum of squares"]),
        "sum of squares": f"{saved['sum of squares'][-1]:.1f}",
        "adjusted Rand": f"{saved['adjusted Rand'][-1]:.2f}",
        "points in the wrong group": saved["points in the wrong group"],
    }
