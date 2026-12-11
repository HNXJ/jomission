#!/usr/bin/env python3
"""Read-only regression and planted-defect tests for layer-specific recurrence,
signed 4-component LFP power, generic weak-current noise control, and adaptive HDP-with-EPH.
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


def test_layer_recurrence_and_ephaptic_controls_receipt() -> None:
    path = ROOT / "results" / "lansa_divergence" / "layer_recurrence_and_ephaptic_controls_v1.json"
    assert path.is_file(), f"Missing receipt: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "lansa_layer_recurrence_and_ephaptic_controls_v1"
    assert data["backend"] == "gpu"
    assert data["anti_leakage_checked"] is True
    assert data["max_eph_kirchhoff_err"] < 1e-6
    assert data["max_pop_sum_rel_err"] < 1e-12
    assert data["max_endog_decomp_rel_err"] < 1e-12
    assert data["max_signed_lfp_closure_err"] < 1e-12

    p1 = data["part1_physiological_scale"]
    assert p1["unit_closure"]["K_eph_E_mV_per_V_m"] == 0.12
    assert len(p1["column_size_scaling"]) == 5

    p2 = data["part2_layer_recurrence"]
    for arm in ("L0_baseline", "L1_S_only", "L2_M_only", "L3_D_only", "L4_interlaminar_only", "L5_global_R4"):
        assert arm in p2
        assert p2[arm]["all_finite"] is True
        assert "signed_lfp_4comp_v1" in p2[arm]

    p3 = data["part3_perturbation_and_replay_controls"]
    cl = p3["closed_loop_alpha_1p0"]
    gn = p3["CTRL_generic_weak_noise"]
    assert cl["all_finite"] is True and gn["all_finite"] is True
    # Generic OU noise RMS matches closed-loop I_eph_rms within 15% finite-window tolerance
    for lay in ("S", "M", "D"):
        i_eph = cl["I_eph_rms_pA"][lay]["mean"]
        i_noise = gn["I_noise_rms_pA"][lay]["mean"]
        assert abs(i_noise - i_eph) / max(i_eph, 1e-12) < 0.15
    for rkey in ("replay_cross_seed_alpha_1p0", "replay_time_reversed_alpha_1p0"):
        audit = p3[rkey]["q_matching_audit"]
        assert 0.90 < audit["q_rms_ratio"]["mean"] < 1.10
        assert audit["q_psd_corr_1_150hz"]["mean"] > 0.90
        assert audit["q_cov_12x12_corr"]["mean"] > 0.90

    p4 = data["part4_adaptive_hdp_with_ephaptic"]
    assert p4["trained_a1"]["test_a1"]["all_finite"] is True
    assert p4["trained_a10"]["test_a10"]["all_finite"] is True
    assert p4["trained_a10"]["test_a0_removed"]["all_finite"] is True
    assert p4["trained_a10"]["test_replay_cross_a10"]["all_finite"] is True


def test_planted_defect_signed_4comp_lfp_power() -> None:
    rng = np.random.default_rng(37)
    n_ms, m_cells = 3000, 4
    I_4comp = rng.normal(size=(n_ms, 3 * m_cells, 4))
    freqs = np.arange(1.0, 151.0, dtype=np.float64)
    channels_mm = np.linspace(-0.5, 0.5, 5)
    ch_ord = (
        ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
        ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
        ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
    )
    K_pop = rng.normal(size=(m_cells, 5, 150, 9)) + 1j * rng.normal(size=(m_cells, 5, 150, 9))

    dec = ec.decompose_lfp_signed_4comp_power(
        I_4comp, K_pop, ch_ord, m_cells, freqs, channels_mm, discard_ms=1000
    )
    assert dec["max_signed_lfp_closure_err"] < 1e-12

    d_ab = dec["depths"]["D_z_pos0p30"]["ab"]
    recon = (
        d_ab["P_within_cell_same_comp"]
        + d_ab["P_within_cell_cross_comp"]
        + d_ab["P_within_pop_coherence"]
        + d_ab["P_cross_pop_coherence"]
    )
    assert abs(recon - d_ab["P_LFP"]) / max(abs(d_ab["P_LFP"]), 1e-30) < 1e-12

    # Planted defect: perturbing P_within_cell_cross_comp by 5% breaks exact closure
    corrupted = (
        d_ab["P_within_cell_same_comp"]
        + 1.05 * d_ab["P_within_cell_cross_comp"]
        + d_ab["P_within_pop_coherence"]
        + d_ab["P_cross_pop_coherence"]
    )
    assert abs(corrupted - d_ab["P_LFP"]) / max(abs(d_ab["P_LFP"]), 1e-30) > 1e-4
