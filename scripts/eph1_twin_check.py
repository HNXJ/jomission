"""EPH-1 twin check: a stationary run and its perturbation run (same arm, seed, layout, length) must be bitwise equal
before the first pulse reaches the network (spec section 5, onset phase; post-seal order, before the covariate is
read). Compares every time-indexed array (`counts`, `lfp_pA`, `g_nS`, q) row by row and every raster block's spikes
before the arrival step; arrival step = (first onset, from the run record, + drive delay) / dt. Verdict:
`eph1_readouts.twin_verdict` (q required for EPH-1 runs, arrival inside the run, spikes before arrival, some
difference at or after arrival, none before). Reports the first differing step overall and per block, in steps and
ms after onset (spike times; a spike reaches the RWS proxy one synaptic delay later). Exit 0 on pass, 1 otherwise.
Usage: python scripts/eph1_twin_check.py STAT_TAG PERT_TAG OUT_JSON [RESULTS_DIR] (default results/laminar_e2).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jomission.laminar import caminos_e0 as c0  # noqa: E402
from jomission.laminar import eph1_readouts as er  # noqa: E402



def main(stat: str, pert: str, out: str, rdir: str = str(ROOT / "results/laminar_e2")) -> int:
    d = Path(rdir)
    rs, rp = (json.loads((d / f"{t}.json").read_text(encoding="utf-8")) for t in (stat, pert))
    if "eph1_pulse" in rs or "eph1_pulse" not in rp:
        raise SystemExit("STAT_TAG must have no pulse and PERT_TAG a pulse")
    for k in ("seed", "T_s", "dt_ms", "layout"):
        if rs[k] != rp[k]:
            raise SystemExit(f"{k} differs: {rs[k]!r} vs {rp[k]!r}")
    if rs.get("eph1", {}).get("config") != rp.get("eph1", {}).get("config"):
        raise SystemExit("arm configs differ")
    dt = rs["dt_ms"]
    onset = float(rp["eph1_pulse"]["onsets_ms"][0])  # the run record, not the config file
    arrival = int(round((onset + c0.DELAY_MS) / dt))
    zs, zp = np.load(d / f"{stat}.npz"), np.load(d / f"{pert}.npz")
    first = {k: er.first_diff_step(zs[k], zp[k]) for k in er.TWIN_KEYS}
    eph1 = "eph1" in rs
    if eph1:  # the runner writes q for every EPH-1 run; a missing file is a failure, not a skipped array
        first["q"] = er.first_diff_step(np.load(d / f"{stat}_q.npy"), np.load(d / f"{pert}_q.npy"))
    blocks = [str(b) for b in zs["block_keys"]]
    per_block = {b: er.first_diff_step(zs["counts"][:, i], zp["counts"][:, i]) for i, b in enumerate(blocks)}
    pre_counts = {b: int(zs["counts"][:arrival, i].sum()) for i, b in enumerate(blocks)}
    raster_pre, raster_n = {}, {}
    for b in blocks:
        ts, cs_, tp, cp = zs[f"{b}_t"], zs[f"{b}_c"], zp[f"{b}_t"], zp[f"{b}_c"]
        a = sorted(zip(ts[ts < arrival].tolist(), cs_[ts < arrival].tolist()))
        p = sorted(zip(tp[tp < arrival].tolist(), cp[tp < arrival].tolist()))
        raster_pre[b], raster_n[b] = a == p, len(a)
    v = er.twin_verdict(first, arrival, int(zs["counts"].shape[0]), raster_pre, sum(pre_counts.values()), eph1)
    ms = lambda s: None if s is None else round(s * dt - onset, 3)  # noqa: E731
    res = {"stat": stat, "pert": pert, "seed": rs["seed"], "config": rs.get("eph1", {}).get("config"),
           "git_sha": [rs["git_sha"], rp["git_sha"]], "onset_ms": onset, "arrival_step": arrival,
           "first_diff_step": first, "first_diff_ms_after_onset": ms(v.get("first")),
           "per_block_first_diff_ms_after_onset": {b: ms(s) for b, s in per_block.items()},
           "pre_arrival_spikes_all_cells": pre_counts, "pre_arrival_raster_spikes": raster_n,
           "raster_equal_before_arrival": raster_pre, "verdict": v}
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0 if v["ok"] else 1


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))
