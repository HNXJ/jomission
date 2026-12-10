"""Tests for pre-sealed Fixation learning-stability interventions L0-L4 (seed 2025, k_v=0.0)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY_PATH = ROOT / "results/fixation_boat/stage1_learning_stability_study_2025.json"


def test_fixation_learning_stability_invariants() -> None:
    assert STUDY_PATH.exists(), f"Missing {STUDY_PATH}"
    data = json.loads(STUDY_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.fixation_boat.stage1_learning_stability_study_2025.v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["k_v_autonomous_learning_and_eval"] == 0.0
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0
    assert len(data["pre_execution_protocol_git_sha"]) >= 7

    arms = data["arms"]
    expected = {
        "L0_baseline_replay",
        "L1_opponent_paired_plasticity",
        "L2_settling_plasticity_anneal",
        "L3_settling_exploration_anneal",
        "L4_combined_intervention",
    }
    assert set(arms.keys()) == expected
    assert arms["L0_baseline_replay"]["parity_vs_sealed_L0_max_abs_diff"] < 1e-6

    for ak, arm in arms.items():
        est = arm["estimands"]
        assert est["final_cm_frac_total"] >= 0.5 - 1e-9, f"{ak} violated c >= |d| 50% lower bound"
        assert len(arm["jacobian_probes"]) == 25
        assert len(arm["episode_records"]) == 121

    # Verify L2 improves stability occupancy & lowers late diffusion, while L1 collapses excess common-mode
    assert arms["L2_settling_plasticity_anneal"]["estimands"]["stability_occupancy"] > arms["L0_baseline_replay"]["estimands"]["stability_occupancy"]
    assert arms["L2_settling_plasticity_anneal"]["estimands"]["late_diff_update_norm_80_120"] < arms["L0_baseline_replay"]["estimands"]["late_diff_update_norm_80_120"]
    assert arms["L1_opponent_paired_plasticity"]["estimands"]["final_excess_cm_frac"] < 0.15
    assert arms["L0_baseline_replay"]["estimands"]["total_boundary_return_events"] > 0
