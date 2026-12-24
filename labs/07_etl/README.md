# Lab 7: loading dirty data into PostgreSQL

A text export goes into a landing table, is checked in SQL, and either reaches the shop tables or a table of refused lines with the reason.

![Loaded, known and refused lines in three runs, and the reasons for refusing](figure.png)

## What came out

**Export with an answer key.** Five made-up exports have 30,036 lines, 1000 of them damaged in eight ways. Exactly these 1000 are refused, each for the
planted reason. The other 29,036 are loaded, although half of them are written in another way: decimal comma, date with dots, spaces, small letters.
This shows that the rules work as intended. It does not say how many errors a real file has.

**Online Retail II.** The two sheets are sent as two files, then the second one again.

| Run | read | loaded | already known | refused |
|---|---:|---:|---:|---:|
| first sheet | 525,461 | 514,911 | 0 | 10,550 |
| second sheet | 541,910 | 512,103 | 22,025 | 7,782 |
| second sheet again | 541,910 | 0 | 534,128 | 7,782 |

- The days that are in both sheets are recognised, although the lines of an invoice come in a different order in the second one.
- Revenue counted by the database, 18,925,714.33 pounds, equals the one from [lab 1](../01_transactions/README.md), which pandas counted in another way.
- **What the checks do not see.** In another export 25 prices lost their decimal point, 2.55 became 255. All 25 were loaded, because each line looks correct on
  its own. Finding them needs a comparison with earlier prices of the product.

## Rules

- Every column lands as text, so no line is lost before it is checked. A refused line keeps all its reasons and the original text.
- One file is one transaction. If anything fails, the database stays as it was.
- A line of a stored invoice with other values is refused instead of silently replaced.
- When a repaired file is sent again, only the repaired lines are added.

## Code

[`check.sql`](../../src/dmlabs/sql/check.sql), [`load.sql`](../../src/dmlabs/sql/load.sql), [`schema.sql`](../../src/dmlabs/sql/schema.sql) and
[`etl.py`](../../src/dmlabs/etl.py). Run with:

```bash
docker compose up -d --wait
python labs/07_etl/run.py
docker compose down -v
```

The script drops and creates the schemas `staging` and `shop` in the database from `compose.yaml`. To use another database, set `DMLABS_DSN`.
