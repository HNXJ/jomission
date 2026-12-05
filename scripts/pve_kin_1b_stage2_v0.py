"""PVE-KIN-1b Stage 2 V0 construction schematic (construct-only, 3-unit column S-M-D).

Writes results/viz/pve_kin_1b_stage2/jaxfne_network_hspice.png.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
site = os.environ.get("JAXFNE_SITE") or "/mnt/d/repos/_work/_temp_jaxfne_351f6048"
sys.path.insert(0, site)
sys.path.insert(0, str(ROOT))

import jaxfne as jtfne  # noqa: E402
if jtfne.__version__ != "0.5.9":
    raise RuntimeError(f"Expected jaxfne 0.5.9, got {jtfne.__version__}")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from jomission.laminar import caminos_stack as cs  # noqa: E402

OUT_PATH = ROOT / "results" / "viz" / "pve_kin_1b_stage2" / "jaxfne_network_hspice.png"


def _construct_info(lay: str, seed: int = 11):
    sizes, rho, p_inter, depth = cs.layout(lay)
    mods = cs.variant(lay)[1]
    p_local = cs.local_p(lay, sizes)
    model, _ = cs.construct(
        seed,
        sizes,
        p_inter,
        p_local,
        tau_sst_e_ms=cs.sst_taus(lay, sizes),
        k_scale=mods.get("k", 1.0),
        deep_size=mods.get("dsz", 1.0),
        gaba_scale=mods.get("gi", 1.0),
        triple_drive=cs.drive_entries(lay, sizes),
        w_scales=mods.get("w"),
        tau_pv_e_ms=cs.pv_e_taus(lay, sizes),
        delay_pv_e_ms=cs.pv_e_delays(lay, sizes),
    )
    return sizes, rho, depth, cs.edge_table(model), p_local


def _box(ax, x: float, y: float, w: float, h: float, text: str, fc: str, ec: str = "#222222", fs: float = 8.0, lw: float = 1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#111111")


def _arrow(ax, x0: float, y0: float, x1: float, y1: float, label: str = "", color: str = "#222222",
           rad: float = 0.0, lx: float = 0.0, ly: float = 0.0, fs: float = 7.1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), connectionstyle=f"arc3,rad={rad}",
                                 arrowstyle="-|>", mutation_scale=11, color=color, lw=1.3))
    if label:
        ax.text((x0 + x1) / 2 + lx, (y0 + y1) / 2 + ly, label, ha="center", va="center", fontsize=fs, color=color,
                zorder=10, bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.92))


def main(out_path: Path = OUT_PATH) -> Path:
    sizes, rho, depth, edges, p_local = _construct_info("e2_3unit_n4000_dens_k1_kd1_sst15", seed=11)
    n_tot = sum(sum(sizes[m].values()) for m in ("S", "M", "D"))

    fig = plt.figure(figsize=(13.6, 7.8), dpi=180)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.45, 0.95], hspace=0.18)
    ax = fig.add_subplot(gs[0])
    ax_tbl = fig.add_subplot(gs[1])
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    ax.add_patch(FancyBboxPatch((0.23, 0.05), 0.50, 0.88, boxstyle="round,pad=0.012", fc="#fafafa", ec="#555555", lw=1.4, ls="--"))
    ax.text(0.48, 0.972, f"Area C Coupled 3-Unit Column (N = {n_tot:,}, ipvM = 0 pA, tau_sst_e = 15 ms; local (+) E, (-) PV/SST w=5 nS)",
            ha="center", va="center", fontsize=8.8, fontweight="bold")

    # Far left: x
    _box(ax, 0.02, 0.40, 0.16, 0.24,
         "x: External Poisson\n560 x 4 Hz (ampa)\nw = 2.5 nS, tau = 2 ms\nE & PV in S, M, D\n(seeds s11..s20)",
         fc="#eef5ff", ec="#1f4e79", fs=7.8)

    # Layers S, M, D (no individual neurons)
    _box(ax, 0.28, 0.72, 0.40, 0.18,
         f"Layer S (depth={depth['S']}, rho={rho['S']}, p_loc={p_local['S']:.4f})\n"
         f"E={sizes['S']['E']:,}, PV={sizes['S']['PV']:,}, SOM={sizes['S']['SOM']:,}  (FROZEN)",
         fc="#eef6ff", ec="#4c72b0", fs=7.8)
    _box(ax, 0.28, 0.41, 0.40, 0.18,
         f"Layer M (depth={depth['M']}, rho={rho['M']}, p_loc={p_local['M']:.4f})\n"
         f"E={sizes['M']['E']:,}, PV={sizes['M']['PV']:,}, SOM={sizes['M']['SOM']:,}  [ARM TARGET: pv_e_M]",
         fc="#fff4e5", ec="#c62828", fs=7.9, lw=1.7)
    _box(ax, 0.28, 0.10, 0.40, 0.18,
         f"Layer D (depth={depth['D']}, rho={rho['D']}, p_loc={p_local['D']:.4f})\n"
         f"E={sizes['D']['E']:,}, PV={sizes['D']['PV']:,}, SOM={sizes['D']['SOM']:,}  (FROZEN)",
         fc="#fdeeee", ec="#c44e52", fs=7.8)

    # Far right: y (3-tier readout)
    _box(ax, 0.79, 0.66, 0.19, 0.22,
         "y1: Tier 1 Spiking\n2 ms counts (S, M, D)\nM_mod(50-80, 50-150)\nP_raw, S/M/D order, coh",
         fc="#f1f8e9", ec="#33691e", fs=7.6)
    _box(ax, 0.79, 0.39, 0.19, 0.22,
         "y2: Tier 2 Unit RWS\n1 ms g_nS -> L- / L+\n(65 g_A -/+ 24.75 g_G)\nUnit S/M/D gamma order",
         fc="#f1f8e9", ec="#558b2f", fs=7.6)
    _box(ax, 0.79, 0.12, 0.19, 0.22,
         "y3: Tier 3 Kernel K\n21 ch (sigma=0.15, 0.20)\ne2_scorer: r_gm, r_ab\nmid_gamma, motif_pass",
         fc="#f1f8e9", ec="#689f38", fs=7.6)

    # Input arrows
    _arrow(ax, 0.18, 0.56, 0.28, 0.81, "(+) ampa", color="#1f4e79", lx=-0.01, ly=0.04)
    _arrow(ax, 0.18, 0.52, 0.28, 0.50, "(+) ampa", color="#1f4e79", ly=0.03)
    _arrow(ax, 0.18, 0.48, 0.28, 0.19, "(+) ampa", color="#1f4e79", lx=-0.01, ly=-0.04)

    # Inter-unit E connections (FF S->M, M->D; FB M->S, D->M)
    sm_e = edges["x_S_M_e_e"] + edges["x_S_M_e_pv"] + edges["x_S_M_e_som"]
    ms_e = edges["x_M_S_e_e"] + edges["x_M_S_e_pv"] + edges["x_M_S_e_som"]
    md_e = edges["x_M_D_e_e"] + edges["x_M_D_e_pv"] + edges["x_M_D_e_som"]
    dm_e = edges["x_D_M_e_e"] + edges["x_D_M_e_pv"] + edges["x_D_M_e_som"]
    _arrow(ax, 0.42, 0.72, 0.42, 0.59, f"(+) FF S->M: {sm_e:,} (w=2/3 nS)", color="#2e7d32", lx=-0.10)
    _arrow(ax, 0.54, 0.59, 0.54, 0.72, f"(+) FB M->S: {ms_e:,} (w=2/3 nS)", color="#1565c0", lx=0.10)
    _arrow(ax, 0.42, 0.41, 0.42, 0.28, f"(+) FF M->D: {md_e:,} (w=2/3 nS)", color="#2e7d32", lx=-0.10)
    _arrow(ax, 0.54, 0.28, 0.54, 0.41, f"(+) FB D->M: {dm_e:,} (w=2/3 nS)", color="#1565c0", lx=0.10)

    # Output arrows
    _arrow(ax, 0.68, 0.80, 0.79, 0.77, "spikes", color="#33691e", ly=0.025)
    _arrow(ax, 0.68, 0.50, 0.79, 0.50, "g_nS", color="#558b2f", ly=0.025)
    _arrow(ax, 0.68, 0.20, 0.79, 0.23, "K * S(f)", color="#689f38", ly=-0.025)

    # Bottom 4-arm table
    ax_tbl.axis("off")
    cols = ["Arm", "Layout (M-only PV->E)", "tau_pve (ms)", "wpeM", "Q (nS*ms)", "Target M_E", "Stage 2 Role"]
    rows_tbl = [
        ["Ref", "e2_3unit_n4000_dens_k1_kd1_sst15", "8.0 (gaba)", "1.000", "40.0", "Baseline", "3-unit reference"],
        ["A2_tau3p0_rm", "..._pveM3p0_wpeM*", "3.0 (gaba_pve)", "pilot-matched", "40.0 * wpeM", "Ref +- 5%", "Top Stage 1 winner"],
        ["A1_tau4p5_Q40", "..._pveM4p5", "4.5 (gaba_pve)", "1.000", "40.0", "Fixed", "Fixed-Q tau=4.5 ms"],
        ["W1_tau8_matchA1", "..._wpeM*", "8.0 (gaba)", "pilot-matched", "40.0 * wpeM", "A1_Q40 +- 5%", "Strength control for A1_Q40"],
    ]
    col_w = [0.13, 0.24, 0.12, 0.11, 0.11, 0.10, 0.19]
    tbl = ax_tbl.table(cellText=rows_tbl, colLabels=cols, colWidths=col_w, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.6)
    tbl.scale(1.0, 1.38)
    for (r, _), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#e0e0e0")
            cell.set_text_props(weight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#fafafa")

    fig.suptitle(
        "PVE-KIN-1b Stage 2 V0 Construction Schematic (construct-only, JaxFNE 0.5.9 351f6048, seed 11)",
        fontsize=11.0, fontweight="bold", y=0.985,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    print(main())
