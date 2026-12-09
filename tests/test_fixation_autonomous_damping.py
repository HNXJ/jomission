"""Tests for Fixation isolated S3 decomposition and autonomous k_v=0.0 damping study (seed 2025)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY_PATH = ROOT / "results/fixation_boat/stage1_autonomous_damping_study_2025.json"


def test_fixation_autonomous_damping_study_invariants() -> None:
    assert STUDY_PATH.exists(), f"Missing {STUDY_PATH}"
    data = json.loads(STUDY_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.fixation_boat.stage1_autonomous_damping_study_2025.v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["k_v_autonomous_learning_and_eval"] == 0.0
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0

    # Part 1: Isolated S3 counterfactuals
    p1 = data["part1_isolated_s3_counterfactuals"]
    assert p1["S3_raw"]["sustained_fixation_rate"] == 0.25
    assert p1["S3_cross_axis_zeroed"]["mean_abs_curl"] < 1e-6
    assert p1["S3_cross_axis_zeroed"]["energy_budget"]["frac_circulatory_injection"] == 0.0
    assert p1["S3_cross_axis_zeroed"]["sustained_fixation_rate"] == 1.0
    assert p1["S3_anisotropy_removed_only"]["mean_anisotropy"] < 0.06
    assert p1["S3_anisotropy_removed_only"]["mean_abs_curl"] > 1.0
    assert p1["S3_anisotropy_removed_only"]["sustained_fixation_rate"] == 1.0

    # Part 2: Autonomous k_v=0.0 restoring-dissipative arms (H1, H2, H3)
    p2 = data["part2_autonomous_damping_kv0_arms"]
    assert p2["A0_baseline_rprog_unconstrained"]["final_jacobian"]["kd_iso"] < -1.0
    assert p2["A1_H1_lyap_modulator"]["final_jacobian"]["kd_iso"] > 1.0
    assert p2["A1_H1_lyap_modulator"]["final_jacobian"]["max_real_eig_kv0"] < 0.0
    assert p2["A4_H1_H3_lyap_axis_segregated"]["final_jacobian"]["curl_K"] < 1e-6
    assert p2["A4_H1_H3_lyap_axis_segregated"]["final_jacobian"]["max_real_eig_kv0"] < 0.0
    assert p2["A5_H1_H2_H3_combined"]["final_jacobian"]["curl_K"] < 1e-6
    assert p2["A5_H1_H2_H3_combined"]["final_jacobian"]["kd_iso"] > 1.5
    assert p2["A5_H1_H2_H3_combined"]["final_jacobian"]["max_real_eig_kv0"] < 0.0
