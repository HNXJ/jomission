"""EPH-1 in vivo field check (spec section 4; post-seal order, on the alpha = 1 seed-1 stationary run).

Usage: python scripts/eph1_field_check.py TAG OUT_JSON [RESULTS_DIR] (default results/laminar_e2).
E_axis = q @ e.T (mV/mm; q from <TAG>_q.npy, e from the run record), per module the 99th percentile of
|E_axis - mean| over 2-8 s (eph1_readouts.field_p99) must lie in eph1_readouts.IN_VIVO_MV_PER_MM. Exit 0 inside,
1 outside (a STOP of the lineage, not a reason to retune K, sigma or d).
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jomission.laminar import eph1_readouts as er  # noqa: E402


def main(tag: str, out: str, rdir: str = str(ROOT / "results/laminar_e2")) -> int:
    d = Path(rdir)
    run = json.loads((d / f"{tag}.json").read_text(encoding="utf-8"))
    rec = run["eph1"]
    mods = list(rec["radius_um"])
    if tuple(mods) != er.MODULES:
        raise SystemExit(f"modules {mods}: expected {er.MODULES}")
    if float(run["dt_ms"]) != er.DT_MS:
        raise SystemExit(f"dt {run['dt_ms']} ms: the check is declared at {er.DT_MS} ms")
    if rec.get("local_only"):
        raise SystemExit("local-only run: the in vivo check reads the full-operator alpha = 1 run")
    q = np.load(d / f"{tag}_q.npy").astype(np.float64)
    expected = (int(round(run["T_s"] * 1000 / er.DT_MS)), len(rec["channels"]))
    if q.shape != expected or not np.isfinite(q).all():
        raise SystemExit(f"q shape {q.shape} (expected {expected}) or non-finite")
    E = q @ np.asarray(rec["e_mV_per_mm_per_pA"]).T
    p99 = dict(zip(mods, (float(v) for v in er.field_p99(E, dt_ms=float(run["dt_ms"])))))
    ok = er.in_vivo_field_ok(p99)
    res = {"tag": tag, "mode": rec["mode"], "alpha": rec.get("alpha"), "seed": run["seed"], "p99_abs_dev_mV_per_mm": p99,
           "band_mV_per_mm": list(er.IN_VIVO_MV_PER_MM), "inside": ok}
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))
