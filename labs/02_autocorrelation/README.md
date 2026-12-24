# Lab 2, part two: autocorrelation

Can yesterday's price predict today's? The lab used five years of a share price. Here the series are simulated, so the true answer is known.

![Autocorrelation of prices, returns and squared returns for five lags in 200 simulated series](figure.png)

## What came out

In the simulation (GARCH(1,1)) the direction of the next day is pure chance, but calm and nervous days come in runs.

| Lag, days | price | return | squared return | exact value for squared returns |
|---:|---:|---:|---:|---:|
| 1 | 0.997 | 0.00 | 0.14 | 0.18 |
| 5 | 0.983 | 0.00 | 0.11 | 0.15 |
| 21 | 0.930 | 0.00 | 0.04 | 0.06 |
| 63 | 0.795 | 0.00 | 0.00 | 0.01 |
| 252 | 0.314 | 0.00 | -0.01 | 0.00 |

The table shows the median of 200 series, 1255 days each.

- The autocorrelation of a price says almost nothing about prediction. The share price from the notebook gave 0.997 for one day, and so does a random one.
- Squared returns do have memory: after a nervous day another one is more likely. The size of the next move can be predicted a little, its direction
  cannot.
- Five years are too short to measure this memory well. The median is below the exact value, and only a series of a million days comes close (0.17 for one
  day).
- 7.8% of the autocorrelations of returns lie outside the usual 95% band. The band assumes days of equal nervousness, so here it is a bit too narrow.

## Code

[`src/dmlabs/series.py`](../../src/dmlabs/series.py), run with `python labs/02_autocorrelation/run.py`.
