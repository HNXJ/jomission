"""EPH-1 V1/V2 rasters (spec section 5, visualization contract): 0-1000 ms of one saved run, sampled cells.

Usage: python scripts/eph1_raster.py TAG OUT_PNG [T0_MS T1_MS]
Rows and colours as scripts/e2_t8b_startup_raster.py (modules S, M, D top to bottom; E, PV, SST sampled cells).
Draws from the run's npz only; reads no score.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_paper_block as pb  # noqa: E402
import e2_t8b_startup_raster as sr  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results" / "laminar_e2"


def main(tag: str, out: Path, t0: float = 0.0, t1: float = 1000.0) -> Path:
    sr.T0_MS, sr.T1_MS = t0, t1
    rec, arrays = pb.load_run(RESULTS, tag)
    fig, ax = plt.subplots(figsize=(5, 3.6), constrained_layout=True)
    sr.draw_raster(ax, rec, arrays)
    for p in pb.POPS:
        ax.scatter([], [], marker="|", color=pb.TYPE_COLOR[p], label=p)
    ax.legend(fontsize=6, frameon=False, loc="upper right")
    ax.set_xlabel("time (ms)")
    ax.set_title(f"{tag}, {t0:.0f}-{t1:.0f} ms (sampled cells)", fontsize=7)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=300)
    print(out)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (2, 4):
        raise SystemExit(__doc__)
    main(a[0], Path(a[1]), *(float(x) for x in a[2:]))
