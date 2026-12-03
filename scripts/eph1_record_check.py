"""EPH-1 record-only checks on one run: npz parity with the off run, current conservation in q, field scale.

Usage: python scripts/eph1_record_check.py REC_TAG OFF_TAG OUT_JSON

- parity: every array of results/laminar_e2/<REC_TAG>.npz bitwise equal (np.array_equal, NaN equal) to <OFF_TAG>.npz.
- conservation: per module, the sum of its 4 channels of q (pA) is zero in exact arithmetic (each R column sums
  to 0); reported as max |sum| over 2-8 s against max |q| of that module.
- field: E_axis = q @ e.T (mV/mm, e from the run record) per module over 2-8 s: mean, SD, 99th percentile of
  |E_axis - mean|. At alpha = 0 this is the field the network makes without feedback; it is a scale check, not the
  sealed in vivo check, which reads the alpha = 1 run after the seal.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
E2 = ROOT / "results" / "laminar_e2"
DT_MS, DISCARD_S = 0.1, 2.0


def main(rec_tag: str, off_tag: str, out: str) -> int:
    a, b = np.load(E2 / f"{rec_tag}.npz"), np.load(E2 / f"{off_tag}.npz")
    keys_equal = sorted(a.files) == sorted(b.files)
    differing = [k for k in sorted(set(a.files) & set(b.files))
                 if not np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind in "fc")]
    rec = json.loads((E2 / f"{rec_tag}.json").read_text(encoding="utf-8"))["eph1"]
    e = np.asarray(rec["e_mV_per_mm_per_pA"])
    q = np.load(E2 / f"{rec_tag}_q.npy").astype(np.float64)
    k0 = int(round(DISCARD_S * 1000 / DT_MS))
    mods = list(rec["radius_um"])
    qs = q[k0:]
    cons = {}
    for k, m in enumerate(mods):
        blk = qs[:, 4 * k:4 * k + 4]
        cons[m] = {"max_abs_channel_sum_pA": float(np.abs(blk.sum(axis=1)).max()),
                   "max_abs_q_pA": float(np.abs(blk).max())}
    E = qs @ e.T
    field = {m: {"mean": float(E[:, k].mean()), "sd": float(E[:, k].std(ddof=1)),
                 "p99_abs_dev": float(np.percentile(np.abs(E[:, k] - E[:, k].mean()), 99))}
             for k, m in enumerate(mods)}
    res = {"rec": rec_tag, "off": off_tag, "npz_keys_equal": keys_equal, "npz_differing": differing,
           "npz_bitwise_equal": keys_equal and not differing, "q_shape": list(q.shape),
           "q_finite": bool(np.isfinite(q).all()), "conservation": cons, "E_axis_mV_per_mm_alpha0": field,
           "in_vivo_band_mV_per_mm": [0.236, 23.6]}
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0 if res["npz_bitwise_equal"] else 1


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))
