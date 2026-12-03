"""EPH-1 V3 atlas at the stage B STOP: descriptive, reads results/laminar_e2/eph1_stage_b.json only, chooses no rule.

Usage: python scripts/eph1_stageb_atlas.py OUT_PNG
Left: per-seed log a_u (alpha = 3 vs off, paired seeds) per module with the sealed interval at level 1 - 0.0125.
Right: alpha = 1 seed-1 field p99 |dE| per module against the sealed in vivo band.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STAGE_B = ROOT / "results" / "laminar_e2" / "eph1_stage_b.json"
MODULES = ("S", "M", "D")


def main(out: Path) -> Path:
    b = json.loads(STAGE_B.read_text())
    pc, fc = b["positive_control"], b["field_check"]["result"]
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(7, 3), constrained_layout=True)
    for i, m in enumerate(MODULES):
        ys = [pc["log_a"][s][m] for s in sorted(pc["log_a"], key=int)]
        ax0.scatter([i + (j - 4.5) * 0.03 for j in range(len(ys))], ys, s=8, color="0.4")
        mean, lo, hi = pc["result"]["ci"][m]
        ax0.errorbar(i + 0.25, mean, yerr=[[mean - lo], [hi - mean]], fmt="o", color="k", capsize=3)
    ax0.axhline(0, color="0.7", lw=0.8)
    ax0.set_xticks(range(len(MODULES)), MODULES)
    ax0.set_ylabel("log a_u (alpha 3 vs off)")
    ax0.set_title(f"positive control, n = {pc['result']['n_free']}, level 1 - {pc['result']['alpha_per_test']}", fontsize=8)
    p99 = fc["p99_abs_dev_mV_per_mm"]
    lo_b, hi_b = fc["band_mV_per_mm"]
    ax1.bar(MODULES, [p99[m] for m in MODULES], color="0.5")
    ax1.axhspan(lo_b, hi_b, color="C0", alpha=0.12, label="sealed band")
    ax1.set_yscale("log")
    ax1.set_ylabel("p99 |field dev| (mV/mm)")
    ax1.set_title(f"field check, {fc['tag']}", fontsize=8)
    ax1.legend(fontsize=7, frameon=False)
    fig.suptitle(f"EPH-1 stage B: {'; '.join(b['stops'])}", fontsize=9)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=300)
    print(out)
    return out


if __name__ == "__main__":
    main(Path(sys.argv[1]))
