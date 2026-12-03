"""EPH-1 record-only checks on one run: npz parity with the off run, current conservation in q, field scale.

Usage: python scripts/eph1_record_check.py REC_TAG OFF_TAG OUT_JSON

- parity: every array of results/laminar_e2/<REC_TAG>.npz bitwise equal (np.array_equal, NaN equal for floats) to
  <OFF_TAG>.npz.
- q: shape [T_s / dt_ms, channels] from the run record, all finite.
- conservation: per module, the sum of its plane channels of q (pA) is zero in exact arithmetic (each R column sums
  to 0); max |sum| over 2-8 s divided by max |q| of that module must be below CONS_TOL.
- field: E_axis = q @ e.T (mV/mm, e from the run record) per module over 2-8 s: mean, SD, 99th percentile of
  |E_axis - mean|. At alpha = 0 this is the field the network makes without feedback; it is a scale check, not the
  sealed in vivo check, which reads the alpha = 1 run after the seal.
Exit 0 only when parity, q shape, finiteness and conservation all hold ("pass" in OUT_JSON).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jomission.laminar.eph1_readouts import IN_VIVO_MV_PER_MM  # noqa: E402

E2 = ROOT / "results" / "laminar_e2"
DISCARD_S = 2.0
CONS_TOL = 1e-5  # relative channel-sum residual; float32 rounding gave <= 6.1e-7 on seed 1 (parity receipt)


def main(rec_tag: str, off_tag: str, out: str) -> int:
    a, b = np.load(E2 / f"{rec_tag}.npz"), np.load(E2 / f"{off_tag}.npz")
    keys_equal = sorted(a.files) == sorted(b.files)
    differing = [k for k in sorted(set(a.files) & set(b.files))
                 if not np.array_equal(a[k], b[k], equal_nan=a[k].dtype.kind in "fc")]
    run = json.loads((E2 / f"{rec_tag}.json").read_text(encoding="utf-8"))
    rec = run["eph1"]
    e = np.asarray(rec["e_mV_per_mm_per_pA"])
    q = np.load(E2 / f"{rec_tag}_q.npy").astype(np.float64)
    dt_ms = float(run["dt_ms"])
    k0 = int(round(DISCARD_S * 1000 / dt_ms))
    mods = list(rec["radius_um"])
    n_pl = len(rec["planes_um"])
    expected = [int(round(run["T_s"] * 1000 / dt_ms)), len(rec["channels"])]
    qs = q[k0:]
    cons = {}
    for k, m in enumerate(mods):
        blk = qs[:, n_pl * k:n_pl * (k + 1)]
        s, mx = float(np.abs(blk.sum(axis=1)).max()), float(np.abs(blk).max())
        cons[m] = {"max_abs_channel_sum_pA": s, "max_abs_q_pA": mx, "relative": s / mx if mx > 0 else float("nan")}
    E = qs @ e.T
    field = {m: {"mean": float(E[:, k].mean()), "sd": float(E[:, k].std(ddof=1)),
                 "p99_abs_dev": float(np.percentile(np.abs(E[:, k] - E[:, k].mean()), 99))}
             for k, m in enumerate(mods)}
    res = {"rec": rec_tag, "off": off_tag, "npz_keys_equal": keys_equal, "npz_differing": differing,
           "npz_bitwise_equal": keys_equal and not differing, "q_shape": list(q.shape), "q_shape_expected": expected,
           "q_finite": bool(np.isfinite(q).all()), "conservation": cons, "conservation_tol": CONS_TOL,
           "E_axis_mV_per_mm_alpha0": field, "in_vivo_band_mV_per_mm": list(IN_VIVO_MV_PER_MM)}
    res["pass"] = bool(res["npz_bitwise_equal"] and res["q_finite"] and list(q.shape) == expected
                       and all(c["relative"] < CONS_TOL for c in cons.values()))
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))
