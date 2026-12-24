# Lab 3, part two: groups of customers

Customers of Online Retail II described by recency, frequency and money (RFM), and three questions: which groups come out, are they really there, and are they
useful?

![Four groups of customers and their stability compared with clouds without groups](figure.png)

## Four groups

What the shop knew on 1 June 2011 about 4893 customers, and what they did in the next six months. k-means works on logarithms, brought to the same spread.

| Customers | days since the last purchase | invoices | spent, pounds | came back | share of later revenue |
|---:|---:|---:|---:|---:|---:|
| 761 | 19 | 13 | 4854 | 93% | 68% |
| 1424 | 174 | 4 | 1358 | 58% | 18% |
| 718 | 22 | 3 | 715 | 67% | 8% |
| 1990 | 238.5 | 1 | 283 | 27% | 6% |

The three columns after the size are medians. Later revenue is what these 4893 customers bought, without returns, purchases of new customers and lines
without a customer number.

## Are they really there?

Groups found on random halves of the customers were compared with the groups found on everybody. For four groups the adjusted Rand index is 0.95, which looks like
strong evidence. Then the same was done on 20 clouds that have the same values in every column and the same correlations, but no groups.

| Number of groups | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| customers | 0.97 | 0.92 | 0.95 | 0.87 | 0.89 | 0.71 | 0.80 |
| clouds, mean | 0.97 | 0.94 | 0.94 | 0.89 | 0.89 | 0.82 | 0.77 |
| clouds at least as stable, of 20 | 7 | 14 | 9 | 17 | 11 | 20 | 8 |

For every number of groups at least 7 of the 20 clouds are as stable as the customers, so any advantage is within noise. This does not prove that there are no groups. On planted
groups the same test beat every cloud in 10 of 10 sets when the groups were clear, but only in 6 and 7 of 10 when they overlapped heavily.

## Are they useful?

The best group against equally many customers who had simply spent the most:

| Known on | group: later revenue | ranking: later revenue | group: came back | ranking: came back |
|---|---:|---:|---:|---:|
| 2010-06-01 | 53.6% | **56.1%** | **96.8%** | 91.1% |
| 2010-09-01 | 57.8% | **60.9%** | **94.3%** | 88.7% |
| 2010-12-01 | 65.4% | **68.8%** | **90.8%** | 84.5% |
| 2011-03-01 | 65.4% | **68.9%** | **90.8%** | 85.7% |
| 2011-06-01 | 67.6% | **70.4%** | **92.6%** | 86.6% |

The ranking catches 2.5 to 3.5 points more revenue on every date. The group has 5 to 6 points more customers who come back, because it also looks at how recently
and how often they bought. The dates share customers and partly the same months, so these are not five independent trials.

## Code

[`src/dmlabs/customers.py`](../../src/dmlabs/customers.py) and [`src/dmlabs/clusters.py`](../../src/dmlabs/clusters.py), run with
`python labs/03_customers/run.py`. The same steps with comments are in the [notebook](../../notebooks/tour.ipynb).
