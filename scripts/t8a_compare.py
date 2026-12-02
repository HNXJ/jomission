"""SEAL_T8A runner-port and reproduction gates: compare a rerun with a stored run.

Usage: python scripts/t8a_compare.py NEW_TAG OLD_TAG [--npz]
Prints JSON: verdict deltas for r_ab, r_gm, r_proto (gate 1e-6 absolute), crossing_2se equality and, with --npz,
the arrays of the two npz that are not bitwise equal. Exit 0 when the verdict gate passes, 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parents[1] / "results" / "laminar_e2"
TOL = 1e-6


def same(a: np.ndarray, b: np.ndarray) -> bool:
    """Bitwise array equality; NaN equals NaN in float and complex arrays."""
    return bool(np.array_equal(a, b, equal_nan=a.dtype.kind in "fc" and b.dtype.kind in "fc"))


def compare(new: str, old: str, npz: bool) -> dict:
    vn = json.loads((D / f"{new}_verdict.json").read_text(encoding="utf-8"))
    vo = json.loads((D / f"{old}_verdict.json").read_text(encoding="utf-8"))
    d = {k: abs(vn[k] - vo[k]) for k in ("r_ab", "r_gm", "r_proto")}
    out = {"new": new, "old": old, "abs_delta": d, "crossing_2se": [vn["crossing_2se"], vo["crossing_2se"]],
           "gate_pass": bool(max(d.values()) <= TOL and vn["crossing_2se"] == vo["crossing_2se"])}
    if npz:
        zn, zo = np.load(D / f"{new}.npz"), np.load(D / f"{old}.npz")
        out["npz_keys_equal"] = sorted(zn.files) == sorted(zo.files)
        out["npz_differing"] = [k for k in zo.files if k not in zn.files or not same(zn[k], zo[k])]
        out["npz_bitwise_equal"] = out["npz_keys_equal"] and not out["npz_differing"]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("new")
    ap.add_argument("old")
    ap.add_argument("--npz", action="store_true")
    a = ap.parse_args()
    r = compare(a.new, a.old, a.npz)
    print(json.dumps(r))
    return 0 if r["gate_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
