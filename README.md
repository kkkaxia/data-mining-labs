<a id="readme-top"></a>

<p align="right"><b>English</b> | <a href="README.pl.md">Polski</a></p>

<img src="docs/banner.png" alt="Banner with the title and a chart of shop customers, the 761 best ones marked with a box" width="100%">

[![CI](https://img.shields.io/github/actions/workflow/status/kkkaxia/data-mining-labs/ci.yml?style=for-the-badge&label=tests&color=1e2648)](https://github.com/kkkaxia/data-mining-labs/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11+-1e2648?style=for-the-badge)
![PostgreSQL 17](https://img.shields.io/badge/postgresql-17-1e2648?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/license-MIT-b5470f?style=for-the-badge)](LICENSE)

# Data mining labs

Five labs in eight parts: cleaning, clustering, principal components, basket rules and loading into a database. Real data has no answer key, so each
method first runs on data with a planted answer. Then the same code works on two years of an online shop, 1,067,371 lines.

Main result: k-means divides the customers into four stable groups, but clouds of points without any groups come out just as stable.

[Labs](#labs) | [Customers](#customers-are-the-groups-real) | [Mistakes found](#mistakes-found-while-rewriting) | [Run it](#run-it) | [Structure](#structure)

## Labs

<table>
<tr>
<td width="50%"><a href="labs/01_transactions/README.md"><img src="docs/cards/01_transactions.jpg" alt="Two bars: revenue of December 2010 with joined sheets and with every line counted once" width="100%"></a><br><b><a href="labs/01_transactions/README.md">1. Transactions</a></b><br>The days from 1 to 9 December 2010 are in both sheets of the workbook. Joined, they make that month look 50% better.</td>
<td width="50%"><a href="labs/02_missing_values/README.md"><img src="docs/cards/02_missing_values.jpg" alt="Two lines: the correlation weakens after filling with the median and stays the same after filling from similar houses" width="100%"></a><br><b><a href="labs/02_missing_values/README.md">2. Missing values</a></b><br>With 40% of values missing, the median turns a correlation of -0.67 into -0.50.</td>
</tr>
<tr>
<td><a href="labs/02_autocorrelation/README.md"><img src="docs/cards/02_autocorrelation.jpg" alt="Simulated price over five years" width="100%"></a><br><b><a href="labs/02_autocorrelation/README.md">2. Autocorrelation</a></b><br>A price that moves by pure chance still has a day-to-day autocorrelation of 0.997.</td>
<td><a href="labs/03_clustering/README.md"><img src="docs/cards/03_clustering.jpg" alt="Two moons divided wrongly by k-means and correctly by DBSCAN" width="100%"></a><br><b><a href="labs/03_clustering/README.md">3. k-means and DBSCAN</a></b><br>DBSCAN separates two moons perfectly, unless its eps is chosen by a score that ignores noise.</td>
</tr>
<tr>
<td><a href="labs/03_customers/README.md"><img src="docs/cards/03_customers.jpg" alt="Customers of the shop as points in four colours" width="100%"></a><br><b><a href="labs/03_customers/README.md">3. Groups of customers</a></b><br>761 of 4893 customers account for 68% of what they all spend in the next six months.</td>
<td><a href="labs/04_pca/README.md"><img src="docs/cards/04_pca.jpg" alt="Cloud of points with the two axes found by PCA" width="100%"></a><br><b><a href="labs/04_pca/README.md">4. Principal components</a></b><br>An axis planted at 40 degrees is found at 39.7. Turning the cloud changes the shares only after standardization.</td>
</tr>
<tr>
<td><a href="labs/04_basket_rules/README.md"><img src="docs/cards/04_basket_rules.jpg" alt="Bars: the share of rules that still hold a year later grows with their first confidence" width="100%"></a><br><b><a href="labs/04_basket_rules/README.md">4. Basket rules</a></b><br>Own Apriori. Of 291 rules found in the first year 209 still hold in the second.</td>
<td><a href="labs/07_etl/README.md"><img src="docs/cards/07_etl.jpg" alt="Two bars: the first run loads 512,103 lines, the second run adds none" width="100%"></a><br><b><a href="labs/07_etl/README.md">7. Loading into PostgreSQL</a></b><br>All 1000 damaged lines refused with the right reason. A second run adds nothing.</td>
</tr>
</table>

Labs 5, 6 and 8 are not here.

## Customers: are the groups real?

Each customer is described by three numbers: days since the last purchase, number of invoices, money spent. k-means makes four groups that are easy to
name, from regular big buyers to people who mostly came once.

<img src="labs/03_customers/figure.png" alt="Left: four groups of customers. Right: stability of the groups for two to eight groups, for customers and for clouds without groups" width="100%">

The groups come out nearly the same on random halves of the customers: the adjusted Rand index is 0.95. The same test on 20 clouds without groups, with the same
values in each column, gives a mean of 0.94, and 9 of the 20 are at least as stable as the customers. So the groups are a handy description, and their stability is
no evidence that four kinds of customers exist.

They were also compared with a plain list of customers who had spent the most. On five dates the list caught 2.5 to 3.5 points more of the later revenue, and the best group had 5 to
6 points more customers who came back. Details are on the [page of the lab](labs/03_customers/README.md), and the [notebook](notebooks/tour.ipynb) goes through it
step by step.

## Mistakes found while rewriting

| Lab | Mistake in the first version | Effect, and the data it was measured on | Now |
|---|---|---|---|
| 1 | both sheets joined as they are | 22,523 lines counted twice (Online Retail II) | the repeated days are taken once |
| 1 | dates sorted as text | a customer's history starts in 2011, before 2009 (Online Retail II) | real dates |
| 2 | gaps filled with the median before counting correlations | 0.96 became 0.83 (houses in Melbourne, class table) | four ways of filling compared with the known answer |
| 3 | one random start of k-means | sum of squares 113.7, with 50 starts 103.8 (200 shoppers, 8 groups, class table) | several starts |
| 3 | silhouette without noise | best score where 77 of 200 points are thrown away (the same table) | noise counts as 0 |
| 4 | the conclusion says 11 frequent sets | the output above it lists 12 (ten receipts) | counted by hand in a test |

The class tables are not in the repository because of their licences. [`labs/class_data.py`](labs/class_data.py) shows how their numbers were measured.

## Run it

```bash
git clone https://github.com/kkkaxia/data-mining-labs.git
cd data-mining-labs
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
python labs/03_customers/run.py
```

Every part has its own `run.py`, which writes `figure.png` and `results.json` next to itself. Labs 1, 4 (rules) and 7 download Online Retail II once (45 MB) and
check its SHA-256. Lab 7 also needs PostgreSQL: `docker compose up -d --wait` starts it on port 55432.

Tests: `pytest`. They run the labs again and compare the numbers with the saved ones. Tests on the whole Online Retail II are skipped until it is
downloaded, also in CI. Tests of the loading are skipped when PostgreSQL is not running.

## Structure

```text
labs/              one folder per part: page, script, figure, numbers
notebooks/         tour.ipynb, the customer groups step by step
src/dmlabs/
  sales.py         cleaning of transactions
  customers.py     recency, frequency, money
  clusters.py      k-means, DBSCAN, stability, adjusted Rand index
  pca.py, missing.py, series.py
  rules.py         Apriori and association rules
  etl.py, sql/     loading into PostgreSQL, checks in SQL
  synthetic.py     data with planted answers
data/              small open datasets, sources and licences
tests/             examples counted by hand, comparisons with scikit-learn and mlxtend
```

## Limitations

- The customer groups come from one shop with many wholesale buyers. The stability test can miss groups that overlap heavily.
- Repeated lines of an invoice are removed, although some may be two equal items scanned separately. They are 0.3% of the revenue.
- The checks before loading see one line at a time, so a price with a lost decimal point gets through.

## About

Coursework from Data Mining at Lublin University of Technology, autumn 2026. The first notebooks of labs 1 to 4 are in the
[history](https://github.com/kkkaxia/data-mining-labs/commits/main), the code was rewritten in December 2026. The loading part (lab 7) was written then from the
start. Datasets and their licences are listed in [`data/README.md`](data/README.md).

Contact: [mail@kkkaxia.com](mailto:mail@kkkaxia.com), [LinkedIn](https://www.linkedin.com/in/kateryna-zinchuk-951a0134a)

<p align="right">(<a href="#readme-top">back to top</a>)</p>
