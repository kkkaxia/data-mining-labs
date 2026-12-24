# Lab 4, part two: association rules

Which products are bought together. Apriori is written from scratch and runs on ten receipts, on baskets with planted rules, and on a real shop.
The tests compare it with `mlxtend` on made-up baskets.

![Confidence of the rules in the first and in the second year, and the share of rules that keep a confidence of 0.5](figure.png)

## What came out

**Ten receipts.** With a support of at least 0.3 there are 12 frequent sets: 6 products, 5 pairs and 1 triple. The notebook printed all 12, but its
conclusion said 11.

**Planted rules.** 2000 made-up baskets contain two rules, for example candle -> matches, which with their reverses make 6 true ones. The search reports from 26 to 88
rules, mostly longer copies such as candle + item 10 -> matches. After leaving out every rule that has a shorter version, exactly the 6 true ones remain in all 20 shops.

**Real shop.** Rules are found in the first year of Online Retail II (19,743 invoices, support 1%, confidence 0.5) and measured again in the second.

| Confidence in the first year | rules | confidence still at least 0.5 a year later |
|---|---:|---:|
| 0.5 to 0.55 | 130 | 56% |
| 0.55 to 0.6 | 77 | 77% |
| 0.6 to 0.7 | 56 | 88% |
| 0.7 to 1 | 28 | 100% |

- Of 414 rules 293 remain without longer copies, and 2 of those contain a product that was no longer sold. Of the other 291, 209 keep a confidence of 0.5.
- The rules were chosen by support as well. Only 164 pass both thresholds in the second year, the others are bought too rarely.
- All 291 keep a lift above 1, so the products are still bought together more often than by chance. The weaker rules only fall below the threshold of confidence.
- In shuffled baskets, where every product is sold equally often but in random company, the same search finds no rule at all.
- The highest lift, 69, belongs to a pink garden trowel and a pink garden fork. The strongest rules are mostly sets of the same product in another colour or room,
  which a shop owner knows without data mining.

## Code

[`src/dmlabs/rules.py`](../../src/dmlabs/rules.py), run with `python labs/04_basket_rules/run.py`. The first run downloads the workbook (45 MB).
