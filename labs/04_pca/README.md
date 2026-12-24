# Lab 4, part one: principal components

A cloud of points spread over an ellipse and turned by 40 degrees. PCA should find the angle and the share of variance along each axis.

![The cloud with both axes, the share of the first component after turning, and the error of the angle](figure.png)

## What came out

- With 1000 points the angle is found as 39.7 degrees. The first axis has 93.9% of the variance, the exact value for this ellipse is 94.1%.
- The question from the class was whether turning the cloud changes the shares. The answer "no" is right for data as measured. After standardization it
  is wrong: the same cloud gives 50.8% at 0 degrees and 93.9% at 45 degrees, because standardization stretches the short axis.
- The rounder the cloud, the harder it is to find its axis. Median error of the angle in 300 clouds:

| Shorter half-axis (longer: 1) | 30 points | 100 points | 1000 points |
|---:|---:|---:|---:|
| 0.25 | 1.8° | 0.8° | 0.3° |
| 0.5 | 4.5° | 2.1° | 0.7° |
| 0.8 | 14.8° | 7.5° | 2.2° |
| 0.95 | 36.3° | 27.6° | 9.9° |

An angle guessed at random would be off by 45 degrees in the median, so 30 points of a nearly round cloud tell very little.

## Code

[`src/dmlabs/pca.py`](../../src/dmlabs/pca.py), run with `python labs/04_pca/run.py`. The components are eigenvectors of the covariance matrix, a test
compares them with scikit-learn.
