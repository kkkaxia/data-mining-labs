# Lab 1: shop transactions

Loading two years of an online shop, finding returns and the history of one customer. The new version also asks which lines should not be
in the table at all.

![Revenue per day in December 2010, the first days counted twice, and the number of lines removed by each step](figure.png)

## What came out

Online Retail II is one workbook with two sheets. Both contain the days from 1 to 9 December 2010, line for line, so joining the sheets counts
22,523 lines twice. December 2010 then shows 1.13 million pounds instead of 0.75 million, which is 50% too much.

| Step | Lines removed | Revenue left, pounds |
|---|---:|---:|
| both sheets joined | | 19,287,251 |
| days that are in both sheets | 22,523 | 18,909,762 |
| repeated lines of one invoice | 11,814 | 18,854,982 |
| price of zero or below | 6,019 | 19,013,658 |
| minus without a return, or a return without minus | 1 | 19,013,284 |
| postage, fees and corrections | 5,888 | 18,925,714 |

- The third step raises the revenue, because the five negative prices are write-offs of bad debt.
- 3,458 lines have a sign that does not match the invoice type. All but one also have a price of zero, so an earlier step removes them.
- A repeated line may be a mistake of the till or two equal items scanned separately. The data does not say which. All of them together are 0.3% of
  the revenue.
- 1,532 of 17,586 returned lines have no earlier purchase of that product by that customer. The first return in the file is one of them.
  It is from 1 December 2009, the day the data starts, so the purchase was probably earlier. The file cannot confirm it.
- Lines without a customer number bring 13% of sales. They stay in the revenue, but cannot be used in the [customer groups](../03_customers/README.md).

In the first version the dates were text, so sorting put January 2010 first and September 2011 last. Here they are dates from the start.

The cleaning is checked on 20 made-up shops with planted problems. In all of them the counts and the remaining revenue are exact.

## Code

[`src/dmlabs/sales.py`](../../src/dmlabs/sales.py), run with `python labs/01_transactions/run.py`. The first run downloads the workbook (45 MB).
