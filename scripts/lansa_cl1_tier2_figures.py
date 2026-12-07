#!/usr/bin/env python3
"""CL1 Tier 2 V2 & V3 Visualizations + HTML Atlas (0 text_overlaps verified).

Reads outputs/lansa_cl1_tier2/ and results/lansa_nulls/cl1_tier2_2comp/summary.json.
Writes:
  - results/viz/lansa_cl1_tier2/raster_final.png (V2)
  - results/viz/lansa_cl1_tier2/fig1_tier2_endogenous_dynamics_and_zsd.png
  - results/viz/lansa_cl1_tier2/fig2_tier2_2x2_field_and_spike_reset.png
  - results/viz/lansa_cl1_tier2/fig3_tier2_compartment_cov_and_replication.png
  - results/viz/lansa_cl1_tier2/atlas/index.html (V3)
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_figures as cl1f  # noqa: E402
import lansa_cl1_tier2_run as t2r  # noqa: E402

OUT_PROD = t2r.OUT_PROD
VIZ_DIR = t2r.VIZ_DIR
SUMMARY_PATH = t2r.SUMMARY_OUT


def make_v2_raster() -> tuple[Path, list]:
    """V2 post-discard 2000-3000 ms raster + V_s/V_d traces across all 4 arms (seed 1)."""
    arms = ("Q00", "Q10", "Q01", "Q11")
    fig, axes = plt.subplots(
        2, 4, figsize=(16.0, 6.8), gridspec_kw={"height_ratios": [2.6, 1.1]}, sharex="col", constrained_layout=True
    )
    for col, arm in enumerate(arms):
        tag = t2r.run_tag(arm, 1, t2r.T_S_PROD)
        rec = json.loads((OUT_PROD / f"{tag}.json").read_text(encoding="utf-8"))
        with np.load(OUT_PROD / f"{tag}.npz") as z:
            arr = {k: z[k] for k in z.files}
        t2r._draw_raster(axes[0, col], rec, arr, 2000.0, 3000.0)
        axes[0, col].set_title(f"{arm} ({t2r.T2_ARMS[arm]['drive']}, {t2r.T2_ARMS[arm]['target']})", fontsize=8.8, fontweight="bold")
        i0, i1 = 20000, 30000
        t_ms = np.arange(i0, i1) * float(rec["dt_ms"])
        axes[1, col].plot(t_ms, arr["v_s_mean_mV"][i0:i1, 2], lw=0.85, color="#1565c0", label="D_E V_s")
        axes[1, col].plot(t_ms, arr["v_d_mean_mV"][i0:i1, 2], lw=0.85, color="#d81b60", alpha=0.85, label="D_E V_d")
        axes[1, col].axhline(t2r.V_REF_MV, color="#444444", ls="--", lw=0.7)
        axes[1, col].set_ylim(-76.0, -54.0)
        axes[1, col].set_yticks([-70, -65, -60, -55])
        axes[1, col].set_xticks([2000, 2250, 2500, 2750, 3000])
        axes[1, col].tick_params(axis="x", labelsize=7.5)
        axes[1, col].set_xlabel("Time (ms)", fontsize=8.0)
        axes[1, col].grid(alpha=0.25)
    axes[1, 0].set_ylabel("D_E Mean V (mV)", fontsize=8.0)
    for p in t2r.POPS:
        axes[0, 0].scatter([], [], marker="|", color=t2r.TYPE_COLOR[p], label=p)
    axes[0, 0].legend(fontsize=7.2, frameon=True, loc="upper right")
    axes[1, 0].legend(fontsize=7.0, frameon=True, loc="lower right")
    fig.suptitle("CL1 Tier 2 V2 Post-Discard 2000-3000 ms Rasters & D_E Voltages (seed 1)", fontsize=10.5, fontweight="bold")
    out = VIZ_DIR / "raster_final.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    ov = cl1f.check_text_overlaps(fig)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out, ov


def make_v3_figures(doc: dict) -> dict[str, tuple[Path, list]]:
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    disc = doc["splits"]["discovery"]
    conf = doc["splits"]["confirmation"]
    arms = ("Q00", "Q10", "Q01", "Q11")
    arm_lbls = ("Q00\n(D0,T0)", "Q10\n(D1,T0)", "Q01\n(D0,T1)", "Q11\n(D1,T1)")
    out_info = {}

    # Fig 1: Endogenous D_E firing rates, D_E 10-30 Hz spike power, and Realized Z_sd(omega)
    fig1, axes1 = plt.subplots(1, 3, figsize=(15.2, 4.9), constrained_layout=True)
    fig1.get_layout_engine().set(w_pad=0.08, h_pad=0.06, wspace=0.08)
    x = np.arange(4)

    for m, clr, lbl in (("S", "#1e88e5", "S_E"), ("M", "#43a047", "M_E"), ("D", "#e53935", "D_E")):
        vals = [conf["arm_summaries"][a]["rates_e_hz"][m]["mean"] for a in arms]
        axes1[0].plot(x, vals, "o-", lw=1.6, color=clr, label=lbl)
    axes1[0].set_xticks(x, arm_lbls, fontsize=7.8)
    axes1[0].set_ylabel("Firing rate (Hz)", fontsize=8.5)
    axes1[0].set_title("A. Endogenous E Rates (Confirmation)", fontsize=9.0, fontweight="bold")
    axes1[0].legend(fontsize=7.5, frameon=True)
    axes1[0].grid(alpha=0.25)

    cp = conf["primary_contrasts_holm"]
    dp = disc["primary_contrasts_holm"]
    axes1[1].bar(x - 0.18, [dp["I_spike_ab_D_E"]["cell_means"][a] for a in arms], width=0.35, color="#3949ab", label="Discovery (s1..8)")
    axes1[1].bar(x + 0.18, [cp["I_spike_ab_D_E"]["cell_means"][a] for a in arms], width=0.35, color="#00897b", label="Confirmation (s9..16)")
    axes1[1].set_xticks(x, arm_lbls, fontsize=7.8)
    axes1[1].set_ylabel("D_E 10-30 Hz spike power", fontsize=8.5)
    axes1[1].set_title("B. Endogenous D_E AB Spike Power", fontsize=9.0, fontweight="bold")
    axes1[1].legend(fontsize=7.3, frameon=True)
    axes1[1].grid(axis="y", alpha=0.25)

    z10 = [conf["arm_summaries"][a]["z_sd_D_MOhm"]["zsd_10hz_MOhm"] for a in arms]
    z30 = [conf["arm_summaries"][a]["z_sd_D_MOhm"]["zsd_30hz_MOhm"] for a in arms]
    z80 = [conf["arm_summaries"][a]["z_sd_D_MOhm"]["zsd_80hz_MOhm"] for a in arms]
    axes1[2].bar(x - 0.24, z10, width=0.23, color="#1565c0", label="|Z_sd(10 Hz)|")
    axes1[2].bar(x, z30, width=0.23, color="#fb8c00", label="|Z_sd(30 Hz)|")
    axes1[2].bar(x + 0.24, z80, width=0.23, color="#d81b60", label="|Z_sd(80 Hz)|")
    axes1[2].set_xticks(x, arm_lbls, fontsize=7.8)
    axes1[2].set_ylabel("Realized |Z_sd| (MOhm)", fontsize=8.5)
    axes1[2].set_title("C. Realized D_E Transfer Impedance", fontsize=9.0, fontweight="bold")
    axes1[2].legend(fontsize=7.3, frameon=True)
    axes1[2].grid(axis="y", alpha=0.25)

    fig1.suptitle("CL1 Tier 2 Endogenous Dynamics & Transfer Impedance Z_sd(omega)", fontsize=10.5, fontweight="bold")
    p1 = VIZ_DIR / "fig1_tier2_endogenous_dynamics_and_zsd.png"
    ov1 = cl1f.check_text_overlaps(fig1)
    fig1.savefig(p1, dpi=200)
    plt.close(fig1)
    out_info["fig1"] = (p1, ov1)

    # Fig 2: 2x2 Laminar field (guide_tube_200um), P_D/P_S, and Spike-reset I_ax_raw vs I_ax_active
    fig2, axes2 = plt.subplots(1, 3, figsize=(15.2, 4.9), constrained_layout=True)
    fig2.get_layout_engine().set(w_pad=0.08, h_pad=0.06, wspace=0.08)

    fc = conf["field_all_SST"]["I_real"]["ref_guide_tube_200um"]
    axes2[0].bar(x - 0.18, [fc["r_ab"]["cell_means"][a] for a in arms], width=0.35, color="#1e88e5", label="r_ab (10-30 Hz)")
    axes2[0].bar(x + 0.18, [fc["r_gm"]["cell_means"][a] for a in arms], width=0.35, color="#e53935", label="r_gm (50-150 Hz)")
    axes2[0].axhline(0.60, color="#111111", ls="--", lw=0.9, label="Criterion 0.60")
    axes2[0].axhline(0.0, color="#666666", lw=0.7)
    axes2[0].set_xticks(x, arm_lbls, fontsize=7.8)
    axes2[0].set_ylim(-0.7, 0.85)
    axes2[0].set_ylabel("Motif correlation r", fontsize=8.5)
    axes2[0].set_title("A. ref_guide_tube_200um (Conf)", fontsize=9.0, fontweight="bold")
    axes2[0].legend(fontsize=7.3, frameon=True, loc="upper right")
    axes2[0].grid(axis="y", alpha=0.25)

    axes2[1].bar(x - 0.18, [dp["I_P_D_over_P_S_gt200"]["cell_means"][a] for a in arms], width=0.35, color="#3949ab", label="Discovery")
    axes2[1].bar(x + 0.18, [cp["I_P_D_over_P_S_gt200"]["cell_means"][a] for a in arms], width=0.35, color="#00897b", label="Confirmation")
    axes2[1].set_xticks(x, arm_lbls, fontsize=7.8)
    axes2[1].set_ylabel("P_D / P_S (10-30 Hz)", fontsize=8.5)
    axes2[1].set_title("B. Compartmental LFP Ratio P_D/P_S", fontsize=9.0, fontweight="bold")
    axes2[1].legend(fontsize=7.3, frameon=True)
    axes2[1].grid(axis="y", alpha=0.25)

    raw_d = [conf["arm_summaries"][a]["iax_raw_rms_pA"]["D"]["mean"] * 1e-3 for a in arms]
    act_d = [conf["arm_summaries"][a]["iax_active_rms_pA"]["D"]["mean"] * 1e-3 for a in arms]
    axes2[2].bar(x - 0.18, raw_d, width=0.35, color="#546e7a", label="I_ax_raw (with reset)")
    axes2[2].bar(x + 0.18, act_d, width=0.35, color="#fb8c00", label="I_ax_active (no reset)")
    axes2[2].set_xticks(x, arm_lbls, fontsize=7.8)
    axes2[2].set_ylabel("D_E Summed I_ax RMS (nA)", fontsize=8.5)
    axes2[2].set_title("C. Spike-Reset Dipole Accounting", fontsize=9.0, fontweight="bold")
    axes2[2].legend(fontsize=7.3, frameon=True)
    axes2[2].grid(axis="y", alpha=0.25)

    fig2.suptitle("CL1 Tier 2 Laminar Field, Compartmental Ratio & Spike-Reset Accounting", fontsize=10.5, fontweight="bold")
    p2 = VIZ_DIR / "fig2_tier2_2x2_field_and_spike_reset.png"
    ov2 = cl1f.check_text_overlaps(fig2)
    fig2.savefig(p2, dpi=200)
    plt.close(fig2)
    out_info["fig2"] = (p2, ov2)

    # Fig 3: Compartment-resolved Cov(g_r, V_c) in D_E + Holm-corrected Primary Contrasts
    fig3, axes3 = plt.subplots(1, 2, figsize=(13.0, 4.9), constrained_layout=True)
    fig3.get_layout_engine().set(w_pad=0.08, h_pad=0.06, wspace=0.10)

    recs = ("D_AMPA", "D_GABA_PV", "D_GABA_SST")
    xr = np.arange(len(recs))
    mv_q00 = [conf["arm_summaries"]["Q00"]["cov_comp_D"][r]["mean_v_contrib_pA"] for r in recs]
    cv_q00 = [conf["arm_summaries"]["Q00"]["cov_comp_D"][r]["cov_contrib_pA"] for r in recs]
    mv_q01 = [conf["arm_summaries"]["Q01"]["cov_comp_D"][r]["mean_v_contrib_pA"] for r in recs]
    cv_q01 = [conf["arm_summaries"]["Q01"]["cov_comp_D"][r]["cov_contrib_pA"] for r in recs]
    axes3[0].bar(xr - 0.27, mv_q00, width=0.17, color="#1e88e5", label="Q00 Mean-V")
    axes3[0].bar(xr - 0.09, cv_q00, width=0.17, color="#e53935", label="Q00 -Cov(g,V)")
    axes3[0].bar(xr + 0.09, mv_q01, width=0.17, color="#90caf9", label="Q01 Mean-V")
    axes3[0].bar(xr + 0.27, cv_q01, width=0.17, color="#ef9a9a", label="Q01 -Cov(g,V)")
    axes3[0].axhline(0.0, color="#222222", lw=0.8)
    axes3[0].set_xticks(xr, recs, fontsize=8.5)
    axes3[0].set_ylabel("Per-cell mean current (pA)", fontsize=8.5)
    axes3[0].set_title("A. Compartment-Resolved Mean-V vs -Cov(g,V)", fontsize=9.0, fontweight="bold")
    axes3[0].legend(fontsize=7.2, frameon=True, ncol=2)
    axes3[0].grid(axis="y", alpha=0.25)

    p_keys = ("I_spike_ab_D_E", "I_burst_duty", "I_r_ab_gt200", "I_P_D_over_P_S_gt200")
    p_lbls = ("Spike AB\n(D_E)", "Burst Duty\n(k=6 SD)", "r_ab\n(gt200)", "P_D / P_S\n(gt200)")
    xp = np.arange(len(p_keys))
    d_mlog = [-np.log10(max(dp[k]["p_holm"], 1e-6)) for k in p_keys]
    c_mlog = [-np.log10(max(cp[k]["p_holm"], 1e-6)) for k in p_keys]
    axes3[1].bar(xp - 0.18, d_mlog, width=0.35, color="#3949ab", label="Discovery (s1..8)")
    axes3[1].bar(xp + 0.18, c_mlog, width=0.35, color="#00897b", label="Confirmation (s9..16)")
    axes3[1].axhline(-np.log10(0.05), color="#c62828", ls="--", lw=1.0, label="Holm alpha=0.05")
    axes3[1].set_xticks(xp, p_lbls, fontsize=8.0)
    axes3[1].set_ylabel("-log10(p_Holm)", fontsize=8.5)
    axes3[1].set_title("B. Frozen m=4 Primary Contrasts (Holm)", fontsize=9.0, fontweight="bold")
    axes3[1].legend(fontsize=7.5, frameon=True)
    axes3[1].grid(axis="y", alpha=0.25)

    fig3.suptitle("CL1 Tier 2 Compartment Covariance & Primary Split Replication", fontsize=10.5, fontweight="bold")
    p3 = VIZ_DIR / "fig3_tier2_compartment_cov_and_replication.png"
    ov3 = cl1f.check_text_overlaps(fig3)
    fig3.savefig(p3, dpi=200)
    plt.close(fig3)
    out_info["fig3"] = (p3, ov3)
    return out_info


def make_v3_atlas(doc: dict) -> Path:
    atlas_dir = VIZ_DIR / "atlas"
    atlas_dir.mkdir(parents=True, exist_ok=True)
    out = atlas_dir / "index.html"
    outcome = html.escape(doc["outcome"]["classification"])
    gates = html.escape(json.dumps(doc["gates"], indent=2))
    page = f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>CL1 Tier 2 Atlas</title>
<style>body{{font-family:system-ui,sans-serif;margin:24px;max-width:1200px;color:#1a1a1a}}img{{max-width:100%;border:1px solid #ccc;margin:8px 0 20px 0}}pre{{background:#f6f8fa;padding:12px;border-radius:6px}}</style>
</head>
<body>
<h1>CL1 Tier 2 AdEx2Comp 2&times;2 Atlas</h1>
<p><strong>Outcome:</strong> {outcome} | <strong>Authorization:</strong> {html.escape(doc['authorization'])}</p>
<h2>V0 Schematic &amp; V1/V2 Rasters</h2>
<img src="../jaxfne_network_hspice.png" alt="V0 schematic">
<img src="../raster_initial_1000ms.png" alt="V1 raster">
<img src="../raster_final.png" alt="V2 raster">
<h2>V3 Diagnostics</h2>
<img src="../fig1_tier2_endogenous_dynamics_and_zsd.png" alt="Fig 1">
<img src="../fig2_tier2_2x2_field_and_spike_reset.png" alt="Fig 2">
<img src="../fig3_tier2_compartment_cov_and_replication.png" alt="Fig 3">
<h2>Gates</h2>
<pre>{gates}</pre>
</body></html>
"""
    out.write_text(page, encoding="utf-8")
    return out


def main() -> None:
    doc = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    v2_path, ov2 = make_v2_raster()
    figs = make_v3_figures(doc)
    atlas_path = make_v3_atlas(doc)
    overlaps = {"V2": len(ov2), **{k: len(v[1]) for k, v in figs.items()}}
    if any(v > 0 for v in overlaps.values()):
        details = {"V2": ov2, **{k: v[1] for k, v in figs.items() if v[1]}}
        raise RuntimeError(f"Non-zero text overlaps detected: {overlaps} -> {details}")
    print(json.dumps({"v2": str(v2_path.relative_to(ROOT)), "atlas": str(atlas_path.relative_to(ROOT)), "text_overlaps": overlaps}))


if __name__ == "__main__":
    main()
