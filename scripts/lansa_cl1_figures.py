#!/usr/bin/env python3
"""CL1 Tier 1 V2 & V3 Visualizations + HTML Atlas (0 text_overlaps verified).

Reads outputs/lansa_cl1_tier1/ and results/lansa_nulls/cl1_closed_loop_2x2/summary.json.
Writes:
  - results/viz/lansa_cl1_tier1/raster_final.png (V2)
  - results/viz/lansa_cl1_tier1/fig1_cl1_dynamics_and_realized_charge.png
  - results/viz/lansa_cl1_tier1/fig2_cl1_2x2_interactions_and_profiles.png
  - results/viz/lansa_cl1_tier1/fig3_cl1_currents_bursts_and_split_replication.png
  - results/viz/lansa_cl1_tier1/atlas/index.html (V3)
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

import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_cl1_run as cl1r  # noqa: E402

OUT_PROD = cl1r.OUT_PROD
VIZ_DIR = cl1r.VIZ_DIR
SUMMARY_PATH = cl1r.SUMMARY_OUT


def check_text_overlaps(fig: plt.Figure) -> list[tuple[str, str]]:
    """Return pairwise bounding-box overlaps among visible text artists."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = []
    for txt in fig.findobj(plt.Text):
        if not txt.get_visible() or not txt.get_text().strip():
            continue
        bb = txt.get_window_extent(renderer=renderer)
        if bb.width > 0 and bb.height > 0:
            boxes.append((txt.get_text(), bb))
    overlaps = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if boxes[i][1].overlaps(boxes[j][1]):
                overlaps.append((boxes[i][0], boxes[j][0]))
    return overlaps


def make_v2_raster() -> tuple[Path, int]:
    """V2 post-discard 2000-3000 ms raster for D0 vs D1 (seed 1), verbatim V1 conventions."""
    fig, axes = plt.subplots(
        2, 2, figsize=(12.2, 6.6), gridspec_kw={"height_ratios": [2.8, 1.0]}, sharex="col", constrained_layout=True
    )
    for col, arm in enumerate(("D0", "D1")):
        tag = cl1r.run_tag(arm, 1, cl1r.T_S_PROD)
        rec = json.loads((OUT_PROD / f"{tag}.json").read_text(encoding="utf-8"))
        with np.load(OUT_PROD / f"{tag}.npz") as z:
            arr = {k: z[k] for k in z.files}
        cl1r._draw_raster(axes[0, col], rec, arr, 2000.0, 3000.0)
        axes[0, col].set_title(f"{arm} (seed 1, 2000-3000 ms)", fontsize=9.5, fontweight="bold")
        i0, i1 = 20000, 30000
        t_ms = np.arange(i0, i1) * float(rec["dt_ms"])
        for mi, (u, col_u) in enumerate(zip(cl1r.MODULES, ("#1f77b4", "#2ca02c", "#d62728"))):
            axes[1, col].plot(t_ms, arr["v_e_mean_mV"][i0:i1, mi], lw=0.8, color=col_u, label=f"{u}_E")
        axes[1, col].axhline(cl1r.V_REF_MV, color="#444444", ls="--", lw=0.8, label="V_ref=-65")
        axes[1, col].set_ylabel("Mean V_E (mV)", fontsize=8.5)
        axes[1, col].set_xlabel("Time (ms)", fontsize=8.5)
        axes[1, col].set_ylim(-73.5, -54.0)
        axes[1, col].set_yticks([-70, -65, -60, -55])
        axes[1, col].grid(alpha=0.25)

    for p in cl1r.POPS:
        axes[0, 0].scatter([], [], marker="|", color=cl1r.TYPE_COLOR[p], label=p)
    axes[0, 0].legend(fontsize=7.5, frameon=True, loc="upper right")
    axes[1, 0].legend(fontsize=7.0, frameon=True, ncol=4, loc="lower right")
    for col in (0, 1):
        axes[1, col].tick_params(axis="x", labelsize=8.0)
    fig.suptitle("CL1 Tier 1 V2 Post-Discard 1000 ms Raster & Mean E Voltage (D0 vs D1, seed 1)", fontsize=10.5, fontweight="bold")
    out = VIZ_DIR / "raster_final.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    ov = check_text_overlaps(fig)
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out, ov


