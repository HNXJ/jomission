#!/usr/bin/env python3
"""Render 3 publication-grade Node 0b figures from results/lansa_nulls/node0b_source_decomp/summary.json.

Zero re-simulation; enforces text_overlaps(fig, pad_pct=0.5) == 0 before savefig.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402

VIS_SCRIPTS = Path("/home/hamm/.gemini/config/skills/match-visual-style/scripts")
if VIS_SCRIPTS.is_dir():
    sys.path.insert(0, str(VIS_SCRIPTS))
    from text_overlaps import text_overlaps  # noqa: E402
else:
    text_overlaps = None

SUMMARY_JSON = ROOT / "results" / "lansa_nulls" / "node0b_source_decomp" / "summary.json"
FIG_DIR = ROOT / "results" / "lansa_nulls" / "node0b_source_decomp" / "figures"

plt.rcParams.update({
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _save_and_check(fig: plt.Figure, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.canvas.draw()
    if text_overlaps is not None:
        hits = text_overlaps(fig, pad_pct=0.5)
        if hits:
            raise RuntimeError(f"Text overlap detected in {out_path.name}: {hits}")
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig1(data: dict) -> Path:
    """Fig 1: Source-resolved depth power budget & synaptic/return split on Stage2:Ref and Stage2:A2."""
    z = mf.CHANNELS
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3))
    fig.subplots_adjust(left=0.06, right=0.97, top=0.88, bottom=0.15, wspace=0.28)

    for ax, gk, title in (
        (axes[0], "Stage2:Ref", "A. Stage2:Ref 10-30 Hz Budget"),
        (axes[1], "Stage2:A2_tau3p0_rm", "B. Stage2:A2 10-30 Hz Budget"),
    ):
        db = data["primary_groups"][gk]["depth_budget_ab_mean"]
        ax.plot(db["P_S"], z, color="#1f77b4", lw=2.0, label="P_S (L23E)")
        ax.plot(db["P_M"], z, color="#ff7f0e", lw=2.0, label="P_M (L4E)")
        ax.plot(db["P_D"], z, color="#2ca02c", lw=2.0, label="P_D (L5E)")
        ax.plot(db["P_inter"], z, color="#7f7f7f", ls="--", lw=1.6, label="P_cross_inter")
        ax.axhline(0.0, color="#aaaaaa", ls=":", lw=0.8)
        ax.invert_yaxis()
        ax.set_xlim(-0.35, 1.05)
        ax.set_xlabel("Power / max_c P_full")
        ax.set_title(title)

    axes[0].set_ylabel("Depth rel. L4 (0 = L4, -0.6 = pia)", labelpad=8)
    axes[0].legend(loc="lower right", frameon=True, framealpha=0.92)

    # Panel C: Synaptic vs Return shares in 10-30 Hz
    ax3 = axes[2]
    arms = ("Stage2:Ref", "Stage2:A2_tau3p0_rm", "T8B:ref")
    alabs = ("S2:Ref", "S2:A2", "T8B:ref")
    x = np.arange(len(arms))
    w = 0.22
    psyn = [data["primary_groups"][a]["syn_ret_shares_ab_mean"]["P_syn"] for a in arms]
    pret = [data["primary_groups"][a]["syn_ret_shares_ab_mean"]["P_ret"] for a in arms]
    pint = [data["primary_groups"][a]["syn_ret_shares_ab_mean"]["P_interf"] for a in arms]
    ax3.bar(x - w, psyn, width=w, color="#1f77b4", label="P_syn")
    ax3.bar(x, pret, width=w, color="#d62728", label="P_ret")
    ax3.bar(x + w, pint, width=w, color="#7f7f7f", label="P_interf")
    ax3.axhline(0.0, color="#444444", lw=0.7)
    ax3.set_xticks(x)
    ax3.set_xticklabels(alabs)
    ax3.set_ylabel("Share of 10-30 Hz P_full", labelpad=8)
    ax3.set_title("C. Synaptic vs Return Currents")
    ax3.legend(loc="lower right", frameon=True, framealpha=0.92)

    out = FIG_DIR / "fig1_node0b_source_power_budget.png"
    _save_and_check(fig, out)
    return out


def make_fig2(data: dict) -> Path:
    """Fig 2: Five-factor isolation counterfactuals on Stage2:Ref, Stage2:A2, and O38S:pc_ref."""
    factors = [
        "primary",
        "F1_equal_broadband_amp",
        "F1_per_cell_norm",
        "F2_flat_spectral_shape",
        "F2_equal_band_amp",
        "F3_equal_kernel_norm",
        "F3_equal_radius",
        "F3_uniform_l5e_morph",
        "F3_uniform_l23e_morph",
        "F4_dc_return",
        "F5_diag_only",
        "F5_no_inter",
        "F5_no_within",
    ]
    short = [
        "primary", "F1_eq_amp", "F1_per_cell", "F2_flat_spec", "F2_eq_band",
        "F3_eq_Knorm", "F3_eq_rad", "F3_uni_L5E", "F3_uni_L23E",
        "F4_dc_ret", "F5_diag", "F5_no_inter", "F5_no_within",
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.4))
    fig.subplots_adjust(left=0.16, right=0.97, top=0.90, bottom=0.14, wspace=0.26)
    y = np.arange(len(factors))

    for ax, key, is_o38s, title in (
        (ax1, "Stage2:Ref", False, "A. Stage2:Ref (n=10): r_ab Isolation"),
        (ax2, "pc_ref", True, "B. Secondary O38S:pc_ref (n=5): r_ab Isolation"),
    ):
        grp = data["secondary_o38s"][key]["factors"] if is_o38s else data["primary_groups"][key]["factors"]
        rab = [grp[f]["r_ab"]["mean"] for f in factors]
        rgm = [grp[f]["r_gm"]["mean"] for f in factors]
        ax.barh(y - 0.18, rab, height=0.35, color="#1f77b4", label="r_ab (10-30 Hz)")
        ax.barh(y + 0.18, rgm, height=0.35, color="#d62728", label="r_gm (50-150 Hz)")
        ax.axvline(0.6, color="#2ca02c", ls="--", lw=1.0, label="r = 0.60 gate")
        ax.axvline(0.0, color="#444444", lw=0.7)
        ax.set_yticks(y)
        ax.invert_yaxis()
        ax.set_xlim(-0.95, 0.95)
        ax.set_xlabel("Motif Pearson r", labelpad=8)
        ax.set_title(title)

    ax1.set_yticklabels(short)
    ax2.set_yticklabels([])
    ax1.legend(loc="upper right", fontsize=7.0, frameon=True, framealpha=0.92)
    ax2.legend(loc="upper right", fontsize=7.0, frameon=True, framealpha=0.92)

    out = FIG_DIR / "fig2_node0b_five_factor_isolation.png"
    _save_and_check(fig, out)
    return out


def make_fig3(data: dict) -> Path:
    """Fig 3: Empirical recording-reference diagnostics (non-selected)."""
    refs = ["primary", "ref_pia_0um", "ref_guide_tube_200um", "ref_car", "ref_bipolar", "ref_csd_1d"]
    rlabs = ["Unipolar\n(inf)", "Pia\n(0 um)", "GuideTube\n(-200 um)", "CAR", "Bipolar", "1D CSD"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.4))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.88, bottom=0.18, wspace=0.28)

    x = np.arange(len(refs))
    s2r = data["primary_groups"]["Stage2:Ref"]["factors"]
    s2a2 = data["primary_groups"]["Stage2:A2_tau3p0_rm"]["factors"]
    o38r = data["secondary_o38s"]["pc_ref"]["factors"]

    ax1.plot(x, [s2r[r]["r_ab"]["mean"] for r in refs], "o-", color="#1f77b4", lw=2.0, label="S2:Ref r_ab")
    ax1.plot(x, [s2a2[r]["r_ab"]["mean"] for r in refs], "o--", color="#6baed6", lw=1.6, label="S2:A2 r_ab")
    ax1.plot(x, [o38r[r]["r_ab"]["mean"] for r in refs], "d:", color="#08519c", lw=1.5, label="O38S:pc_ref r_ab")
    ax1.plot(x, [s2r[r]["r_gm"]["mean"] for r in refs], "s-", color="#d62728", lw=2.0, label="S2:Ref r_gm")
    ax1.axhline(0.6, color="#2ca02c", ls="--", lw=1.0, label="r = 0.60 gate")
    ax1.axhline(0.0, color="#444444", lw=0.7)
    ax1.set_xticks(x)
    ax1.set_xticklabels(rlabs)
    ax1.set_ylim(-1.0, 0.85)
    ax1.set_ylabel("Motif Pearson r", labelpad=8)
    ax1.set_title("A. Reference Geometry Comparison")
    ax1.legend(loc="lower right", ncol=2, fontsize=6.8, frameon=True, framealpha=0.92)

    z = mf.CHANNELS
    b_ab = (sc.F >= 10.0) & (sc.F <= 30.0)
    emp_ab = sc.PROTO[:, b_ab].mean(axis=1)
    ax2.plot(emp_ab, z, color="#111111", lw=2.2, label="Empirical PROTO AB")
    for r, col, ls in (
        ("primary", "#1f77b4", "-"),
        ("ref_pia_0um", "#ff7f0e", "--"),
        ("ref_guide_tube_200um", "#9467bd", "-."),
        ("ref_csd_1d", "#2ca02c", ":"),
    ):
        ax2.plot(s2r[r]["mean_prof_ab"], z, color=col, ls=ls, lw=1.8, label=r)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, 1.05)
    ax2.set_xlabel("Normalized 10-30 Hz Power")
    ax2.set_ylabel("Depth rel. L4", labelpad=8)
    ax2.set_title("B. Stage2:Ref 10-30 Hz Profile vs Empirical")
    ax2.legend(loc="lower left", fontsize=7.0, frameon=True, framealpha=0.92)

    out = FIG_DIR / "fig3_node0b_empirical_reference_verification.png"
    _save_and_check(fig, out)
    return out


def main() -> None:
    data = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    outs = [make_fig1(data), make_fig2(data), make_fig3(data)]
    print("WROTE_NODE0B_FIGURES=" + ",".join(str(p) for p in outs))


if __name__ == "__main__":
    main()
