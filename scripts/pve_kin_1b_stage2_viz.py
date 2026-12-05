"""PVE-KIN-1b Stage 2 visualizations: V1 (0-1000 ms), V2 (2000-3000 ms), V3 (atlas HTML + SL/tier figure).

Usage:
  python scripts/pve_kin_1b_stage2_viz.py --stage v1
  python scripts/pve_kin_1b_stage2_viz.py --stage all
"""
from __future__ import annotations

import argparse
import html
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

OUT_ROOT = ROOT / "outputs" / "pve_kin_1b_stage2"
VIZ_DIR = ROOT / "results" / "viz" / "pve_kin_1b_stage2"
SUMMARY_PATH = ROOT / "results" / "pve_kin_1b" / "stage2_summary.json"

MODULES = ("S", "M", "D")
POPS = ("E", "PV", "SOM")
RASTER_SAMPLE = {"E": 200, "PV": 50, "SOM": 50}
TYPE_COLOR = {"E": "#8e24aa", "PV": "#1565c0", "SOM": "#ff9800"}
ARM_ORDER = ("Ref", "A2_tau3p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1")
ARM_COLORS = {
    "Ref": "#222222",
    "A2_tau3p0_rm": "#d95f02",
    "A1_tau4p5_Q40": "#e7298a",
    "W1_tau8_matchA1": "#66a61e",
}


def _load_run(tag: str) -> tuple[dict, dict[str, np.ndarray]]:
    rec = json.loads((OUT_ROOT / f"{tag}.json").read_text(encoding="utf-8"))
    with np.load(OUT_ROOT / f"{tag}.npz") as z:
        arrays = {k: z[k] for k in z.files}
    return rec, arrays


def _draw_raster(ax, rec: dict, arrays: dict[str, np.ndarray], t0_ms: float, t1_ms: float) -> None:
    dt = float(rec["dt_ms"])
    y, ticks, labels = 0, [], []
    for u in MODULES:
        top = y
        for p in POPS:
            n_row = min(RASTER_SAMPLE[p], int(rec["sizes"][u][p]))
            tt = arrays[f"{u}_{p}_t"] * dt
            cell = arrays[f"{u}_{p}_c"]
            sel = (tt >= t0_ms) & (tt < t1_ms)
            ax.scatter(tt[sel], y + cell[sel], s=0.6, marker="|", linewidths=0.3, color=TYPE_COLOR[p])
            y += n_row
        ticks.append((top + y) / 2.0)
        labels.append(u)
        y += 12
    ax.set_xlim(t0_ms, t1_ms)
    ax.set_ylim(y - 12, -1)
    ax.set_yticks(ticks, labels, fontsize=8, fontweight="bold")


