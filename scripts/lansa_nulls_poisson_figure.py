"""Null-distribution figure for null_poisson (SEAL_NULL_POISSON.md, Visualization contract).

Reference family (runs 1-6): observed value against the null histogram, per outcome. Reads only
results/lansa_nulls/poisson/<run>.json; writes fig_reference_nulls.png beside them.
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "lansa_nulls" / "poisson"
FAMILIES = [("T8", "t8_ref"), ("T8B", "t8b_ref")]
OUTCOMES = [("r_ab", r"$r_{ab}$"), ("r_gm", r"$r_{gm}$"), ("mid_gamma", "mid-depth gamma")]
COLORS = ["#1b6ca8", "#d1495b", "#2e8b57"]


def main() -> None:
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.2), constrained_layout=True)
    for row, (name, stem) in enumerate(FAMILIES):
        recs = [json.loads((OUT / f"{stem}_n4000_s{s}_T8.json").read_text()) for s in (1, 2, 3)]
        for col, (key, label) in enumerate(OUTCOMES):
            ax = axes[row, col]
            for s, (rec, c) in enumerate(zip(recs, COLORS), start=1):
                null = np.asarray(rec["null_draws"][key], dtype=float)
                ax.hist(null, bins=30, color=c, alpha=0.35, label=f"seed {s} null")
                ax.axvline(rec["observed"][key], color=c, lw=2, label=f"seed {s} observed")
            ax.set_title(f"{name} {label}", fontsize=10)
            ax.set_xlabel(label)
            ax.set_ylabel("null draws (B = 500)")
        ax = axes[row, 3]
        pis = [float(np.mean(np.asarray(r["null_draws"]["crossing_2se"], dtype=bool))) for r in recs]
        obs = [bool(r["observed"]["crossing_2se"]) for r in recs]
        x = np.arange(3)
        ax.bar(x - 0.18, pis, 0.36, color="0.6", label="null crossing fraction")
        ax.bar(x + 0.18, [float(o) for o in obs], 0.36, color=COLORS, label="observed (1 = true)")
        for xi, p in zip(x, pis):
            ax.text(xi - 0.18, p + 0.03, f"π={p:.3f}", ha="center", fontsize=7)
        ax.set_xticks(x, ["seed 1", "seed 2", "seed 3"])
        ax.set_ylim(0, 1.5)
        ax.set_title(f"{name} crossing_2se", fontsize=10)
        ax.set_ylabel("fraction / call")
    axes[0, 0].legend(fontsize=7, frameon=False)
    axes[0, 3].legend(fontsize=7, frameon=False, loc="upper center", ncol=1)
    path = OUT / "fig_reference_nulls.png"
    fig.savefig(path, dpi=200)
    print(path)


if __name__ == "__main__":
    sys.exit(main())
