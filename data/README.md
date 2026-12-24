# Data

| File | What it is | Source and licence |
|---|---|---|
| `online_retail_sample.csv` | 3000 lines of 40 customers and 40 invoices without a customer, with the number of the sheet | subset of [Online Retail II](https://doi.org/10.24432/C5CG6D), Daqing Chen, UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `customers.csv` | recency, frequency, money and later purchases of every customer on five dates | calculated from the same dataset, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `real_estate.csv` | prices of 414 houses in New Taipei with six features | [Real Estate Valuation](https://doi.org/10.24432/C5J30W), I-Cheng Yeh, UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), columns renamed, row number removed |

[`prepare.py`](prepare.py) makes all three files from the originals.

The whole Online Retail II (45 MB) is not stored here. Labs 1, 4 (rules) and 7 download it once into `~/.cache/dmlabs` and check its SHA-256.

The tables used in class are not in the repository: house sales in Melbourne and customers of a shopping centre come from Kaggle without a licence that allows it,
share prices came from Yahoo Finance. The labs use the open datasets above, or simulated series, instead. Three numbers measured on the class tables are in
[`labs/class_data.json`](../labs/class_data.json).
