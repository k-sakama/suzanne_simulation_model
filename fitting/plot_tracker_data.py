"""Plot the position and velocity of a Tracker export (Figure 2 in the paper).

Usage:
    python plot_tracker_data.py ../data/suzanne_catapult_data.txt --out position_velocity.png
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            try:
                v = [float(a) for a in line.split()]
            except ValueError:
                continue
            if v:
                rows.append(v + [np.nan] * (5 - len(v)))
    return np.array(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", default="position_velocity.png")
    ap.add_argument("--title", default="Position and velocity (catapult launch)")
    a = ap.parse_args()

    D = load(a.data)
    t = D[:, 0]
    sgn = -1 if D[-1, 1] < D[0, 1] else 1  # make the direction of flight positive
    cols = {"x": D[:, 1] * sgn, "y": D[:, 2], "vx": D[:, 3] * sgn, "vy": D[:, 4]}
    spec = [("x", "(a) Position in the x-direction", "Position (m)"),
            ("y", "(b) Position in the y-direction", "Position (m)"),
            ("vx", "(c) Velocity in the x-direction", "Velocity (m/s)"),
            ("vy", "(d) Velocity in the y-direction", "Velocity (m/s)")]
    fig, axs = plt.subplots(2, 2, figsize=(8, 6))
    for ax, (k, title, ylabel) in zip(axs.flat, spec):
        ax.plot(t, cols[k], "-", color="#1f4e79", lw=1, alpha=0.5)
        ax.plot(t, cols[k], "o", color="#1f4e79", ms=3)
        ax.set_title(title, fontsize=10); ax.set_xlabel("Time (s)"); ax.set_ylabel(ylabel)
        ax.grid(alpha=0.3); ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(a.title, fontsize=12)
    fig.tight_layout(); fig.savefig(a.out, dpi=200)
    print(f"figure saved to {a.out}")


if __name__ == "__main__":
    main()
