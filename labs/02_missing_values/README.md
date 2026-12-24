# Lab 2, part one: missing values

What filling the gaps does to a correlation. Values are removed from a complete table, so the right answer is known.

![Correlation of distance and price after filling the gaps, for values missing at random and for missing large values](figure.png)

## What came out

414 houses, distance to the nearest metro station and price: the correlation is -0.67. Some distances are removed and filled in again, 50 times for
each share.

| 40% of distances missing | at random | only large ones |
|---|---:|---:|
| row left out | **-0.68** | -0.53 |
| filled with the median | -0.50 | -0.29 |
| filled with the mean | -0.52 | -0.38 |
| mean of 5 similar houses | **-0.68** | **-0.67** |
| the same without coordinates | -0.65 | -0.60 |

- The median puts the same number in every gap, whatever the price is. The correlation gets weaker with every filled value.
- Leaving the row out is safe only when the gaps are random. When mostly distant houses lack the value, it fails too.
- Similar houses work so well here because the coordinates nearly determine the distance. Without them the method is still better than the median, but
  the result is off.

The notebook filled the number of bedrooms in a table of Melbourne houses with the median. Its correlation with the number of rooms fell from 0.96
to 0.83, and the heat map showed the second number. That table may not be redistributed, so only the numbers are kept, in
[`class_data.json`](../class_data.json).

## Code

[`src/dmlabs/missing.py`](../../src/dmlabs/missing.py), run with `python labs/02_missing_values/run.py`.