def make_v3_figures(doc: dict) -> dict[str, tuple[Path, int]]:
    """Generate V3 summary figures (Fig 1-3) and verify 0 text_overlaps."""
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    disc = doc["splits"]["discovery"]
    conf = doc["splits"]["confirmation"]
    out_info = {}

    # Figure 1: Firing rates, E-cell V_m, and Realized vs Reference Synaptic Charge (Confirmation split)
    fig1, axes1 = plt.subplots(1, 3, figsize=(15.0, 4.9), constrained_layout=True)
    pops = [f"{m}_{p}" for m in cl1r.MODULES for p in cl1r.POPS]
    x = np.arange(len(pops))
    r_d0 = [conf["spike_contrasts"][p]["rate_hz_D0"]["mean"] for p in pops]
    r_d1 = [conf["spike_contrasts"][p]["rate_hz_D1"]["mean"] for p in pops]
    axes1[0].bar(x - 0.18, r_d0, width=0.35, color="#455a64", label="D0")
    axes1[0].bar(x + 0.18, r_d1, width=0.35, color="#d84315", label="D1 (SOM -20/+20 pA)")
    axes1[0].set_xticks(x, pops, rotation=45, ha="right", fontsize=7.0)
    axes1[0].set_ylabel("Firing rate (Hz)", fontsize=8.5)
    axes1[0].set_title("A. Population Rates (Confirmation s6..10)", fontsize=9.2, fontweight="bold")
    axes1[0].legend(fontsize=7.5, frameon=True)
    axes1[0].grid(axis="y", alpha=0.25)

    xm = np.arange(3)
    vm0 = [conf["v_e_mean_summary"][u]["D0_mV"]["mean"] for u in cl1r.MODULES]
    vm0_sd = [conf["v_e_mean_summary"][u]["D0_mV"]["sd"] for u in cl1r.MODULES]
    vm1 = [conf["v_e_mean_summary"][u]["D1_mV"]["mean"] for u in cl1r.MODULES]
    vm1_sd = [conf["v_e_mean_summary"][u]["D1_mV"]["sd"] for u in cl1r.MODULES]
    axes1[1].errorbar(xm - 0.12, vm0, yerr=vm0_sd, fmt="o", capsize=4, color="#455a64", label="D0 (mean +/- SD)")
    axes1[1].errorbar(xm + 0.12, vm1, yerr=vm1_sd, fmt="s", capsize=4, color="#d84315", label="D1 (mean +/- SD)")
    axes1[1].axhline(cl1r.V_REF_MV, color="#111111", ls="--", lw=1.0, label="V_ref=-65 mV")
    axes1[1].set_xticks(xm, [f"{u}_E" for u in cl1r.MODULES], fontsize=8.5)
    axes1[1].set_xlim(-0.5, 2.5)
    axes1[1].set_ylabel("Mean V_E (mV)", fontsize=8.5)
    axes1[1].set_ylim(-66.5, -58.0)
    axes1[1].set_title("B. Realized E-Cell Voltage (C4)", fontsize=9.2, fontweight="bold")
    axes1[1].legend(fontsize=7.5, frameon=True, loc="lower left")
    axes1[1].grid(axis="y", alpha=0.25)

    chs = list(conf["realized_charge_summary"].keys())
    ch_short = [c.replace("_GABA_", "_") for c in chs]
    xc = np.arange(len(chs))
    rd0 = [100.0 * conf["realized_charge_summary"][c]["D0_rel_discrepancy"]["mean"] for c in chs]
    rd1 = [100.0 * conf["realized_charge_summary"][c]["D1_rel_discrepancy"]["mean"] for c in chs]
    axes1[2].bar(xc - 0.18, rd0, width=0.35, color="#455a64", label="D0")
    axes1[2].bar(xc + 0.18, rd1, width=0.35, color="#d84315", label="D1")
    axes1[2].axhline(0.0, color="#222222", lw=0.8)
    axes1[2].set_xticks(xc, ch_short, rotation=45, ha="right", fontsize=7.2)
    axes1[2].set_ylabel("(Q_real - Q_ref) / Q_ref (%)", fontsize=8.5)
    axes1[2].set_title("C. Realized vs Fixed-V_ref Charge", fontsize=9.2, fontweight="bold")
    axes1[2].legend(fontsize=7.5, frameon=True)
    axes1[2].grid(axis="y", alpha=0.25)

    fig1.suptitle("CL1 Tier 1 Dynamics & Realized Synaptic Charge Controls (C4, C5)", fontsize=10.5, fontweight="bold")
    p1 = VIZ_DIR / "fig1_cl1_dynamics_and_realized_charge.png"
    ov1 = check_text_overlaps(fig1)
    fig1.savefig(p1, dpi=200)
    plt.close(fig1)
    out_info["fig1"] = (p1, ov1)

    # Figure 2: 2x2 Cell Means & Laminar Profiles (I_real, unipolar_inf & guide_tube_200um)
    fig2, axes2 = plt.subplots(2, 2, figsize=(12.6, 8.6), constrained_layout=True)
    fig2.get_layout_engine().set(w_pad=0.06, h_pad=0.06, wspace=0.06, hspace=0.06)
    cells_lbl = ("Q00 (D0,T0)", "Q10 (D1,T0)", "Q01 (D0,T1)", "Q11 (D1,T1)")
    cell_keys = ("Q00", "Q10", "Q01", "Q11")
    xc2 = np.arange(4)
    for col, ref_name in enumerate(("unipolar_inf", "ref_guide_tube_200um")):
        fc = conf["field_primary_D_SST"]["I_real"][ref_name]
        rab_vals = [fc["r_ab"]["cell_means"][k] for k in cell_keys]
        rgm_vals = [fc["r_gm"]["cell_means"][k] for k in cell_keys]
        axes2[0, col].bar(xc2 - 0.18, rab_vals, width=0.35, color="#1e88e5", label="r_ab (10-30 Hz)")
        axes2[0, col].bar(xc2 + 0.18, rgm_vals, width=0.35, color="#e53935", label="r_gm (50-150 Hz)")
        axes2[0, col].axhline(0.60, color="#111111", ls="--", lw=0.9, label="Criterion 0.60")
        axes2[0, col].axhline(0.0, color="#666666", lw=0.7)
        axes2[0, col].set_xticks(xc2, cells_lbl, rotation=30, ha="right", fontsize=7.5)
        axes2[0, col].set_ylim(-0.9, 0.9)
        axes2[0, col].set_ylabel("Motif correlation r", fontsize=8.5)
        axes2[0, col].set_title(f"{ref_name}: 2x2 Cell Means (I_real, Conf)", fontsize=9.2, fontweight="bold")
        axes2[0, col].legend(fontsize=7.2, frameon=True, loc="upper right")
        axes2[0, col].grid(axis="y", alpha=0.25)

        b_ab = (sc.F >= 10.0) & (sc.F <= 30.0)
        tgt_ab = sc.PROTO[:, b_ab].mean(axis=1)
        axes2[1, col].plot(mf.CHANNELS, tgt_ab, "k--", lw=1.6, label="Empirical Target (AB)")
        mp = fc["r_ab"]["mean_profiles"]
        for lbl, t_m, arm_k, clr in (
            ("Q00 (D0,T0)", "distal_apical", "D0", "#546e7a"),
            ("Q10 (D1,T0)", "distal_apical", "D1", "#1e88e5"),
            ("Q01 (D0,T1)", "basal", "D0", "#fb8c00"),
            ("Q11 (D1,T1)", "basal", "D1", "#d81b60"),
        ):
            axes2[1, col].plot(mf.CHANNELS, mp[t_m][arm_k], lw=1.4, color=clr, label=lbl)
        axes2[1, col].set_xlabel("Relative laminar depth (mm)", fontsize=8.5)
        axes2[1, col].set_ylabel("Normalized AB power", fontsize=8.5)
        axes2[1, col].set_title(f"{ref_name}: Alpha-Beta Profiles", fontsize=9.2, fontweight="bold")
        axes2[1, col].legend(fontsize=7.0, frameon=True, loc="upper right")
        axes2[1, col].grid(alpha=0.25)

    fig2.suptitle("CL1 Tier 1 2x2 Laminar Field Outcomes (Primary D_GABA_SST, I_real)", fontsize=10.5, fontweight="bold")
    p2 = VIZ_DIR / "fig2_cl1_2x2_interactions_and_profiles.png"
    ov2 = check_text_overlaps(fig2)
    fig2.savefig(p2, dpi=200)
    plt.close(fig2)
    out_info["fig2"] = (p2, ov2)

    # Figure 3: 6-block current shares, OCMA bursts, and Discovery vs Confirmation I_Q replication
    fig3, axes3 = plt.subplots(1, 3, figsize=(14.4, 4.8), constrained_layout=True)
    cur_c = conf["currents_primary_D_SST"]["I_real"]["unipolar_inf"]
    sh_keys = ("P_S_share_ab", "P_M_share_ab", "P_D_share_ab", "P_inter_share_ab")
    sh_lbls = ("P_S", "P_M", "P_D", "P_inter")
    xs = np.arange(len(sh_keys))
    for off, ck, clr in ((-0.27, "Q00", "#546e7a"), (-0.09, "Q10", "#1e88e5"), (0.09, "Q01", "#fb8c00"), (0.27, "Q11", "#d81b60")):
        vals = [cur_c[k]["cell_means"][ck] for k in sh_keys]
        axes3[0].bar(xs + off, vals, width=0.17, color=clr, label=ck)
    axes3[0].set_xticks(xs, sh_lbls, fontsize=8.5)
    axes3[0].set_ylabel("Share of AB LFP power", fontsize=8.5)
    axes3[0].set_title("A. 6-Block AB Budget (unipolar_inf)", fontsize=9.2, fontweight="bold")
    axes3[0].legend(fontsize=7.2, frameon=True)
    axes3[0].grid(axis="y", alpha=0.25)

    xb = np.arange(2)
    b_d0 = [
        conf["burst_summary"]["duty_cycle_2x2"]["cell_means"]["Q00"],
        conf["burst_summary"]["power_share_ab_2x2"]["cell_means"]["Q00"],
    ]
    b_d1 = [
        conf["burst_summary"]["duty_cycle_2x2"]["cell_means"]["Q10"],
        conf["burst_summary"]["power_share_ab_2x2"]["cell_means"]["Q10"],
    ]
    axes3[1].bar(xb - 0.18, b_d0, width=0.35, color="#455a64", label="D0")
    axes3[1].bar(xb + 0.18, b_d1, width=0.35, color="#d84315", label="D1")
    axes3[1].set_xticks(xb, ("Burst duty", "Burst AB share"), fontsize=8.5)
    axes3[1].set_ylim(0.0, 0.0115)
    axes3[1].set_ylabel("Fraction", fontsize=8.5)
    axes3[1].set_title("B. OCMA k=6 SD Burst Occupancy", fontsize=9.2, fontweight="bold")
    axes3[1].legend(fontsize=7.5, frameon=True)
    axes3[1].grid(axis="y", alpha=0.25)

    obs_list = (
        ("r_ab (uni)", "unipolar_inf", "r_ab"),
        ("r_gm (uni)", "unipolar_inf", "r_gm"),
        ("r_ab (gt200)", "ref_guide_tube_200um", "r_ab"),
        ("r_gm (gt200)", "ref_guide_tube_200um", "r_gm"),
    )
    xo = np.arange(len(obs_list))
    id_vals = [disc["field_primary_D_SST"]["I_real"][rn][ob]["interaction_I"]["mean"] for _, rn, ob in obs_list]
    ic_vals = [conf["field_primary_D_SST"]["I_real"][rn][ob]["interaction_I"]["mean"] for _, rn, ob in obs_list]
    axes3[2].bar(xo - 0.18, id_vals, width=0.35, color="#3949ab", label="Discovery (s1..5)")
    axes3[2].bar(xo + 0.18, ic_vals, width=0.35, color="#00897b", label="Confirmation (s6..10)")
    axes3[2].axhline(0.0, color="#222222", lw=0.8)
    axes3[2].set_xticks(xo, [x[0] for x in obs_list], rotation=35, ha="right", fontsize=7.5)
    axes3[2].set_ylabel("Interaction contrast I_Q", fontsize=8.5)
    axes3[2].set_title("C. Discovery vs Confirmation I_Q", fontsize=9.2, fontweight="bold")
    axes3[2].legend(fontsize=7.2, frameon=True)
    axes3[2].grid(axis="y", alpha=0.25)

    fig3.suptitle("CL1 Tier 1 Compartmental Currents, Bursts & Split Replication (C6, C8)", fontsize=10.5, fontweight="bold")
    p3 = VIZ_DIR / "fig3_cl1_currents_bursts_and_split_replication.png"
    ov3 = check_text_overlaps(fig3)
    fig3.savefig(p3, dpi=200)
    plt.close(fig3)
    out_info["fig3"] = (p3, ov3)
    return out_info


