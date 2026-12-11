#!/usr/bin/env python3
"""Read-only regression and planted-defect tests for recurrence continuation,
4-component auto/cross decomposition, acute ephaptic sweep, and open-loop replay controls.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import endogenous_covariance as ec  # noqa: E402


def test_recurrence_and_ephaptic_dissection_receipt() -> None:
    path = ROOT / "results" / "lansa_divergence" / "recurrence_and_ephaptic_dissection_v1.json"
    assert path.is_file(), f"Missing receipt: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "lansa_recurrence_and_ephaptic_dissection_v1"
    assert data["backend"] == "gpu"
    assert data["anti_leakage_checked"] is True
    assert data["parity_max_spike_diff"] == 0
    assert data["replay_self_max_spike_diff"] == 0
    assert data["max_eph_kirchhoff_err"] < 1e-6
    assert data["max_pop_sum_rel_err"] < 1e-12
    assert data["max_comp_decomp_rel_err"] < 1e-12
    assert data["max_endog_decomp_rel_err"] < 1e-12

    partA = data["partA_recurrence_continuation"]
    for rname in ("R0", "R1", "R2", "R3", "R4"):
        assert rname in partA
        assert partA[rname]["all_finite"] is True
        # AMPA_ext serves as an internal null component (uncorrelated Poisson drive)
        ampa_ext_rho_ab = partA[rname]["comp_decomp"]["D"]["ab"]["comp_rho"]["AMPA_ext"]["mean"]
        assert abs(ampa_ext_rho_ab) < 0.02

    partB = data["partB_acute_ephaptic_sweep"]
    prev_dv = -1.0
    for akey in ("alpha_0p0", "alpha_0p25", "alpha_0p5", "alpha_0p75", "alpha_1p0"):
        assert akey in partB
        assert partB[akey]["all_finite"] is True
        dv_d = partB[akey]["dV_eph_rms_uV"]["D"]["mean"]
        assert dv_d > prev_dv
        prev_dv = dv_d

    ctrls = data["partB_open_loop_replay_controls"]
    assert ctrls["replay_self_max_spike_diff"] == 0
    for cname in ("replay_cross_seed_open_loop", "replay_time_reversed_open_loop"):
        assert cname in ctrls
        assert ctrls[cname]["all_finite"] is True


def test_planted_defect_4comp_auto_cross_decomposition() -> None:
    rng = np.random.default_rng(29)
    n_ms, m_cells = 3000, 4
    I_4comp = rng.normal(size=(n_ms, 3 * m_cells, 4))
    freqs = np.arange(1.0, 151.0, dtype=np.float64)

    dec = ec.decompose_current_components_auto_cross(I_4comp, m_cells, freqs, discard_ms=1000)
    assert dec["max_comp_decomp_rel_err"] < 1e-12

    # Planted defect: perturbing cross_4x4 by 5% breaks A + B == total_power
    ab_d = dec["layers"]["D"]["ab"]
    A = np.asarray(ab_d["auto_4x4"], dtype=np.float64)
    B = np.asarray(ab_d["cross_4x4"], dtype=np.float64)
    tot_exact = float(np.sum(A + B))
    tot_corrupted = float(np.sum(A + 1.05 * B))
    assert abs(tot_exact - ab_d["total_power"]) / max(abs(ab_d["total_power"]), 1e-30) < 1e-12
    assert abs(tot_corrupted - ab_d["total_power"]) / max(abs(ab_d["total_power"]), 1e-30) > 1e-3
