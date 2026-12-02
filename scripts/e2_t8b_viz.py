"""SEAL_T8B V3: seed-mean SL map atlas of the five vlix arms, and per control arm the map R, the gain-null map and W.

Usage: python scripts/e2_t8b_viz.py

Writes results/viz/t8b/V3_t8b_atlas.png (observed map beside the seed-mean scorer map R of each arm; titles give seed
means of r_ab, r_gm, r_proto from the verdicts) and results/viz/t8b/V3_t8b_decomposition.png (one row per control arm:
seed-mean R of the control, seed-mean R of the source-amplitude null built from that seed's ref, and seed-mean W(c) of
ref, control and null). Spectra, null and W come from scripts/e2_t8a.py, so the figure shows the values in
t8b_summary.json. Layout as scripts/e2_t8_atlas.py, which stays unchanged because paper receipts cite its lines.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import e2_t8a as t8a  # noqa: E402
from e2_t8_atlas import ARMS, SEEDS  # noqa: E402

PREFIX = "t8b"
OUT = Path(__file__).resolve().parents[1] / "results" / "viz" / PREFIX


def tag(arm: str, s: int) -> str:
    return f"{PREFIX}_{arm}_n4000_s{s}_T8"


def seed_spectra(arm: str, d: Path = mf.D) -> tuple[list[np.ndarray], np.ndarray]:
    out, K = [], None
    for s in SEEDS:
        x, dt, disc, _, K, _ = t8a.load_x(tag(arm, s), d)
        out.append(t8a.spectra(x, dt, disc))
    return out, K


def verdict_means(arm: str, d: Path = mf.D) -> dict[str, float]:
    vs = [json.loads((d / f"{tag(arm, s)}_verdict.json").read_text(encoding="utf-8")) for s in SEEDS]
    return {k: float(np.mean([v[k] for v in vs])) for k in ("r_ab", "r_gm", "r_proto")}


def main(out: Path = OUT) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "Arial", "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6,
                         "ytick.labelsize": 6})
    ext = [float(sc.F[0]), float(sc.F[-1]), float(mf.CHANNELS[-1]), float(mf.CHANNELS[0])]
    S = {a: seed_spectra(a) for a in ARMS}
    K = S["ref"][1]

    fig, axes = plt.subplots(2, 3, figsize=(6.8, 3.6), sharex=True, sharey=True, constrained_layout=True)
    panels = [("observed, 11-area mean", sc.PROTO)]
    for a, name in ARMS.items():
        m = verdict_means(a)
        R = np.mean([sc.rp_map(x, K) for x in S[a][0]], axis=0)
        panels.append((f"{name} (vlix)\nab {m['r_ab']:.2f}, gm {m['r_gm']:.2f}, r {m['r_proto']:.2f}", R))
    for ax, (title, R), letter in zip(axes.flat, panels, "ABCDEF"):
        im = ax.imshow(R, aspect="auto", cmap="viridis", vmin=0, vmax=1, extent=ext)
        ax.set_title(title, fontsize=6.5)
        ax.text(-0.12, 1.08, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")
    for ax in axes[:, 0]:
        ax.set_ylabel("depth rel. mid-L4")
    for ax in axes[-1]:
        ax.set_xlabel("frequency (Hz)")
    fig.colorbar(im, ax=axes, shrink=0.6, label="relative power\n(P / max over depth)")
    p1 = out / f"V3_{PREFIX}_atlas.png"
    fig.savefig(p1, dpi=300)
    plt.close(fig)

    controls = [a for a in ARMS if a != "ref"]
    fig, axes = plt.subplots(len(controls), 3, figsize=(6.8, 7.6), constrained_layout=True,
                             gridspec_kw={"width_ratios": [1, 1, 0.8]})
    for i, a in enumerate(controls):
        Rc, Rn, Wr, Wc, Wn = [], [], [], [], []
        for s_ref, s_c in zip(S["ref"][0], S[a][0]):
            _, s_null, _ = t8a.gain_null(s_ref, s_c)
            Rc.append(sc.rp_map(s_c, K))
            Rn.append(sc.rp_map(s_null, K))
            Wr.append(t8a.measures(s_ref, K)["W"])
            Wc.append(t8a.measures(s_c, K)["W"])
            Wn.append(t8a.measures(s_null, K)["W"])
        for j, (R, ttl) in enumerate(((np.mean(Rc, axis=0), "control R"), (np.mean(Rn, axis=0), "gain-null R"))):
            ax = axes[i, j]
            im = ax.imshow(R, aspect="auto", cmap="viridis", vmin=0, vmax=1, extent=ext)
            ax.set_title(f"{ARMS[a]}: {ttl}", fontsize=6.5)
            ax.set_ylabel("depth rel. mid-L4")
        ax = axes[i, 2]
        for W, lab, st in ((Wr, "ref", "k-"), (Wc, "control", "C3-"), (Wn, "gain null", "C0--")):
            ax.plot(np.mean(W, axis=0), mf.CHANNELS, st, lw=1, label=lab)
        ax.invert_yaxis()
        ax.set_title(f"{ARMS[a]}: W(c)", fontsize=6.5)
        ax.set_xlabel("log(P ab / P gm)")
        if i == 0:
            ax.legend(fontsize=5.5, frameon=False)
        for j, letter in enumerate("ABC"):
            axes[i, j].text(-0.14, 1.06, f"{letter}{i + 1}", transform=axes[i, j].transAxes, fontsize=8,
                            fontweight="bold", va="bottom")
    for ax in axes[-1, :2]:
        ax.set_xlabel("frequency (Hz)")
    fig.colorbar(im, ax=axes[:, :2], shrink=0.4, label="relative power\n(P / max over depth)")
    p2 = out / f"V3_{PREFIX}_decomposition.png"
    fig.savefig(p2, dpi=300)
    plt.close(fig)
    return [p1, p2]


if __name__ == "__main__":
    print(*main(), sep="\n")