def make_v3_atlas(doc: dict) -> Path:
    """Write V3 interactive/static HTML inspection atlas."""
    atlas_dir = VIZ_DIR / "atlas"
    atlas_dir.mkdir(parents=True, exist_ok=True)
    out = atlas_dir / "index.html"
    outcome = html.escape(doc["outcome"]["classification"])
    gates = html.escape(json.dumps(doc["gates"], indent=2))
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>CL1 Tier 1 Atlas (Auth CL1)</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 24px; color: #1a1a1a; max-width: 1200px; }}
h1, h2 {{ border-bottom: 1px solid #ddd; padding-bottom: 4px; }}
img {{ max-width: 100%; border: 1px solid #ccc; margin: 8px 0 20px 0; }}
pre {{ background: #f6f8fa; padding: 12px; border-radius: 6px; overflow-x: auto; }}
</style>
</head>
<body>
<h1>CL1 Tier 1 Closed-Loop 2&times;2 Factorial Atlas</h1>
<p><strong>Outcome:</strong> {outcome} | <strong>Authorization:</strong> {html.escape(doc['authorization'])}</p>
<h2>V0 Schematic &amp; V1/V2 Rasters</h2>
<img src="../jaxfne_network_hspice.png" alt="V0 schematic">
<img src="../raster_initial_1000ms.png" alt="V1 initial 1000ms raster">
<img src="../raster_final.png" alt="V2 final 2000-3000ms raster">
<h2>V3 Diagnostics: Dynamics, Realized Charge, 2&times;2 Interactions &amp; Replication</h2>
<img src="../fig1_cl1_dynamics_and_realized_charge.png" alt="Fig 1 dynamics and charge">
<img src="../fig2_cl1_2x2_interactions_and_profiles.png" alt="Fig 2 2x2 interactions">
<img src="../fig3_cl1_currents_bursts_and_split_replication.png" alt="Fig 3 currents bursts replication">
<h2>Verification Gates</h2>
<pre>{gates}</pre>
</body>
</html>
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
