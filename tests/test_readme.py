"""The main numbers in both README files are taken from the saved results."""

import json
from pathlib import Path

import pytest

from dmlabs import report

ROOT = Path(__file__).parents[1]


def quoted() -> list[str]:
    """Pieces of text with numbers, in the English notation."""
    labs = {
        folder.name: report.load(folder) for folder in (ROOT / "labs").iterdir() if (folder / "results.json").exists()
    }
    lines, gaps, waves = labs["01_transactions"], labs["02_missing_values"], labs["02_autocorrelation"]
    people, rules, loading = labs["03_customers"], labs["04_basket_rules"]["shop"], labs["07_etl"]
    houses, shoppers = json.loads((ROOT / "labs" / "class_data.json").read_text(encoding="utf-8")).values()
    best, four = people["groups"][0], people["stability"]["4"]
    everybody = sum(group["customers"] for group in people["groups"])
    dates = people["against a ranking"].values()
    money = [
        day["spent the most"]["share of later revenue"] - day["best group"]["share of later revenue"] for day in dates
    ]
    visits = [day["best group"]["came back"] - day["spent the most"]["came back"] for day in dates]
    return [
        f"{lines['lines']:,}",
        f"{lines['december 2010']['too high by'] * 100:.0f}%",
        f"{lines['problems']['in both sheets']:,}",
        f"{gaps['true']:.2f}",
        f"{gaps['at random']['median']['mean'][-1]:.2f}",
        f"{waves['median']['price'][0]:.3f}",
        f"{labs['04_pca']['found angle']:.1f}",
        f"{best['customers']}",
        f"{everybody}",
        f"{best['share of later revenue'] * 100:.0f}%",
        f"{four['customers']:.2f}",
        f"{four['clouds, mean']:.2f}",
        f"{four['clouds at least as stable']}",
        f"{min(money) * 100:.1f}",
        f"{max(money) * 100:.1f}",
        f"{min(visits) * 100:.0f}",
        f"{max(visits) * 100:.0f}",
        f"{rules['after leaving out longer versions'] - rules['with a product no longer sold']}",
        f"{rules['still at least 0.5']}",
        f"{loading['planted']['refused for the planted reason']}",
        f"{loading['shop']['runs']['second sheet']['loaded']:,}",
        f"{houses['correlation of rooms and bedrooms']:.2f}",
        f"{houses['after filling with the median']:.2f}",
        f"{shoppers['inertia of 8 groups, one start']:.1f}",
        f"{shoppers['with 50 starts']:.1f}",
        f"{shoppers['eps 0.2']['points called noise']}",
    ]


@pytest.mark.parametrize(("name", "point", "thousands"), [("README.md", ".", ","), ("README.pl.md", ",", " ")])
def test_the_readme_quotes_the_saved_numbers(name, point, thousands):
    text = (ROOT / name).read_text(encoding="utf-8")
    swap = str.maketrans({".": point, ",": thousands})
    missing = [number for number in quoted() if number.translate(swap) not in text]
    assert not missing
