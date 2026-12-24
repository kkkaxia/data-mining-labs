# Lab 3, part two: groups of customers

Customers of Online Retail II described by recency, frequency and money (RFM), and three questions: which groups come out, are they really there, and are they
useful?

![Four groups of customers, and the stability of two to eight groups compared with two kinds of clouds](figure.png)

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

Four groups were chosen because they are easy to describe. By stability alone two groups would be better, 0.97 against 0.95.

## Are they really there?

Groups found on random halves of the customers were compared with the groups found on everybody. For four groups the adjusted Rand index is 0.95, which looks like
strong evidence. Then the same was done on two kinds of clouds, 40 of each:

- **The same values in each column, the same correlation.** The columns are combined anew, but clumps in a single column stay. 31% of the customers have exactly
  one invoice, and so have 31% of the points of such a cloud.
- **One normal cloud.** Smooth, with the same means and covariance.

| Number of groups, 1 June 2011 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| customers | 0.97 | 0.91 | 0.95 | 0.87 | 0.89 | 0.69 | 0.80 |
| same columns, mean | 0.97 | 0.94 | 0.94 | 0.89 | 0.90 | 0.83 | 0.78 |
| at least as stable, of 40 | 17 | 37 | 20 | 32 | 26 | 40 | 23 |
| one normal cloud, mean | 0.97 | 0.93 | 0.88 | 0.74 | 0.79 | 0.74 | 0.73 |
| at least as stable, of 40 | 16 | 37 | 0 | 6 | 9 | 28 | 5 |

Four groups beat every normal cloud, so the customers are not one smooth cloud. They do not beat clouds with the same columns. On this date the distribution of
the single columns is enough to explain the stability, and no special combination of the three numbers is needed.

| Four groups on | customers | same columns, mean | at least as stable, of 40 | normal cloud, mean | at least as stable, of 40 |
|---|---:|---:|---:|---:|---:|
| 2010-06-01 | 0.88 | 0.89 | 28 | 0.87 | 17 |
| 2010-09-01 | 0.94 | 0.92 | 7 | 0.86 | 1 |
| 2010-12-01 | 0.93 | 0.91 | 7 | 0.89 | 6 |
| 2011-03-01 | 0.95 | 0.88 | 2 | 0.89 | 1 |
| 2011-06-01 | 0.95 | 0.94 | 20 | 0.88 | 0 |

The answer changes with the date. On 1 March 2011 the customers beat nearly all clouds of both kinds, on 1 June 2010 neither. A result that depends so much on the date and on the kind of
cloud is no proof that four kinds of customers exist, and no proof that they do not.

The test was also tried on three planted groups, 10 sets of points and 10 clouds of each kind for every set:

| Spread of the groups (centres 4 apart) | sets that beat every cloud with the same columns | sets that beat every normal cloud |
|---:|---:|---:|
| 0.6 | 10 | 10 |
| 1.0 | 10 | 10 |
| 2.0 | 8 | 9 |
| 2.5 | 5 | 6 |

Clear groups were always noticed, groups that overlap heavily were often missed. The cloud with the same columns is also not free of groups: with a spread of 0.6 the silhouette of
three groups is 0.72 for the planted ones, 0.48 for this cloud and 0.33 for a normal one.

## Are they useful?

The best group against equally many customers who had simply spent the most, or bought most often. First the share of later revenue:

| Known on | group | spent the most | bought most often |
|---|---:|---:|---:|
| 2010-06-01 | 53.6% | **56.1%** | 52.7% |
| 2010-09-01 | 57.8% | **60.9%** | 54.7% |
| 2010-12-01 | 65.4% | **68.8%** | 61.3% |
| 2011-03-01 | 65.4% | **68.9%** | 60.1% |
| 2011-06-01 | 67.6% | **70.4%** | 65.1% |

And the share of these customers who came back:

| Known on | group | spent the most | bought most often |
|---|---:|---:|---:|
| 2010-06-01 | **96.8%** | 91.1% | 95.3% |
| 2010-09-01 | **94.3%** | 88.7% | 93.4% |
| 2010-12-01 | **90.8%** | 84.5% | 88.2% |
| 2011-03-01 | **90.8%** | 85.7% | 87.0% |
| 2011-06-01 | **92.6%** | 86.6% | 89.8% |

The ranking by money catches 2.5 to 3.5 points more revenue than the group on every date. The group has 5 to 6 points more customers who come back. The dates share customers and partly
the same months, so these are not five independent trials.

## Code

[`src/dmlabs/customers.py`](../../src/dmlabs/customers.py) and [`src/dmlabs/clusters.py`](../../src/dmlabs/clusters.py), run with
`python labs/03_customers/run.py`. The same steps with comments are in the [notebook](../../notebooks/tour.ipynb).
