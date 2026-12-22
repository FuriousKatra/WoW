import csv
from itertools import product

import numpy as np


def profile(depth, n=1000):
    x = np.arange(n) / n
    y = depth * np.sin(np.pi * x) ** 2
    length = np.hypot(1, depth * np.pi * np.sin(2 * np.pi * x))
    return x, y, length


def paper(y, radius):
    n = len(y)
    offsets = np.arange(-int(radius * n), int(radius * n) + 1)
    arc = np.sqrt(np.maximum(0, radius**2 - (offsets / n) ** 2))
    idx = (np.arange(n)[:, None] + offsets) % n
    centers = (y[idx] - arc).min(axis=1)
    envelope = (centers[idx] + arc).max(axis=1)
    slope = np.pi * y.max() * np.sin(2 * np.pi * np.arange(n) / n)
    dy = radius / np.hypot(1, slope)
    dx = dy * slope
    offsets = np.arange(-int(2 * radius * n), int(2 * radius * n) + 1)
    idx = (np.arange(n)[:, None] + offsets) % n
    distance_sq = ((offsets / n - dx[:, None]) ** 2
                   + (y[idx] - (y - dy)[:, None]) ** 2)
    return envelope, distance_sq.min(axis=1) >= radius**2 - 1e-12


def water(x, y, angle):
    origin = x - y * np.tan(np.radians(angle))
    return origin, origin > np.maximum.accumulate(np.r_[-np.inf, origin[:-1]])


def coverage(mask, length):
    return np.average(mask, weights=length) * 100


def sweep(n=1000):
    for d in range(1, 7):
        x, y, length = profile(d / 10, n)
        wipes = {r / 100: coverage(paper(y, r / 100)[1], length)
                 for r in range(5, 36, 5)}
        jets = {a: coverage(water(x, y, a)[1], length) for a in range(0, 76, 5)}
        for r, a in product(wipes, jets):
            yield d / 10, r, a, wipes[r], jets[a]


if __name__ == "__main__":
    rows = list(sweep())
    with open("coverage.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["depth_pitch", "radius_pitch", "degrees_from_vertical",
                         "paper_pct", "water_pct"])
        writer.writerows(rows)
    diff = np.array([w - p for _, _, _, p, w in rows])
    print(len(rows), "pairs:", (diff > 0).sum(), "water,", (diff < 0).sum(),
          "paper,", (diff == 0).sum(), "ties")
