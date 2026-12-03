"""EPH-1 stage A gate (docs/laminar_motif/SEAL_EPH1.md, "Execution"): off and record-only runs, seeds 1-10.

Usage: python scripts/eph1_stage_a.py [OUT_JSON]   (default results/laminar_e2/eph1_stage_a.json)

Per seed s, off = eph1_off_n4000_s<s>_T8, rec = eph1_rec_n4000_s<s>_T8:
- provenance: both records name JaxFNE 41beee6 in `jaxfne_source`, edge delivery `event`, `git_dirty` false;
- s = 1-3: off npz bitwise equal to t8b_ref_n4000_s<s>_T8.npz (every array, `t8a_compare.same`; runs unscored);
- every s: rec bitwise equal to off, q finite and conserving (`scripts/eph1_record_check.py`, its "pass");
- stop-state gate on off (`eph1_readouts.is_stop_state` on E rates, `unit_rate_hz` over 2-8 s): a stop is a STOP.
Reads no score. The E rates are gate quantities (stop state), not readouts. Exit 0 only when every check holds; 1 on
a failure (the JSON names each); 2 when a run's json or npz, or a t8b_ref npz, is missing.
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
from jomission.laminar.eph1_readouts import MODULES, is_stop_state, unit_rate_hz  # noqa: E402
from t8a_compare import same  # noqa: E402  (npz arrays only; no verdict is read: off runs are unscored here)

E2 = ROOT / "results" / "laminar_e2"
PIN = "41beee6aaafac839d6e97329c3781d2b507ce685"
SEEDS = range(1, 11)
REF_SEEDS = (1, 2, 3)


def tag(arm: str, s: int) -> str:
    return f"eph1_{arm}_n4000_s{s}_T8"


def provenance(t: str, rd: Path | None = None) -> list[str]:
    p = (rd or E2) / f"{t}.json"
    if not p.is_file():
        return [f"{t}: no run record"]
    r = json.loads(p.read_text(encoding="utf-8"))
    bad = []
    if PIN not in (r.get("jaxfne_source") or ""):
        bad.append(f"{t}: jaxfne_source lacks {PIN[:7]}")
    if r.get("edge_delivery") != "event":
        bad.append(f"{t}: edge_delivery {r.get('edge_delivery')!r}")
    if r.get("git_dirty") is not False:
        bad.append(f"{t}: git_dirty {r.get('git_dirty')!r}")
    return bad


def e_rates(t: str) -> dict:
    r = json.loads((E2 / f"{t}.json").read_text(encoding="utf-8"))
    z = np.load(E2 / f"{t}.npz")
    keys = [str(k) for k in z["block_keys"]]
    return {u: unit_rate_hz(z["counts"][:, keys.index(f"{u}_E")], int(r["sizes"][u]["E"])) for u in MODULES}


def main(out: Path) -> int:
    py = sys.executable
    need = [E2 / f"{tag(a, s)}.{x}" for s in SEEDS for a in ("off", "rec") for x in ("json", "npz")]
    need += [E2 / f"t8b_ref_n4000_s{s}_T8.npz" for s in REF_SEEDS]
    missing = [p.name for p in need if not p.is_file()]
    if missing:
        print("PRECONDITION missing", missing)
        return 2
    res = {"schema": "jomission.eph1_stage_a.v1", "seeds": {}, "failures": []}
    for s in SEEDS:
        off, rec = tag("off", s), tag("rec", s)
        row = {"provenance": provenance(off) + provenance(rec)}
        res["failures"] += row["provenance"]
        if s in REF_SEEDS:
            zn, zo = np.load(E2 / f"{off}.npz"), np.load(E2 / f"t8b_ref_n4000_s{s}_T8.npz")
            differing = [k for k in zo.files if k not in zn.files or not same(zn[k], zo[k])]
            eq = sorted(zn.files) == sorted(zo.files) and not differing
            row["off_vs_t8b_ref"] = {"npz_bitwise_equal": eq, "npz_differing": differing}
            if not eq:
                res["failures"].append(f"s{s}: off not bitwise equal to t8b_ref")
        oj = E2 / f"eph1_stage_a_reccheck_s{s}.json"
        c = subprocess.run([py, str(ROOT / "scripts/eph1_record_check.py"), rec, off, str(oj)],
                           capture_output=True, text=True, cwd=ROOT)
        rc_json = json.loads(oj.read_text(encoding="utf-8")) if oj.is_file() else {}
        row["rec_vs_off"] = {"rc": c.returncode, "pass": rc_json.get("pass")}
        if c.returncode != 0 or rc_json.get("pass") is not True:
            res["failures"].append(f"s{s}: record-only check failed (rc {c.returncode})")
        rates = e_rates(off)
        row["off_E_rate_hz"] = rates
        row["off_stop_state"] = is_stop_state(rates)
        if row["off_stop_state"]:
            res["failures"].append(f"s{s}: off run in a stop state (lineage STOP)")
        res["seeds"][s] = row
    res["pass"] = not res["failures"]
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print("pass" if res["pass"] else "FAIL", len(res["failures"]), "failures")
    for f in res["failures"]:
        print(" ", f)
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else E2 / "eph1_stage_a.json"))
