"""SEAL_T8B check 3 and summary assembly: sign consistency of vlix reference-relative differences with T8 (vmac).

Usage: python scripts/e2_t8b_consistency.py SUMMARY DETERMINISM_JSON SYNTHETIC_JSON

For each control a and X in {r_ab, r_gm}: d_s = X_a,s - X_ref,s per seed on each host (T8 prefix `t8`, vmac; T8B
prefix `t8b`, vlix), mean, SD (ddof 1), t and the e2_t8a.screen label. Required cells (T8 |t| >= 3, SEAL_T8B check 3)
must keep T8's sign. Writes the table, the ref seed means and the outputs of checks 1 (scripts/t8a_compare.py) and 2
(e2_t8a.py checks) into SUMMARY (t8b_summary.json from e2_t8a.py decompose) under "checks". Prints CHECK3_PASS or
CHECK3_FAIL.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_motif_figure as mf  # noqa: E402
import e2_t8a as t8a  # noqa: E402

ARMS = ("dflat", "drev", "rflat", "rrev")
REQUIRED = {("dflat", "r_gm"), ("drev", "r_ab"), ("drev", "r_gm"), ("rflat", "r_ab"), ("rrev", "r_ab")}
HOSTS = {"vmac": "t8", "vlix": "t8b"}


def load(prefix: str, d: Path = mf.D) -> dict:
    return {(a, s): json.loads((d / f"{prefix}_{a}_n4000_s{s}_T8_verdict.json").read_text(encoding="utf-8"))
            for a in ("ref",) + ARMS for s in t8a.SEEDS}


def stats(d: np.ndarray) -> dict:
    sd = float(d.std(ddof=1))
    return {"d": d.tolist(), "mean": float(d.mean()), "sd": sd,
            "t": float(d.mean() / (sd / np.sqrt(d.size))) if sd > 0 else None, "label": t8a.screen(d)}


def consistency(d: Path = mf.D) -> dict:
    v = {h: load(p, d) for h, p in HOSTS.items()}
    out = {"hosts": HOSTS, "ref_mean": {h: {X: float(np.mean([v[h][("ref", s)][X] for s in t8a.SEEDS]))
                                            for X in ("r_ab", "r_gm")} for h in v}, "cells": []}
    ok = True
    for a in ARMS:
        for X in ("r_ab", "r_gm"):
            c = {"arm": a, "X": X, "required": (a, X) in REQUIRED}
            for h in v:
                c[h] = stats(np.array([v[h][(a, s)][X] - v[h][("ref", s)][X] for s in t8a.SEEDS]))
            c["same_sign"] = bool(np.sign(c["vmac"]["mean"]) == np.sign(c["vlix"]["mean"]))
            ok &= c["same_sign"] or not c["required"]
            out["cells"].append(c)
    out["pass"] = bool(ok)
    return out


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    summary, det, syn = (Path(p) for p in argv)
    res = json.loads(summary.read_text(encoding="utf-8"))
    cons = consistency()
    res["checks"] = {"determinism": json.loads(det.read_text(encoding="utf-8")),
                     "synthetic": json.loads(syn.read_text(encoding="utf-8")), "consistency": cons}
    summary.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("CHECK3_PASS" if cons["pass"] else "CHECK3_FAIL")
    return 0 if cons["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
