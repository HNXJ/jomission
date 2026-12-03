"""Resolve the EPH-1 depth axis against `laminar_bounds` in LANSA_processed_cyto.mat (pre-seal record, falsifier).

Usage: python scripts/eph1_laminar_bounds_check.py <LANSA_processed_cyto.mat> <OUT_JSON>
Checks the file's SHA-256 against the import digest in docs/laminar_motif/data/lansa_density_X.json, then per area:
span = last - first boundary (1 means a true proportion of thickness, reading A; first = -0.6 and last = +0.4 in
every area means a stretch, reading B), f = -(first boundary) = fraction of thickness above mid-L4. f is averaged over
the granular areas (PMD excluded, never zero-filled). Pia and white-matter z at T = 1750 um are compared with the
declared slab outer bounds (+1050, -700 um). Exit 0 when the checks ran; 1 on a digest, shape or reading failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import scipy.io as sio

ROOT = Path(__file__).resolve().parents[1]
T_UM = 1750.0  # spec section 4
DECLARED_OUTER = {"S_outer_um": 1050.0, "D_outer_um": -700.0}  # spec section 4 slab row, clipped at -0.6 and +0.4
AGRANULAR = {"PMD"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mat", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    raw = a.mat.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    want = json.loads((ROOT / "docs/laminar_motif/data/lansa_density_X.json").read_text(encoding="utf-8"))["source"]["sha256"]
    if sha != want:
        print("FAIL digest", sha, "!=", want)
        return 1
    c = sio.loadmat(a.mat)
    areas = [str(x[0]) for x in c["included_areas"][0]]
    bounds = {ar: np.asarray(b, dtype=float).ravel() for ar, b in zip(areas, c["laminar_bounds"][0])}
    if len(areas) != 11 or any(b.size not in (4, 7) for b in bounds.values()):
        print("FAIL shape", {k: v.size for k, v in bounds.items()})
        return 1
    per = {}
    for ar, b in bounds.items():
        per[ar] = {"bounds": b.tolist(), "first": float(b[0]), "last": float(b[-1]),
                   "span": float(b[-1] - b[0]), "f": float(-b[0]), "granular": ar not in AGRANULAR}
    spans = np.array([p["span"] for p in per.values()])
    stretched = all(np.isclose(p["first"], -0.6, atol=1e-9) and np.isclose(p["last"], 0.4, atol=1e-9)
                    for p in per.values())
    proportion = bool(np.allclose(spans, 1.0, atol=1e-6))
    if not proportion:  # both readings have span 1; B also pins every area to -0.6 and +0.4
        print("FAIL reading undecided: spans", spans.min(), spans.max(), "stretched", stretched)
        return 1
    fg = np.array([p["f"] for p in per.values() if p["granular"]])
    f_mean = float(fg.mean())
    out = {
        "schema": "jomission.eph1_laminar_bounds.v1",
        "source": {"file": a.mat.name, "sha256": sha, "bytes": len(raw), "digest_matches_import": True},
        "reading": "B (stretch)" if stretched else "A (true proportion of thickness, no stretch)",
        "span_min": float(spans.min()), "span_max": float(spans.max()),
        "areas": per,
        "f_granular": {"n": int(fg.size), "mean": f_mean, "sd": float(fg.std(ddof=1)),
                       "min": float(fg.min()), "max": float(fg.max()), "median": float(np.median(fg))},
        "T_um": T_UM,
        "pia_z_um_at_f_mean": f_mean * T_UM,
        "wm_z_um_at_f_mean": -(1.0 - f_mean) * T_UM,
        "declared": DECLARED_OUTER,
        "delta_S_outer_um": f_mean * T_UM - DECLARED_OUTER["S_outer_um"],
        "delta_D_outer_um": -(1.0 - f_mean) * T_UM - DECLARED_OUTER["D_outer_um"],
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print("reading", out["reading"], "span", out["span_min"], out["span_max"])
    print("f granular mean %.6f sd %.6f n %d; pia z %.2f um, wm z %.2f um; delta S %.2f, D %.2f um" % (
        f_mean, out["f_granular"]["sd"], fg.size, out["pia_z_um_at_f_mean"], out["wm_z_um_at_f_mean"],
        out["delta_S_outer_um"], out["delta_D_outer_um"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
