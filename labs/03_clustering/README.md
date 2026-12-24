# Lab 3, part one: k-means and DBSCAN

Two clustering methods on points whose groups are known, and two ways to choose their settings badly.

![k-means and DBSCAN on round groups, two moons and groups of different density](figure.png)

## What came out

The adjusted Rand index compares the found groups with the true ones: 1 is a perfect match, 0 is chance. Means of 20 sets of points.

| Shape | k-means | DBSCAN, best eps | eps by silhouette, noise ignored | eps by silhouette, noise counts as 0 |
|---|---:|---:|---:|---:|
| round | **1.00** | 0.99 | 0.62 | 0.99 |
| two moons | 0.49 | **1.00** | 0.01 | 0.81 |
| different density | 0.44 | **0.92** | 0.52 | 0.56 |

- k-means cuts the moons in half, because it only looks at the distance to a centre.
- For different densities DBSCAN finds the two dense groups and calls most of the wide one noise. The index treats noise as one more group, which is why the score is
  still 0.92.
- "Best eps" is chosen with the true groups known, which is impossible on real data. The last two columns choose it without them.
- The notebook left the noise out of the silhouette. Such a score likes a small eps, which keeps a few dense spots and throws the rest away: on
  the moons 88% of the points were called noise.
- Counting noise as 0 helps, but does not fix everything. On the moons 5 sets of 20 still go wrong, and for different densities no single eps is good.

On the table from the class (200 shoppers) the old score was best at eps 0.20, where 77 points are noise. With noise counted as 0 it prefers 0.35, the value that the notebook
used in the end.

## Step by step

![k-means on round groups and on two moons, step by step](../../docs/kmeans.gif)

The animation shows the first of the 20 sets. On the moons the sum of squares falls from 618.5 to 328.3 and k-means stops, but 55 of 400 points are in a wrong group and
the index is 0.52. On the round groups 1 of 600 points is wrong and the index is 0.99. The sum only measures
how close the points are to their centres, so it cannot show that the groups are wrong.

k-means tries ten random starts and keeps the best. The animation shows the start with the most steps. All ten end in the same groups, for both shapes.
`python labs/03_clustering/animate.py` draws it again.

## One random start is not enough

k-means starts from random centres and can stop in a poor solution. On 25 separate groups one start finds all of them in 84.5% of runs, two starts
in 96%, five in all 200. In the notebook k-means ran with one start: for 8 groups of shoppers the sum of squared distances was 113.7, while 50 starts give 103.8.

## Code

[`src/dmlabs/clusters.py`](../../src/dmlabs/clusters.py), run with `python labs/03_clustering/run.py`. The numbers from the class table are in
[`class_data.json`](../class_data.json).