def make_v1() -> Path:
    arms = ("Ref", "A2_tau3p0_rm", "A1_tau4p5_Q40")
    fig, axes = plt.subplots(1, len(arms), figsize=(12.0, 5.2), sharex=True, sharey=True, constrained_layout=True)
    for ax, arm in zip(axes, arms):
        rec, arr = _load_run(f"pve_kin1b_s2_{arm}_s11")
        _draw_raster(ax, rec, arr, 0.0, 1000.0)
        ax.set_title(f"{arm} (s11, 0-1000 ms)", fontsize=8.5, fontweight="bold")
        ax.set_xlabel("time (ms)", fontsize=8)
    for p in POPS:
        axes[0].scatter([], [], marker="|", color=TYPE_COLOR[p], label=p)
    axes[0].legend(fontsize=7, frameon=False, loc="upper right")
    fig.suptitle("PVE-KIN-1b Stage 2 V1 Initial 1000 ms Raster (S/M/D, seed 11, E=200/PV=50/SOM=50 per module)",
                 fontsize=10, fontweight="bold")
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    out = VIZ_DIR / "raster_initial_1000ms.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def make_v2() -> Path:
    fig, axes = plt.subplots(1, len(ARM_ORDER), figsize=(14.0, 5.2), sharex=True, sharey=True, constrained_layout=True)
    for ax, arm in zip(axes, ARM_ORDER):
        rec, arr = _load_run(f"pve_kin1b_s2_{arm}_s11")
        _draw_raster(ax, rec, arr, 2000.0, 3000.0)
        ax.set_title(f"{arm} (s11, 2000-3000 ms)", fontsize=8.5, fontweight="bold")
        ax.set_xlabel("time (ms)", fontsize=8)
    for p in POPS:
        axes[0].scatter([], [], marker="|", color=TYPE_COLOR[p], label=p)
    axes[0].legend(fontsize=7, frameon=False, loc="upper right")
    fig.suptitle("PVE-KIN-1b Stage 2 V2 Post-Discard 1000 ms Raster Across All 4 Arms (S/M/D, seed 11, 2000-3000 ms)",
                 fontsize=10, fontweight="bold")
    out = VIZ_DIR / "raster_final.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def make_v3() -> tuple[Path, Path]:
    doc = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    atlas_dir = VIZ_DIR / "atlas"
    atlas_dir.mkdir(parents=True, exist_ok=True)

    ext = [float(sc.F[0]), float(sc.F[-1]), float(mf.CHANNELS[-1]), float(mf.CHANNELS[0])]
    fig = plt.figure(figsize=(14.5, 7.2), constrained_layout=True)
    gs = fig.add_gridspec(2, 5, height_ratios=[1.15, 1.0])

    # Top row: Observed PROTO + 4 arm seed-mean 21x150 SL maps (L-, sigma=0.15)
    panels = [("Observed\n(11-area mean)", sc.PROTO)]
    for arm in ARM_ORDER:
        t3 = doc["arms"][arm]["tier3_Lminus_s015"]
        R = np.asarray(doc["arms"][arm]["mean_R_Lminus_s015"], dtype=float)
        panels.append((f"{arm}\nr_gm={t3['mean_r_gm_150']:.3f}, r_ab={t3['mean_r_ab_150']:.3f}\nmid_gm={t3['mean_mid_gamma_150']:.3f}", R))
    im = None
    for j, (ttl, R) in enumerate(panels):
        ax = fig.add_subplot(gs[0, j])
        im = ax.imshow(R, aspect="auto", cmap="viridis", vmin=0, vmax=1, extent=ext)
        ax.set_title(ttl, fontsize=7.5, fontweight="bold")
        ax.set_xlabel("frequency (Hz)", fontsize=7)
        if j == 0:
            ax.set_ylabel("depth rel. mid-L4", fontsize=7)
    fig.colorbar(im, ax=[fig.axes[-1]], shrink=0.85, label="rel. power")

    # Bottom-left (cols 0..1): Tier 1 vs Tier 2 L- vs Tier 2 L+ M/max(S,M,D) or S/M/D gamma rel power (50-80 Hz)
    ax_t = fig.add_subplot(gs[1, :2])
    x = np.arange(len(ARM_ORDER))
    w = 0.25
    t1 = [doc["arms"][a]["tier1a_M_rel_50_80_mean"] for a in ARM_ORDER]
    t2m = [doc["arms"][a]["tier2_Lminus_M_rel_50_80_mean"] for a in ARM_ORDER]
    t2p = [doc["arms"][a]["tier2_Lplus_M_rel_50_80_mean"] for a in ARM_ORDER]
    ax_t.bar(x - w, t1, width=w, label="Tier 1a Spikes (M / max)", color="#7b1fa2")
    ax_t.bar(x, t2m, width=w, label="Tier 2 RWS L- (M / max)", color="#1976d2")
    ax_t.bar(x + w, t2p, width=w, label="Tier 2 RWS L+ (M / max)", color="#388e3c")
    ax_t.axhline(1.0, color="#555555", lw=0.8, ls="--")
    ax_t.set_ylim(0.0, 1.26)
    ax_t.set_xticks(x, ARM_ORDER, rotation=15, ha="right", fontsize=7.5)
    ax_t.set_ylabel("M / max(S, M, D) in 50-80 Hz")
    ax_t.set_title("Tier 1 Spiking vs. Tier 2 Unit RWS (50-80 Hz)")
    ax_t.legend(fontsize=6.8, frameon=False, loc="upper left", ncol=2)

    # Bottom-middle (cols 2..3): Primary contrasts on r_gm (L-, s=0.15) & M_mod(50-80)
    ax_c = fig.add_subplot(gs[1, 2:4])
    contrasts = doc["contrasts"]
    clabs = [c["label"] for c in contrasts]
    cx = np.arange(len(contrasts))
    dr_gm = [c["r_gm_150_Lminus_s015"]["mean_diff"] for c in contrasts]
    dr_ab = [c["r_ab_150_Lminus_s015"]["mean_diff"] for c in contrasts]
    ax_c.axhline(0.0, color="#555555", lw=0.8, ls="--")
    ax_c.axhline(0.15, color="#c62828", lw=0.9, ls=":", label="+0.15 Delta r_gm threshold")
    ax_c.bar(cx - 0.16, dr_gm, width=0.30, label="Delta r_gm (50-150 Hz)", color="#d95f02")
    ax_c.bar(cx + 0.16, dr_ab, width=0.30, label="Delta r_ab (10-30 Hz)", color="#1b9e77")
    ax_c.set_xticks(cx, clabs, rotation=15, ha="right", fontsize=7.2)
    ax_c.set_ylabel("Mean Paired Delta (r)")
    ax_c.set_title("Primary Contrasts: Kernel-K r_gm vs. r_ab (L-, s=0.15)")
    ax_c.legend(fontsize=6.8, frameon=False, loc="best")

    # Bottom-right (col 4): RWS sign & sigma sensitivity on r_gm (50-150 Hz)
    ax_s = fig.add_subplot(gs[1, 4])
    for key, lab, col in (
        ("tier3_Lminus_s015", "L-, s=0.15", "#d95f02"),
        ("tier3_Lminus_s020", "L-, s=0.20", "#e7298a"),
        ("tier3_Lplus_s015", "L+, s=0.15", "#1565c0"),
        ("tier3_Lplus_s020", "L+, s=0.20", "#66a61e"),
    ):
        vals = [doc["arms"][a][key]["mean_r_gm_150"] for a in ARM_ORDER]
        ax_s.plot(x, vals, marker="o", ms=4, lw=1.3, label=lab, color=col)
    ax_s.axhline(0.6, color="#c62828", lw=0.8, ls=":")
    ax_s.set_xticks(x, ARM_ORDER, rotation=20, ha="right", fontsize=6.8)
    ax_s.set_ylabel("Mean r_gm (50-150 Hz)")
    ax_s.set_title("RWS Sign & Sigma Sensitivity")
    ax_s.legend(fontsize=6.2, frameon=False, loc="best")

    fig.suptitle(f"PVE-KIN-1b Stage 2 Outcome: {doc['outcome']['classification']} (n=10 paired seeds s11..s20)",
                 fontsize=10.5, fontweight="bold")
    png_path = atlas_dir / "stage2_slm_and_tiers.png"
    fig.savefig(png_path, dpi=200)
    plt.close(fig)

    rows_html = []
    for c in contrasts:
        rg = c["r_gm_150_Lminus_s015"]
        mm = c["m_mod_50_80_db"]
        rows_html.append(
            f"<tr><td>{html.escape(c['label'])}</td><td>{mm['mean_diff']:+.3f} dB (p_H={mm['p_holm']:.4f})</td>"
            f"<td>{rg['mean_diff']:+.4f} (p_H={rg['p_holm']:.4f})</td>"
            f"<td>{c['r_ab_150_Lminus_s015']['mean_diff']:+.4f}</td>"
            f"<td>{c['mid_gamma_150_Lminus_s015']['mean_diff']:+.4f}</td></tr>"
        )
    html_text = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>PVE-KIN-1b Stage 2 Atlas</title>"
        "<style>body{font-family:sans-serif;max-width:1150px;margin:24px auto;line-height:1.4}"
        "table{border-collapse:collapse;width:100%;margin:14px 0}th,td{border:1px solid #ccc;padding:6px 8px;text-align:center}"
        "th{background:#f2f2f2}img{max-width:100%;border:1px solid #ddd;margin:8px 0}</style></head><body>"
        f"<h1>PVE-KIN-1b Stage 2 Outcome: {html.escape(doc['outcome']['classification'])}</h1>"
        f"<p>Engine: jaxfne {html.escape(doc['provenance']['jaxfne_version'])} ({html.escape(doc['provenance']['edge_delivery'])}), "
        f"n={doc['n_seeds']} paired seeds (s11..s20).</p>"
        "<table><tr><th>Contrast</th><th>Tier 1 M_E Delta M_mod(50-80)</th><th>Tier 3 Delta r_gm (L-, s=0.15)</th>"
        "<th>Tier 3 Delta r_ab</th><th>Tier 3 Delta mid_gamma</th></tr>"
        + "".join(rows_html)
        + "</table>"
        "<h2>V3 Summary Figure</h2><img src='stage2_slm_and_tiers.png'>"
        "<h2>V0 Construction Schematic</h2><img src='../jaxfne_network_hspice.png'>"
        "<h2>V1 Initial 1000 ms Raster</h2><img src='../raster_initial_1000ms.png'>"
        "<h2>V2 Final Raster (2000-3000 ms)</h2><img src='../raster_final.png'>"
        "</body></html>\n"
    )
    html_path = atlas_dir / "index.html"
    html_path.write_text(html_text, encoding="utf-8")
    return html_path, png_path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("v1", "all"), required=True)
    args = ap.parse_args()
    if args.stage == "v1":
        print(make_v1())
    else:
        print(make_v1())
        print(make_v2())
        h, p = make_v3()
        print(h)
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
