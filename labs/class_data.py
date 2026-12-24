"""Measures three mistakes of the first notebooks on the tables they were made with.

python labs/class_data.py melbourne.csv Mall_Customers.csv

The tables come from Kaggle and may not be copied here, so only the numbers are saved, in class_data.json.
"""

import json
import sys
from pathlib import Path

import pandas as pd

from dmlabs import clusters, missing

OUT = Path(__file__).with_suffix(".json")
REQUIRED = ["Price", "Distance", "Postcode", "CouncilArea", "Propertycount"]  # rows without them were dropped


def filled_with_median(houses: pd.DataFrame) -> dict[str, float]:
    houses = houses.dropna(subset=REQUIRED)
    rooms, bedrooms = houses["Rooms"].to_numpy(float), houses["Bedroom"].to_numpy(float)
    return {
        "missing bedrooms": float(houses["Bedroom"].isna().mean()),
        "correlation of rooms and bedrooms": missing.correlation(rooms, bedrooms),
        "after filling with the median": missing.correlation(rooms, missing.fill_with_median(bedrooms)),
    }


def shoppers(table: pd.DataFrame) -> dict[str, float]:
    three = clusters.standardize(table[["Age", "Annual Income (k$)", "Spending Score (1-100)"]].to_numpy(float))
    two, found = three[:, 1:], {}
    for eps in (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5):  # from 0.55 on there is one group
        labels = clusters.dbscan(two, eps)
        found[f"eps {eps}"] = {
            "points called noise": int((labels == clusters.NOISE).sum()),
            "score without noise": clusters.silhouette_without_noise(two, labels),
            "score with noise": clusters.silhouette_with_noise(two, labels),
        }
    one, fifty = (clusters.kmeans(three, 8, starts, seed=42).inertia_ for starts in (1, 50))
    return {"points": len(table), "inertia of 8 groups, one start": one, "with 50 starts": fifty, **found}


def main() -> None:
    houses, customers = (pd.read_csv(path, low_memory=False) for path in sys.argv[1:3])
    results = {"houses in Melbourne": filled_with_median(houses), "shopping centre": shoppers(customers)}
    text = json.dumps(results, indent=2)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
