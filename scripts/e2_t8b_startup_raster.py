"""T8B start-up raster (visualization contract V1 window): 0-1000 ms of each arm, seed 1, from the saved runs.

Usage: python scripts/e2_t8b_startup_raster.py

Additive and retrospective: drawn after the T8B decomposition, from the recorded npz (no simulation). Rows and colours
follow scripts/e2_paper_block.py panel A (modules S, M, D top to bottom; E, PV, SST sampled cells). Writes
results/viz/t8b/V1_t8b_startup_0_1000ms.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_paper_block as pb  # noqa: E402
from e2_t8_atlas import ARMS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results" / "laminar_e2"
OUT = ROOT / "results" / "viz" / "t8b"
T0_MS, T1_MS = 0.0, 1000.0


def draw_raster(ax, rec: dict, arrays: dict) -> None:
    dt = float(rec["dt_ms"])
    y, ticks, labels = 0, [], []
    for m in rec["units"]:
        top = y
        for p in pb.POPS:
            n_row = pb._sample_size(p, int(rec["sizes"][m][p]))
            tt = arrays[f"{m}_{p}_t"] * dt
            cell = arrays[f"{m}_{p}_c"]
            if cell.size and int(cell.max()) >= n_row:
                raise ValueError(f"{m}_{p}: cell index outside the {n_row}-row sample")
            sel = (tt >= T0_MS) & (tt < T1_MS)
            ax.scatter(tt[sel], y + cell[sel], s=0.6, marker="|", linewidths=0.3, color=pb.TYPE_COLOR[p])
            y += n_row
        ticks.append((top + y) / 2)
        labels.append(m)
        y += pb.RASTER_GAP
    ax.set_xlim(T0_MS, T1_MS)
    ax.set_ylim(y - pb.RASTER_GAP, -1)
    ax.set_yticks(ticks, labels)


def onset_fraction(rec: dict, arrays: dict, m: str, p: str, onset_ms: float = 30.0) -> tuple[float, float]:
    """Fraction of sampled cells spiking in [0, onset_ms) and the mean fraction per onset_ms bin over 100-1000 ms."""
    n_row = pb._sample_size(p, int(rec["sizes"][m][p]))
    tt = arrays[f"{m}_{p}_t"] * float(rec["dt_ms"])
    cell = arrays[f"{m}_{p}_c"]
    on = np.unique(cell[tt < onset_ms]).size / n_row
    bins = np.arange(100.0, T1_MS - onset_ms + 1e-9, onset_ms)
    late = float(np.mean([np.unique(cell[(tt >= a) & (tt < a + onset_ms)]).size / n_row for a in bins]))
    return on, late


def main(out: Path = OUT) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, len(ARMS), figsize=(10, 3.6), sharex=True, constrained_layout=True)
    for ax, (arm, name) in zip(axes, ARMS.items()):
        rec, arrays = pb.load_run(RESULTS, f"t8b_{arm}_n4000_s1_T8")
        draw_raster(ax, rec, arrays)
        print(arm, " ".join(f"{m}_{p} {a:.2f}/{b:.2f}" for m in rec["units"] for p in pb.POPS
                            for a, b in [onset_fraction(rec, arrays, m, p)]))
        ax.set_title(f"{name} (vlix, seed 1)", fontsize=7)
        ax.set_xlabel("time (ms)")
    for p in pb.POPS:
        axes[0].scatter([], [], marker="|", color=pb.TYPE_COLOR[p], label=p)
    axes[0].legend(fontsize=6, frameon=False, loc="upper right")
    fig.suptitle("T8B start-up, 0-1000 ms from simulation onset (sampled cells; retrospective, from saved runs)",
                 fontsize=8)
    path = out / "V1_t8b_startup_0_1000ms.png"
    fig.savefig(path, dpi=300)
    return path


if __name__ == "__main__":
    print(main())
