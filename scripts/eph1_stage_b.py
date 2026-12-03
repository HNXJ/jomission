"""EPH-1 stage B gates (docs/laminar_motif/SEAL_EPH1.md, "Execution"): in vivo field check and alpha = 3 positive control.

Usage: python scripts/eph1_stage_b.py [OUT_JSON]   (default results/laminar_e2/eph1_stage_b.json)

Needs stage A passed (results/laminar_e2/eph1_stage_a.json "pass") and the V1 rasters of off, alpha 1 and alpha 3,
seed 1 (results/viz/eph1/raster_initial_1000ms.png, _alpha1.png, _alpha3.png) on disk before it reads anything.
- in vivo field check: `scripts/eph1_field_check.py eph1_a100_n4000_s1_T8` (spec section 4); outside the band: STOP.
- positive control (spec section 5, `eph1_readouts.positive_control`): per seed 1-10, stop states of off and a300
  (`is_stop_state` on E rates over 2-8 s), log a_u from `scripts/e2_t8a.py` `gain_null` (a300 spectra vs same-seed off
  spectra, `e2_t8a.spectra`, 2 s discard), on unscored runs. A fail is a STOP.
- provenance of the a300 and a100 runs as stage A (41beee6, event, clean tree); a failure is a STOP.
Reads no r_proto or any other readout. Exit 0 when every gate passes; 1 on a STOP; 2 when a precondition (stage A,
a raster, a run's json or npz) is missing.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e2_t8a as t8a  # noqa: E402
from jomission.laminar.eph1_readouts import DISCARD_MS, MODULES, is_stop_state, positive_control  # noqa: E402

from eph1_stage_a import e_rates, provenance  # noqa: E402

E2 = ROOT / "results" / "laminar_e2"
VIZ = ROOT / "results" / "viz" / "eph1"
SEEDS = tuple(range(1, 11))


def load_x_unscored(tag: str):
    """`e2_t8a.load_x` without its verdict read (the runs are unscored at this gate): the scorer's unit signal
    (`e2_motif_figure.rws`), dt and units; the discard is the spec's 2 s (DISCARD_MS), passed by the caller."""
    z = np.load(E2 / f"{tag}.npz")
    rec = json.loads((E2 / f"{tag}.json").read_text(encoding="utf-8"))
    units = list(rec["units"])
    return t8a.mf.rws(z["g_nS"].astype(np.float64), rec["dt_ms"], rec, units), rec["dt_ms"], units


def log_a(off: str, a3: str) -> dict:
    """log a_u (e2_t8a.gain_null) of the a300 run against the same-seed off run, unscored, 2 s discard."""
    x0, dt0, u0 = load_x_unscored(off)
    x3, dt3, u3 = load_x_unscored(a3)
    if list(u0) != list(MODULES) or list(u3) != list(MODULES):
        raise ValueError(f"{off} / {a3}: units {u0} / {u3} != {MODULES}")
    disc = DISCARD_MS / 1000.0
    a, _, _ = t8a.gain_null(t8a.spectra(x0, dt0, disc), t8a.spectra(x3, dt3, disc))
    return {u: float(np.log(a[i])) for i, u in enumerate(MODULES)}


def main(out: Path) -> int:
    pre = []
    sa = E2 / "eph1_stage_a.json"
    if not sa.is_file() or json.loads(sa.read_text(encoding="utf-8")).get("pass") is not True:
        pre.append("stage A not passed")
    for f in ("raster_initial_1000ms", "raster_initial_1000ms_alpha1", "raster_initial_1000ms_alpha3"):
        if not (VIZ / f"{f}.png").is_file():
            pre.append(f"V1 raster {f} missing")
    runs = ["eph1_a100_n4000_s1_T8"] + [f"eph1_{a}_n4000_s{s}_T8" for s in SEEDS for a in ("off", "a300")]
    missing = [t for t in runs if not ((E2 / f"{t}.json").is_file() and (E2 / f"{t}.npz").is_file())]
    if missing:
        pre.append(f"runs missing: {missing}")
    if pre:
        print("PRECONDITION", pre)
        return 2
    res = {"schema": "jomission.eph1_stage_b.v1"}
    prov = [x for t in runs if "a300" in t or "a100" in t for x in provenance(t)]
    res["provenance_failures"] = prov
    fj = E2 / "eph1_field_check_a100_s1.json"
    c = subprocess.run([sys.executable, str(ROOT / "scripts/eph1_field_check.py"), "eph1_a100_n4000_s1_T8", str(fj),
                        str(E2)], capture_output=True, text=True, cwd=ROOT)
    field = json.loads(fj.read_text(encoding="utf-8")) if fj.is_file() else {}
    res["field_check"] = {"rc": c.returncode, "result": field}
    la, st_a3, st_off = {}, {}, {}
    for s in SEEDS:
        off, a3 = f"eph1_off_n4000_s{s}_T8", f"eph1_a300_n4000_s{s}_T8"
        st_off[s] = bool(is_stop_state(e_rates(off)))
        st_a3[s] = bool(is_stop_state(e_rates(a3)))
        la[s] = log_a(off, a3)
    pc = positive_control(la, st_a3, st_off)
    res["positive_control"] = {"result": pc, "log_a": la, "stopped_a3": st_a3, "stopped_off": st_off}
    field_ok = c.returncode == 0 and field.get("inside") is True
    res["stops"] = ([f"provenance: {x}" for x in prov]
                    + ([] if field_ok else ["in vivo field check outside the band (STOP)"])
                    + ([] if pc.get("pass") else ["positive control failed (STOP)"]))
    res["pass"] = not res["stops"]
    out.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    print("pass" if res["pass"] else "STOP", res["stops"])
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else E2 / "eph1_stage_b.json"))
