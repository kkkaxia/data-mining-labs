# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [SemVer](https://semver.org/).

## [1.0.1] - 2026-12-24

### Added

- `docs/kmeans.gif`: k-means step by step on round groups and on two moons, in both READMEs and on the page of lab 3.
  `python labs/03_clustering/animate.py` draws it again.
- The sum of squares and the adjusted Rand index of every step in `results.json` of lab 3. Tests compare them with the animation and its last step with scikit-learn.

### Fixed

- The READMEs create the environment with `python3`. macOS has no `python` command before the environment is active.

## [1.0.0] - 2026-12-24

### Changed

- Four notebooks became one package, `dmlabs`, with a script, a page and saved numbers for every part.
- Every method is first checked on data with a planted answer: groups, axes, rules, a correlation, damaged lines.
- Class tables without an open licence are replaced: customers of Online Retail II instead of the shopping centre, houses in New Taipei instead of
  Melbourne, simulated series instead of share prices.

### Fixed

- Lab 1: the days from 1 to 9 December 2010 are in both sheets of Online Retail II and were counted twice, 22,523 lines. Revenue of December 2010 goes from
  1,126,445 to 748,957 pounds.
- Lab 1: dates were sorted as text, which put 2011 before 2009.
- Lab 2: gaps were filled with the median before counting correlations. On the Melbourne table 0.96 became 0.83.
- Lab 3: k-means ran with one random start. On the shopping centre table 8 groups had a sum of squares of 113.7, 50 starts give 103.8.
- Lab 3: the silhouette left out noise, so it was best at eps 0.20 with 77 of 200 points thrown away. With noise counted as 0 it is best at 0.35.
- Lab 4: the conclusion named 11 frequent sets, there are 12.

### Added

- Groups of customers by recency, frequency and money, compared on five dates with two kinds of clouds and with plain rankings.
- Basket rules from one year checked in the next one.
- Lab 7: loading into PostgreSQL with a reason for every refused line.
- A notebook, tests, and README in English and Polish.

## [0.1.0] - 2026-11-13

- Notebooks of labs 1 to 4 from the course.
