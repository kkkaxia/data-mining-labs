"""Draws docs/kmeans.gif: k-means step by step on round groups and on two moons.

python labs/03_clustering/animate.py
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from dmlabs import clusters, synthetic
from dmlabs import style as kz

OUT = Path(__file__).parents[2] / "docs" / "kmeans.gif"
KINDS = {"round": "round groups", "two moons": "two moons"}
WIDTH, HEIGHT, DPI = 900, 490, 100
FIRST, START, JOIN, MOVE, LAST = 1000, 900, 700, 500, 2800  # how long frames stay, in milliseconds


class Run:
    """The start with the most steps, one of the ten that k-means tries on the first set of points."""

    def __init__(self, kind: str) -> None:
        points, self.truth = synthetic.groups(kind, np.random.default_rng(0))
        self.name, self.points = KINDS[kind], clusters.standardize(points)
        self.steps = max(clusters.kmeans_runs(self.points, self.truth.max() + 1), key=len)
        self.wrong = clusters.in_wrong_group(self.truth, self.steps[-1].labels)
        self.score = clusters.adjusted_rand(self.truth, self.steps[-1].labels)

    def shown_at_the_end(self) -> dict:
        """The numbers on the last frame, also saved as a comment in the file."""
        return {
            "steps": len(self.steps),
            "sum of squares": f"{self.steps[-1].inertia:.1f}",
            "adjusted Rand": f"{self.score:.2f}",
            "points in the wrong group": int(self.wrong.sum()),
        }


def _points(ax, run: Run, number: int, moving: bool) -> None:
    """Points and centres. Step 0 shows the random start, before any point has a group."""
    step = run.steps[max(number, 1) - 1]
    colors = np.array(kz.SERIES[:3])[step.labels] if number else kz.QUIET
    ax.scatter(*run.points.T, s=11, c=colors, linewidths=0)
    if number == len(run.steps):
        ax.scatter(*run.points[run.wrong].T, s=34, facecolors="none", edgecolors=kz.INK, linewidths=1.1)
    centers = step.centers
    if moving and number < len(run.steps):
        centers = run.steps[number].centers
        for old, new in zip(step.centers, centers, strict=True):
            ax.plot(*zip(old, new, strict=True), color=kz.INK, linewidth=2.2, zorder=3)
            ax.plot(*old, "o", color=kz.PAPER, markeredgecolor=kz.INK, markersize=7, zorder=4)
    for center, color in zip(centers, kz.SERIES, strict=False):
        ax.plot(*center, "o", color=color, markeredgecolor=kz.INK, markeredgewidth=2.6, markersize=16, zorder=5)
    ax.set(xlim=(-3.64, 3.64), ylim=(-2.45, 2.45), aspect="equal")
    kz.frame(ax)
    kz.tag(ax, run.name)


def _numbers(fig, left: float, run: Run, number: int, bars: int) -> None:
    """Step, sum of squares and a bar for the sum of every step so far."""
    done = number >= len(run.steps)
    fig.text(left, 0.155, f"step {number}" if number else "start", fontsize=17, fontweight="semibold")
    if number:
        fig.text(left + 0.1, 0.155, f"sum of squares {run.steps[number - 1].inertia:.1f}", fontsize=13)
    if done:
        text = f"stopped: {run.wrong.sum()} of {len(run.wrong)} points in a wrong group"
        fig.text(left, 0.095, text, fontsize=11, color=kz.MUTED)
        fig.text(left, 0.035, f"adjusted Rand index {run.score:.2f}, 1 is perfect", fontsize=12, fontweight="semibold",
                 color=kz.INK if run.score > 0.9 else kz.ACCENT)  # fmt: skip
    ax = fig.add_axes((left + 0.35, 0.04, 0.115, 0.155))
    ax.bar(range(number), [step.inertia for step in run.steps[:number]], width=0.72, color=kz.INK)
    ax.set(xlim=(-0.6, bars - 0.4), ylim=(0, max(step.inertia for step in run.steps)))
    ax.set_axis_off()


def frame(runs: list[Run], number: int, moving: bool = False) -> Image.Image:
    """Both sets of points at the same step. A run that has stopped stays at its last step."""
    fig = plt.figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI)
    fig.text(0.02, 0.925, "k-means always stops, but the answer can still be wrong", fontsize=17, fontweight="semibold")
    fig.text(0.02, 0.873, "Points join the nearest centre, then every centre moves to the mean of its points. "
             "Rings mark points that end in a wrong group.", fontsize=11, color=kz.MUTED)  # fmt: skip
    for left, run in zip((0.02, 0.515), runs, strict=True):
        own = min(number, len(run.steps))
        _points(fig.add_axes((left, 0.235, 0.465, 0.575)), run, own, moving)
        _numbers(fig, left, run, own, max(len(other.steps) for other in runs))
    fig.canvas.draw()
    picture = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return picture


def draw(path: Path = OUT) -> list[int]:
    """Save the animation and return how long its frames stay, in milliseconds."""
    runs = [Run(kind) for kind in KINDS]
    last = max(len(run.steps) for run in runs)
    end = frame(runs, last)
    start = frame(runs, 0)
    shown = [(end, FIRST), (start, START)]  # some readers show only the first frame, so it has the result
    for number in range(1, last):
        shown += [(frame(runs, number), JOIN), (frame(runs, number, moving=True), MOVE)]
    shown.append((end, LAST))
    colors = Image.new("RGB", (WIDTH, 2 * HEIGHT))
    colors.paste(start, (0, 0))
    colors.paste(end, (0, HEIGHT))
    palette = colors.quantize(128, dither=Image.Dither.NONE)
    frames = [picture.quantize(palette=palette, dither=Image.Dither.NONE) for picture, _ in shown]
    times = [time for _, time in shown]
    comment = json.dumps({kind: run.shown_at_the_end() for kind, run in zip(KINDS, runs, strict=True)})
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=times, loop=0, comment=comment)
    return times


def main() -> None:
    plt.switch_backend("agg")  # a window on a dense screen would double the size
    kz.use()
    times = draw()
    print(f"{OUT.name}: {len(times)} frames, {sum(times) / 1000:.1f} s, {OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
