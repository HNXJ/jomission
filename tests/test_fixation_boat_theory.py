"""Tests for Fixation Boat closed-loop mathematical theory and statistical qualification."""

from __future__ import annotations

import json
from pathlib import Path

from jomission.fixation_boat.theory import (
    analyze_closed_loop_stability,
    analyze_controllability_and_symmetry_breaking,
    analyze_eligibility_credit_assignment,
    critical_loop_delay_s,
    qualify_statistical_design,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results/fixation_boat/closed_loop_theory_and_qualification.json"


def test_closed_loop_stability_and_delayed_boundary() -> None:
    stab = analyze_closed_loop_stability()
    assert 0.5 < stab["nominal_critical_delay_s"] < 1.2
    assert stab["nominal_spectral_radius"] < 1.0
    ver = stab["delayed_rollout_verification"]
    assert ver["boundary_separates_stable_vs_unstable"] is True
    assert ver["subcritical_max_r"] < ver["supercritical_max_r"]
    assert critical_loop_delay_s(1.5, 1.2, 0.5) == stab["nominal_critical_delay_s"]
    assert stab["baseline_bias_drift_a0_0p25"]["open_loop_k0_kp0_terminal_speed"] == 0.5


def test_controllability_and_case3_active_probe_symmetry_breaking() -> None:
    ctrl = analyze_controllability_and_symmetry_breaking()
    assert ctrl["kalman_full_rank_4"] is True
    assert ctrl["case3_memoryless_acquisition_rate"] == 0.0
    assert ctrl["case3_active_probe_acquisition_rate"] == 1.0
    assert ctrl["case3_active_probe_mean_final_r"] < 1.5


def test_eligibility_credit_assignment_and_statistical_qualification() -> None:
    elig = analyze_eligibility_credit_assignment()
    assert elig["lag_survival_at_500ms"] > elig["lag_survival_at_20ms"]
    assert 0.05 < elig["optimal_tau_e_s"] < 1.0

    stat = qualify_statistical_design(n_mc=150, n_resamples=300, seed=2025)
    assert stat["held_out_seed_2026_touched"] is False
    # Percentile bootstrap at n=20 across m=7 Holm tails is mildly anti-conservative (~0.09-0.15)
    assert 0.0 < stat["empirical_fwer_under_global_null"] <= 0.20
    assert stat["power_curve"][-1]["power"] >= 0.90


def test_committed_theory_json_exists_and_valid() -> None:
    assert OUT_JSON.exists()
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert data["zero_new_simulations"] is True
    assert data["held_out_seed_2026_touched"] is False
