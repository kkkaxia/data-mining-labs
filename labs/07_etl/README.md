# Lab 7: loading dirty data into PostgreSQL

A text export goes into a landing table, is checked in SQL, and either reaches the shop tables or a table of refused lines with the reason.

![Loaded, known and refused lines in three runs, and the reasons for refusing](figure.png)

## What came out

**Export with an answer key.** Five made-up exports have 30,036 lines, 1125 of them damaged in nine ways. Exactly these 1125 are refused, each for the
planted reason. The other 28,911 are loaded, although half of them are written in another way: decimal comma, date with dots, spaces, small letters.
This shows that the rules work for the kinds of damage they were written for. It does not say how many errors a real file has.

**Online Retail II.** The two sheets are sent as two files, then the second one again.

| Run | read | loaded | already known | refused |
|---|---:|---:|---:|---:|
| first sheet | 525,461 | 514,911 | 0 | 10,550 |
| second sheet | 541,910 | 512,103 | 22,025 | 7,782 |
| second sheet again | 541,910 | 0 | 534,128 | 7,782 |

- The days that are in both sheets are recognised, although the lines of an invoice come in a different order in the second one.
- Revenue counted by the database, 18,925,714.33 pounds, equals the one from [lab 1](../01_transactions/README.md), which pandas counted in another way.

**What the checks do not see.** In five more exports 25 lines were damaged so that each still looks correct on its own. None of them was refused:

| Damage | refused, of 25 |
|---|---:|
| lost decimal point, 2.55 as 255 | 0 |
| comma for thousands, 1,234 read as 1.234 | 0 |
| year 2999 | 0 |
| day and month swapped | 0 |
| code of a product that does not exist | 0 |

Finding these needs a list of products, earlier prices, or a range of dates that the file should cover.

## Rules

- Every column lands as text, so no line is lost before it is checked. A refused line keeps all its reasons and the original text.
- A value that cannot be read is a reason to refuse the line. It is never replaced with an empty one, also in columns that may be empty, such as the customer number.
- One file is one transaction. If anything fails, the database stays as it was.
- The same line sent again, in any order, is known. The customer and the country are compared too.
- A stored invoice may get a product that it did not have.
- Other values for a product that the stored invoice already has are refused as a change, wherever the line stands in the file. If the unchanged line is in the same
  file and only the customer or the country differs, the reason is "repeats an earlier line".
- One exception makes repairs possible. When a file is sent again under the same name, it may bring as many more lines of a product as were refused from it before, if all stored lines of
  this product are still there.
- The description belongs to the product, not to the line. The first file that has one decides, later ones do not change it.

## Code

[`check.sql`](../../src/dmlabs/sql/check.sql), [`load.sql`](../../src/dmlabs/sql/load.sql), [`schema.sql`](../../src/dmlabs/sql/schema.sql) and
[`etl.py`](../../src/dmlabs/etl.py). Run with:

```bash
docker compose up -d --wait
python labs/07_etl/run.py
docker compose down -v
```

The script drops and creates the schemas `staging` and `shop` in the database from `compose.yaml`. To use another database, set `DMLABS_DSN`.
