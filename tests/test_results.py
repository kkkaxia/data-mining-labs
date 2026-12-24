"""The numbers in results.json, and therefore on the lab pages, must follow from the code."""

import runpy
from pathlib import Path

import pytest

from dmlabs import report

LABS = Path(__file__).parents[1] / "labs"
SMALL = ["02_missing_values", "02_autocorrelation", "03_clustering", "03_customers", "04_pca"]
WHOLE = ["01_transactions", "04_basket_rules"]  # need the downloaded workbook


@pytest.mark.parametrize("lab", [*SMALL, *(pytest.param(lab, marks=pytest.mark.retail) for lab in WHOLE)])
def test_running_a_lab_again_gives_the_saved_numbers(lab, tmp_path):
    compare_with_saved(lab, tmp_path)


@pytest.mark.retail
def test_running_the_etl_lab_again_gives_the_saved_numbers(database, tmp_path):
    compare_with_saved("07_etl", tmp_path)


def compare_with_saved(lab: str, folder: Path) -> None:
    copy = folder / "run.py"
    copy.write_text((LABS / lab / "run.py").read_text(encoding="utf-8"), encoding="utf-8")
    runpy.run_path(str(copy), run_name="__main__")
    assert (folder / "figure.png").stat().st_size > 10_000
    assert differences(report.load(LABS / lab), report.load(folder)) == {}


def differences(saved: dict, found: dict) -> dict:
    """Counts and texts must be equal, shares and other decimals may differ by 0.002 or by 0.2%."""
    saved, found = flat(saved), flat(found)
    assert saved.keys() == found.keys()
    return {name: (saved[name], found[name]) for name in saved if not close(saved[name], found[name])}


def close(saved, found) -> bool:
    if isinstance(saved, float) and isinstance(found, float):
        return found == pytest.approx(saved, rel=0.002, abs=0.002)
    return type(saved) is type(found) and saved == found


def flat(value, name="") -> dict:
    if isinstance(value, dict):
        return {k: v for key, item in value.items() for k, v in flat(item, f"{name}/{key}").items()}
    if isinstance(value, list):
        return {k: v for i, item in enumerate(value) for k, v in flat(item, f"{name}/{i}").items()}
    return {name: value}


@pytest.mark.parametrize("lab", [*SMALL, *WHOLE, "07_etl"])
def test_the_comparison_notices_a_changed_number(lab):
    saved = report.load(LABS / lab)
    for name, value in flat(saved).items():
        if isinstance(value, bool | str):
            continue
        changed = value + 1 if isinstance(value, int) else value * 1.01 + 0.01
        assert not close(value, changed), name
