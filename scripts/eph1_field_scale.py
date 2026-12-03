"""EPH-1 field-scale estimate from a saved run (no simulation): field per um of dipole separation, per receptor.

Usage: python scripts/eph1_field_scale.py [TAG] [--thickness-um T] [--sigma S]

Approximation (declared in docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md section 4): module E-cell synaptic
current per receptor I_mr(t) = g_mr(t) (E_r - V_ref) from the saved conductance traces g_nS (sum onto the module's
E cells, recurrent only, V fixed at the run's V_ref), so the external Poisson drive and V fluctuations are left out.
Module m is a disc of radius R_m = sqrt(N_m / (pi n_A f_m)) at depth z_m = depth_rel_L4 * T. Prints, for each
observer module k, source module m and receptor r, the mean, the SD and the 99th percentile of |E_z - mean| over
2-8 s in mV/mm per um of soma-synapse separation d (E scales linearly with d). Sources: EPH1_CALIBRATION_SOURCES_2026-12-02.md.
Far-field magnitudes only: z here is positive deep and only Delta^2 enters, so signs are not physical (spec rev 2,
p = -sum w d I); rows with k == m (Delta = 0) are invalid inside a module and are superseded by the plane model.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results" / "laminar_e2"
N_AREAL_PER_MM2 = 200_000.0  # O'Kusky & Colonnier 1982, macaque area 17
LAYER_FRACTION = {"S": 0.28, "M": 0.45, "D": 0.27}  # same source: layers I-III, IV, V-VI
V_REF_MV = -65.0  # run_e2_stack.py V_REF_MV


def module_geometry(rec: dict, thickness_um: float) -> tuple[dict, dict]:
    n = {m: sum(rec["sizes"][m].values()) for m in rec["units"]}
    radius_um = {m: 1e3 * np.sqrt(n[m] / (np.pi * N_AREAL_PER_MM2 * LAYER_FRACTION[m])) for m in n}
    z_um = {m: rec["depth_rel_L4"][m] * thickness_um for m in n}
    return radius_um, z_um


def main(tag: str, thickness_um: float, sigma: float) -> dict:
    rec = json.loads((RES / f"{tag}.json").read_text(encoding="utf-8"))
    g = np.load(RES / f"{tag}.npz")["g_nS"].astype(np.float64)
    dt = float(rec["dt_ms"])
    keep = slice(int(round(2000.0 / dt)), None)
    radius_um, z_um = module_geometry(rec, thickness_um)
    out = {"tag": tag, "thickness_um": thickness_um, "sigma_S_per_m": sigma, "R_um": radius_um, "z_um": z_um,
           "E_per_um_d": {}}
    for c, (m, r) in enumerate(rec["g_columns"]):
        current_pA = g[keep, c] * (rec["g_reversal_mV"][c] - V_REF_MV)
        for k in rec["units"]:
            delta_m = (z_um[k] - z_um[m]) * 1e-6
            geo = 1.0 / (2 * np.pi * sigma * (((radius_um[m] * 1e-6) ** 2 + delta_m ** 2) ** 1.5))
            e = current_pA * 1e-12 * 1e-6 * geo  # V/m (= mV/mm) per um of d
            ac = e - e.mean()  # in vivo field amplitudes are oscillatory; the DC part is reported apart
            out["E_per_um_d"][f"{k}<-{m}:{r}"] = {"mean": float(e.mean()), "sd": float(ac.std()),
                                                    "p99_abs_ac": float(np.percentile(np.abs(ac), 99))}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("tag", nargs="?", default="t8b_ref_n4000_s1_T8")
    ap.add_argument("--thickness-um", type=float, default=1750.0)
    ap.add_argument("--sigma", type=float, default=0.3)
    a = ap.parse_args()
    res = main(a.tag, a.thickness_um, a.sigma)
    print("R_um", {k: round(v, 1) for k, v in res["R_um"].items()}, "z_um", res["z_um"])
    for key, v in res["E_per_um_d"].items():
        print(f"{key:18s} mean {v['mean']:+.3e}  sd {v['sd']:.3e}  p99|ac| {v['p99_abs_ac']:.3e}  mV/mm per um")
