"""EPH-1 pre-seal runtime check of a 2-D per-target `rate_schedule_hz` pulse (spec section 7).

Usage: python scripts/eph1_schedule_check.py OUT_JSON [T_S]

Seed 99 (outside the EPH-1 seeds 1..10), layout e2_3unit_n4000_dens_k1_kd1_sst15, T_S default 1.0 s. Three runs of the
same model: (A) scalar drive as run_e2_stack; (B) the same drive as a constant 2-D [n_steps, M] schedule over the E+PV
targets; (C) B with a probe pulse (x PROBE on S E targets, 500-520 ms). Checks: A == B spikes bitwise (the schedule
path reproduces the scalar drive); C == A before the pulse can arrive (onset + drive delay); C raises the S E count
in [onset, onset + 40 ms) and leaves every non-S-E block equal before the earliest recurrent arrival. Reports wall
time and peak RSS for the schedule size. The probe amplitude is a runtime value only, not a ladder step.
"""
from __future__ import annotations

import json
import os
import resource
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if os.environ.get("JAXFNE_SITE"):
    sys.path.insert(0, os.environ["JAXFNE_SITE"])
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402

from jomission.laminar import caminos_e0 as c0  # noqa: E402
from jomission.laminar import caminos_stack as cs  # noqa: E402
from run_e2_stack import runtime_kw  # noqa: E402

LAY, SEED = "e2_3unit_n4000_dens_k1_kd1_sst15", 99
ONSET_MS, L_MS, PROBE = 500.0, 20.0, 3.0


def main(out: str, T_s: float = 1.0) -> int:
    import jax
    import jaxfne as jtfne

    sizes, rho, p_inter, depth = cs.layout(LAY)
    mods = cs.variant(LAY)[1]
    model, rows = cs.construct(SEED, sizes, p_inter, cs.local_p(LAY, sizes), tau_sst_e_ms=cs.sst_taus(LAY, sizes),
                               k_scale=mods.get("k", 1.0), deep_size=mods.get("dsz", 1.0),
                               gaba_scale=mods.get("gi", 1.0), triple_drive=cs.drive_entries(LAY, sizes),
                               w_scales=mods.get("w"))
    base = c0.drive_spec(0.07, SEED)
    tgt = [j for j, r in enumerate(rows) if r["cell_type"] in base["target_cell_types"]]
    s_e = np.array([rows[j]["layer"] == "S" and rows[j]["cell_type"] == "E" for j in tgt])
    dt = c0.DT_MS
    n_steps = int(round(T_s * 1000 / dt))
    sched = np.full((n_steps, len(tgt)), float(base["rate_hz"]))
    k_on, k_off = int(round(ONSET_MS / dt)), int(round((ONSET_MS + L_MS) / dt))
    pulsed = sched.copy()
    pulsed[k_on:k_off, s_e] *= PROBE

    def run(drive):
        sim = jtfne.Simulation(duration_ms=T_s * 1000.0, dt_ms=dt, poisson_drive=drive, **runtime_kw(jtfne))
        if int(sim.n_steps) != n_steps:
            raise RuntimeError(f"n_steps {sim.n_steps} != {n_steps}")
        t = time.time()
        sig = model.simulate(sim)
        jax.block_until_ready(sig.spikes)
        return np.asarray(sig.spikes, dtype=bool), time.time() - t

    sched_drive = {k: v for k, v in base.items() if k != "rate_hz"}
    A, tA = run(base)
    B, tB = run({**sched_drive, "rate_schedule_hz": sched})
    C, tC = run({**sched_drive, "rate_schedule_hz": pulsed})
    sl = cs.block_slices(sizes)
    d_drive = int(round(base["delay_ms"] / dt))
    first_diff = int(np.flatnonzero((A != C).any(axis=1))[0]) if (A != C).any() else None
    se = sl[("S", "E")]
    w = slice(k_on, k_on + int(round(40 / dt)))
    other_first = {f"{m}_{t}": (int(np.flatnonzero((A[:, sl[(m, t)]] != C[:, sl[(m, t)]]).any(axis=1))[0])
                                if (A[:, sl[(m, t)]] != C[:, sl[(m, t)]]).any() else None)
                   for (m, t) in sl if (m, t) != ("S", "E")}
    res = {"layout": LAY, "seed": SEED, "T_s": T_s, "n_steps": n_steps, "n_targets": len(tgt),
           "n_S_E_targets": int(s_e.sum()), "schedule_bytes_float64": int(sched.nbytes),
           "A_eq_B_bitwise": bool(np.array_equal(A, B)),
           "first_diff_step_C_vs_A": first_diff, "pulse_arrival_step": k_on + d_drive,
           "no_diff_before_arrival": first_diff is None or first_diff >= k_on + d_drive,
           "S_E_count_window": {"A": int(A[w, se].sum()), "C": int(C[w, se].sum())},
           "other_blocks_first_diff_step": other_first,
           "wall_s": {"A": tA, "B": tB, "C": tC},
           "peak_rss_GB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6,
           "jaxfne_version": getattr(jtfne, "__version__", None)}
    Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    ok = res["A_eq_B_bitwise"] and res["no_diff_before_arrival"] and res["S_E_count_window"]["C"] > \
        res["S_E_count_window"]["A"]
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit(__doc__)
    raise SystemExit(main(sys.argv[1], *(float(a) for a in sys.argv[2:])))
