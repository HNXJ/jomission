"""Diagnostic, not a gate: recompute the E1 verdict from the 15 tracked records with the stored oscillates flags
(sealed reading, edge clause applied) and with oscillates = peak_excess_E >= 4 (excess-only reading of the S2 text).
Read-only; prints JSON. Arg: repo root."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, str(ROOT))
from jomission.laminar import e1_verdict as ev  # noqa: E402

PE_MIN = 4.0  # S2: peak excess over the aperiodic fit at least 4

runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "results/laminar_e1").glob("e1_rho*_seed*.json"))]
assert len(runs) == 15, len(runs)


def brief(v):
    c = v.get("conditions", {})
    return {"verdict": v["verdict"], "conditions": {k: c[k].get("status") for k in c},
            "n_osc_per_seed": c.get("c1_min_oscillating_per_seed", {}).get("per_seed")}


alt = copy.deepcopy(runs)
flips = []
for r in alt:
    an = r["analysis"]
    exc = an.get("peak_excess_E")
    osc = exc is not None and exc >= PE_MIN
    if bool(an.get("oscillates")) != osc:
        flips.append({"rho": r["rho"], "seed": r["seed"], "peak_excess_E": exc, "peak_freq_E_Hz": an.get("peak_freq_E_Hz")})
    an["oscillates"] = osc
stored = json.loads((ROOT / "results/laminar_e1/e1_result.json").read_text(encoding="utf-8"))["verdict"]
print(json.dumps({"stored": stored, "sealed_reading": brief(ev.verdict(runs)), "flips": flips,
                  "excess_only_reading": brief(ev.verdict(alt))}, indent=1))
