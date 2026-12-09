"""Build LANSA v2 Figure 7: SVD/Laplacian Non-Identifiability, Joint Constraint Funnel, and Math vs. Phys Attainability."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "results/anatomy/lansa_identifiability_and_constraints.json"
OUT_PATH = ROOT / "paper/jomission_lansa_v2/figures/fig_v2_identifiability_and_joint_constraints.png"


def main() -> None:
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))

    plt.rcParams.update({
        "font.size": 8.4,
        "axes.titlesize": 9.3,
        "axes.labelsize": 8.3,
        "xtick.labelsize": 7.4,
        "ytick.labelsize": 7.4,
        "legend.fontsize": 6.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.1), dpi=300)

    # Panel A: SVD singular value decay of A_LFP vs A_CSD + quadrupolar discrimination gain inset
    ax = axes[0]
    ni = payload["kirchhoff_lfp_nonidentifiability"]
    s_lfp = np.asarray(ni["singular_values_lfp_norm"], dtype=float)
    s_csd = np.asarray(ni["singular_values_csd_norm"], dtype=float)
    ax.semilogy(np.arange(1, len(s_lfp) + 1), s_lfp, color="#0072B2", lw=1.9, marker="o", ms=3.2,
                label=rf"$A_{{\mathrm{{LFP}}}}$ ($\kappa={ni['kappa_lfp']:.1f}$)")
    ax.semilogy(np.arange(1, len(s_csd) + 1), s_csd, color="#D55E00", lw=1.9, marker="s", ms=3.2,
                label=rf"$A_{{\mathrm{{CSD}}}}$ ($\kappa={ni['kappa_csd']:.1f}$)")
    ax.set_xlabel("Kirchhoff mode index $k$")
    ax.set_ylabel(r"Normalized singular value $\sigma_k / \sigma_1$")
    ax.set_title("A. Volume-conduction SVD decay")
    ax.set_xlim(0.5, 20.5)
    ax.set_ylim(1e-3, 1.4)
    ax.grid(alpha=0.25, lw=0.6)
    ax.legend(loc="lower left", frameon=True, facecolor="white", framealpha=0.88, edgecolor="none")

    sw06 = [r for r in ni["quadrupolar_perturbation_sweep"] if abs(r["split_half_width_mm"] - 0.06) < 1e-6][0]
    ax.text(
        0.97, 0.96,
        f"Quadrupole $\\Delta z=0.06$ mm:\n"
        f"$\\Delta\\Phi/\\Phi={sw06['rel_lfp_change']:.2f}$\n"
        f"$\\Delta C/C={sw06['rel_csd_change']:.2f}$ ({sw06['csd_to_lfp_discrimination_gain']:.1f}x)",
        transform=ax.transAxes, ha="right", va="top", fontsize=6.7,
        bbox={"boxstyle": "round,pad=0.25", "facecolor": "#F7F7F7", "edgecolor": "#CCCCCC"},
    )

    # Panel B: Nested joint constraint funnel C0 -> C4
    ax = axes[1]
    fn = payload["joint_constraint_funnel"]
    stages = fn["stages"]
    labels = ["C0\nKirchhoff", "C1\n+LFP>=0.6", "C2\n+Unim.CSD", "C3\n+Morph.", "C4\n+|xi|<=0.4"]
    counts = [st["count"] for st in stages]
    x_s = np.arange(len(stages))
    colors = ["#7F7F7F", "#56B4E9", "#009E73", "#E69F00", "#0072B2"]
    ax.bar(x_s, counts, color=colors, width=0.62)
    ax.set_yscale("log")
    for xi, cnt in zip(x_s, counts):
        ax.text(xi, cnt * 1.18, f"{cnt}", ha="center", va="bottom", fontsize=7.5, fontweight="bold")
    ax.set_xticks(x_s)
    ax.set_xticklabels(labels)
    ax.set_ylim(1, 3500)
    ax.set_ylabel("Surviving configs (log scale)")
    ax.set_title("B. Non-circular constraint funnel")
    ax.grid(axis="y", alpha=0.25, lw=0.6)

    # Panel C: 11-area Math Attainability vs Phys Plausibility vs 1-DOF sink-only negative
    ax = axes[2]
    ea = fn["eleven_area_math_vs_phys_summary"]
    cats = [
        "Incoherent\npass",
        "1-DOF sink\nonly (null)",
        "Phys. plaus.\n(|xi|<=0.40)",
        "Math. attain.\n(|xi|<=1.0)",
        "Unattainable\n(7A, V3)",
    ]
    vals = [
        ea["incoherent_pass"],
        ea["one_dof_sink_only_pass"],
        ea["phys_plausible_pass_xi_le_0p40"],
        ea["math_attainable_pass_xi_le_1p0"],
        ea["unattainable"],
    ]
    bar_cols = ["#009E73", "#7F7F7F", "#0072B2", "#E69F00", "#D55E00"]
    x_c = np.arange(len(cats))
    ax.bar(x_c, vals, color=bar_cols, width=0.60)
    for xi, v in zip(x_c, vals):
        ax.text(xi, v + 0.2, f"{v}/11", ha="center", va="bottom", fontsize=7.4)
    ax.set_xticks(x_c)
    ax.set_xticklabels(cats, fontsize=6.9)
    ax.set_ylim(0, 11.2)
    ax.set_ylabel("Number of cortical areas (of 11)")
    ax.set_title("C. Math attainability vs. plausibility")
    ax.grid(axis="y", alpha=0.25, lw=0.6)

    fig.tight_layout(w_pad=1.5)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
