"""PVE-KIN-1 Stage 1 V0 construction schematic (construct-only, before any simulation).

Writes results/viz/pve_kin_1/jaxfne_network_hspice.png.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if os.environ.get("JAXFNE_SITE"):
    sys.path.insert(0, os.environ["JAXFNE_SITE"])
sys.path.insert(0, str(ROOT))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from jomission.laminar import caminos_stack as cs  # noqa: E402

OUT_PATH = ROOT / "results" / "viz" / "pve_kin_1" / "jaxfne_network_hspice.png"


def _construct_info(lay: str, seed: int = 11) -> tuple[dict[str, dict[str, int]], dict[str, int], dict[str, float]]:
    sizes, _, p_inter, _ = cs.layout(lay)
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
    return sizes, cs.edge_table(model), p_local


def _box(ax, x: float, y: float, w: float, h: float, text: str, fc: str, ec: str = "#222222", fs: float = 8.0, lw: float = 1.2):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012", fc=fc, ec=ec, lw=lw)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color="#111111")


def _arrow(ax, x0: float, y0: float, x1: float, y1: float, label: str = "", color: str = "#222222",
           rad: float = 0.0, lx: float = 0.0, ly: float = 0.0, fs: float = 7.2, ls: str = "-"):
    arr = FancyArrowPatch(
        (x0, y0), (x1, y1),
        connectionstyle=f"arc3,rad={rad}",
        arrowstyle="-|>", mutation_scale=11, color=color, lw=1.3, linestyle=ls,
    )
    ax.add_patch(arr)
    if label:
        mx = (x0 + x1) / 2 + lx
        my = (y0 + y1) / 2 + ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs, color=color,
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.88))


def main(out_path: Path = OUT_PATH) -> Path:
    sizes_ref, edges_ref, p_loc_ref = _construct_info("m_iso_kd1_sst15", seed=11)
    _, edges_a1, _ = _construct_info("m_iso_kd1_sst15_pveM4p5", seed=11)
    assert edges_ref == edges_a1

    fig = plt.figure(figsize=(13.5, 7.6), dpi=180)
    gs = fig.add_gridspec(2, 1, height_ratios=[2.35, 1.0], hspace=0.18)
    ax = fig.add_subplot(gs[0])
    ax_tbl = fig.add_subplot(gs[1])

    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Outer Area C / Layer M container
    outer = FancyBboxPatch((0.22, 0.06), 0.56, 0.87, boxstyle="round,pad=0.015", fc="#fafafa", ec="#555555", lw=1.4, ls="--")
    ax.add_patch(outer)
    ax.text(0.50, 0.96,
            f"Area C / Layer M (m_iso_kd1_sst15): N = 4,356  |  rho = 1.0  |  p_local = {p_loc_ref['M']:.6f}  |  no inter-unit S/D edges",
            ha="center", va="center", fontsize=9.0, fontweight="bold", color="#222222")

    # Far left: x (external inputs)
    _box(ax, 0.02, 0.63, 0.16, 0.20,
         "x: External Poisson\n560 x 4 Hz (ampa)\nw = 2.5 nS, tau = 2 ms\nE and PV cells\n(seed = s11..s20)",
         fc="#eef5ff", ec="#1f4e79", fs=7.8)
    _box(ax, 0.02, 0.20, 0.16, 0.17,
         "x_ctrl: Tonic ipvM\n(tensor_triple_drive)\nPV cells only [pA]\npilot-matched +-5% M_E",
         fc="#eef5ff", ec="#1565c0", fs=7.8)

    # Populations inside Layer M (no individual neurons)
    m_sz = sizes_ref["M"]
    _box(ax, 0.28, 0.61, 0.18, 0.18,
         f"E Population\nN_E = {m_sz['E']:,}\nAdEx (C=200 pF, gL=10 nS)\nVT=-50 mV, b=50 pA",
         fc="#f3e5f5", ec="#8e24aa", fs=8.0, lw=1.5)
    _box(ax, 0.54, 0.61, 0.18, 0.18,
         f"PV Population\nN_PV = {m_sz['PV']:,}\nAdEx (Delta=0.5 mV)\na=0 nS, b=0 pA",
         fc="#e3f2fd", ec="#1565c0", fs=8.0, lw=1.5)
    _box(ax, 0.54, 0.17, 0.18, 0.18,
         f"SOM (SST) Population\nN_SOM = {m_sz['SOM']:,}\nAdEx (EL=-55 mV)\na=4 nS, b=80 pA",
         fc="#fff3e0", ec="#ef6c00", fs=8.0, lw=1.5)

    # Far right: y (outputs / estimands)
    _box(ax, 0.82, 0.56, 0.16, 0.26,
         "y: Spike Output\n2 ms binned M_E rate\n(2.0-8.0 s post-discard)\nWelch spectrum (1-150 Hz)\nPrimary: M_mod(50-80 Hz)",
         fc="#f1f8e9", ec="#33691e", fs=7.8)
    _box(ax, 0.82, 0.19, 0.16, 0.22,
         "y_aux: Secondary\nM_mod(50-150 Hz)\nE+PV+SOM spectra\nPoisson excess & 1/f dB\ng_nS LFP proxy (V=-65 mV)",
         fc="#f1f8e9", ec="#558b2f", fs=7.6)

    # External input arrows
    _arrow(ax, 0.18, 0.72, 0.28, 0.72, "(+) ampa", color="#1f4e79", ly=0.025)
    _arrow(ax, 0.18, 0.78, 0.58, 0.79, "(+) ampa", color="#1f4e79", rad=-0.26, lx=0.14, ly=0.075)
    _arrow(ax, 0.18, 0.24, 0.60, 0.61, "ipvM [pA]", color="#1565c0", rad=0.22, lx=-0.16, ly=-0.16)

    # Within-module recurrent arrows with exact edge counts
    # E -> E
    _arrow(ax, 0.32, 0.79, 0.42, 0.79,
           f"(+) e_e_M: {edges_ref['e_e_M']:,}\nampa 2 ms, w=2.0 nS, d=2 ms",
           color="#2e7d32", rad=-0.45, ly=0.075, fs=7.0)
    # E -> PV
    _arrow(ax, 0.46, 0.73, 0.54, 0.73,
           f"(+) e_pv_M: {edges_ref['e_pv_M']:,}\nampa 2 ms, w=3.0 nS",
           color="#2e7d32", ly=0.04, fs=7.0)
    # PV -> E (experimental target)
    _arrow(ax, 0.54, 0.66, 0.46, 0.66,
           f"(-) pv_e_M: {edges_ref['pv_e_M']:,} [ARM TARGET]\ngaba/gaba_pve: tau, w, d varied",
           color="#c62828", ly=-0.055, fs=7.1)
    # PV -> PV
    _arrow(ax, 0.68, 0.79, 0.72, 0.68,
           f"(-) pv_pv_M: {edges_ref['pv_pv_M']:,}\ngaba 8 ms, w=5.0 nS",
           color="#1565c0", rad=-0.55, lx=0.04, ly=0.05, fs=6.8)
    # E -> SOM
    _arrow(ax, 0.41, 0.61, 0.54, 0.30,
           f"(+) e_sst_M: {edges_ref['e_sst_M']:,}\nampa 2 ms, w=3.0 nS",
           color="#2e7d32", rad=0.14, lx=-0.03, ly=0.03, fs=7.0)
    # SOM -> E
    _arrow(ax, 0.54, 0.24, 0.35, 0.61,
           f"(-) sst_e_M: {edges_ref['sst_e_M']:,}\ngaba_sst 15 ms, w=2.667 nS",
           color="#ef6c00", rad=-0.16, lx=-0.06, ly=-0.04, fs=7.0)
    # SOM -> PV
    _arrow(ax, 0.63, 0.35, 0.63, 0.61,
           f"(-) sst_pv_M: {edges_ref['sst_pv_M']:,}\ngaba 8 ms, w=5.0 nS",
           color="#ef6c00", lx=0.075, fs=6.9)

    # Output arrows (route M_E spikes cleanly around PV box)
    _arrow(ax, 0.46, 0.62, 0.82, 0.62, "M_E spikes", color="#33691e", rad=0.24, lx=0.12, ly=-0.09)
    _arrow(ax, 0.72, 0.26, 0.82, 0.28, "E+PV+SOM / g_nS", color="#558b2f", ly=0.03)

    # Bottom arm specification table
    ax_tbl.axis("off")
    cols = ["Arm", "Layout", "PV->E tau (ms)", "PV->E w (nS)", "Q = w*tau (nS*ms)", "Delay (ms)", "Role"]
    rows_tbl = [
        ["Ref_isoM", "m_iso_kd1_sst15", "8.0 (gaba)", "5.000", "40.0", "2.0", "Paired reference"],
        ["A1_tau4p5_Q40", "..._pveM4p5_ipvM*", "4.5 (gaba_pve)", "8.889", "40.0", "2.0", "Herrera tau at fixed Q"],
        ["A2_tau3p0_Q40", "..._pveM3p0_ipvM*", "3.0 (gaba_pve)", "13.333", "40.0", "2.0", "Faster decay at fixed Q"],
        ["W1_tau8_Q22p5", "..._wpeM0p5625_ipvM*", "8.0 (gaba)", "2.8125", "22.5", "2.0", "Inhibitory strength Q control"],
        ["C1_delay1p0", "..._dpveM1p0_ipvM*", "8.0 (gaba)", "5.000", "40.0", "1.0", "Synaptic latency (0.96 ms)"],
        ["B0_pv_ctrl", "..._ipvM*", "8.0 (gaba)", "5.000", "40.0", "2.0", "Max |ipvM| PV-drive control"],
    ]
    col_w = [0.13, 0.19, 0.12, 0.10, 0.13, 0.09, 0.24]
    tbl = ax_tbl.table(cellText=rows_tbl, colLabels=cols, colWidths=col_w, loc="center", cellLoc="center")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.6)
    tbl.scale(1.0, 1.32)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor("#e0e0e0")
            cell.set_text_props(weight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#fafafa")

    fig.suptitle(
        "PVE-KIN-1 Stage 1 V0 Construction Schematic (construct-only, JaxFNE 0.5.9 351f6048, seed 11)",
        fontsize=11.0, fontweight="bold", y=0.975,
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    print(main())
