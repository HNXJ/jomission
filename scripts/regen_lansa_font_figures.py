#!/usr/bin/env python3
"""D7: Regenerate only the 3 font-deficient figures into results/viz/paper_fonts_2026-12-04/ with >= 6.5 pt at print width."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_csd as csd  # noqa: E402
import e2_paper_block as pb  # noqa: E402

OUT_DIR = ROOT / "results" / "viz" / "paper_fonts_2026-12-04"
TAG = "sw_n4000_dens_k1_kd1_sst15_s1_T8"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # 1 & 2: Fig 2 (block) and Fig S3 (V0 architecture) at exact print width 6.7677 in, TEXT_PT=7.0 (min 6.5 pt)
    pb.FIG_W = 6.7677
    pb.TEXT_PT = 7.0
    pb.LABEL_PT = 7.5
    det_path = ROOT / "results" / "viz" / "paper_w3" / f"{TAG}_details.json"
    det = json.loads(det_path.read_text(encoding="utf-8"))
    rec = json.loads((ROOT / "results" / "laminar_e2" / f"{TAG}.json").read_text(encoding="utf-8"))
    import numpy as np
    npz = np.load(ROOT / "results" / "laminar_e2" / f"{TAG}.npz")

    pb.draw_v0(det, OUT_DIR / f"{TAG}_V0_architecture.png")
    pb.draw_block(rec, npz, pb.ms.PROTO, 2.0, OUT_DIR / f"{TAG}_block.png", TAG)

    # 3: Fig 8 (CSD) at exact print width 6.7677 in, FONT_PT=7.5 (min 6.5 pt)
    csd.FIGSIZE_IN = (6.7677, 4.6)
    csd.FONT_PT = 7.5
    csd.main([TAG, "--out-dir", str(OUT_DIR)])
    npz_aux = OUT_DIR / f"{TAG}_csd.npz"
    if npz_aux.exists():
        npz_aux.unlink()

    print("REGEN_FONTS_PASS:", sorted(p.name for p in OUT_DIR.glob("*.png")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
