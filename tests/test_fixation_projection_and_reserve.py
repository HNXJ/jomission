"""Tests for Priorities 1-5 projection-resolved variance, boundary reserve B_n, and S vs F audit (seed 2025)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIT_PATH = ROOT / "results/fixation_boat/stage1_projection_and_reserve_audit_2025.json"


def test_fixation_projection_and_reserve_audit_invariants() -> None:
    assert AUDIT_PATH.exists(), f"Missing {AUDIT_PATH}"
    data = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.fixation_boat.stage1_projection_and_reserve_audit_2025.v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["k_v_autonomous_learning_and_eval"] == 0.0
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0

    p1 = data["priority1_projection_variance_by_arm"]
    assert len(p1) == 5
    for ak, info in p1.items():
        assert info["parity_max_abs_diff"] < 1e-9, f"Parity failed on {ak}"
        assert info["max_algebraic_closure_err"] < 1e-12, f"Algebraic closure failed on {ak}"
        assert info["episode_var_decomp"]["var_identity_residual"] < 1e-10
        assert info["episode_var_decomp"]["amplification_ratio_tot_over_raw"] < 1.0

    p2 = data["priority2_boundary_reserve_Bn"]
    assert p2["n_episodes_pooled"] == 600
    assert p2["spearman_B_min_vs_clip0"]["rho"] < -0.75
    assert p2["mean_clip0_given_B_min_lt_1"] > 10.0 * p2["mean_clip0_given_B_min_ge_1"]

    p3 = data["priority3_S_vs_F_correspondence"]
    assert p3["n_controllers_total"] == 26
    assert p3["n_in_S_hurwitz"] == 10
    assert p3["n_in_F_task_sust_ge_0p50"] == 0

    p4 = data["priority4_annealing_trigger_audit"]
    assert p4["L2_first_ep_eta_lt_075"] == 30
    assert any(e["episode"] == 100 and e["sustained_fixation_rate"] == 0.35 for e in p4["L2_intermediate_evals"])

    p5 = data["priority5_conditional_learning_dynamics"]
    assert p5["mean_norm_dd_raw_pre_S"] > 5.0 * p5["mean_norm_dd_raw_in_S"]
