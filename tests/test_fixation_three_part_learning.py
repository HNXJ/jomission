"""Tests for pre-sealed Fixation three-part learning rule & component ablations (seed 2025 ONLY; k_v=0.0)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TP_JSON = ROOT / "results/fixation_boat/stage1_three_part_learning_study_2025.json"


def test_three_part_learning_study_and_ablations() -> None:
    assert TP_JSON.exists()
    data = json.loads(TP_JSON.read_text(encoding="utf-8"))

    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["k_v_autonomous_learning_and_eval"] == 0.0
    assert data["development_target_sustained_fixation"] == 0.50
    assert data["frozen_acceptance_criteria_unchanged"] is True
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0
    assert data["protocol_commit_sha"] == "e21fc84"

    arms = data["arms"]
    expected_arms = {
        "T0_baseline_L0",
        "T1_headroom_only",
        "T2_headroom_plus_bounded_mod",
        "T3_headroom_plus_consolidation",
        "T4_full_three_part_rule",
    }
    assert set(arms.keys()) == expected_arms
    assert arms["T0_baseline_L0"]["parity_vs_sealed_L0"] <= 1e-9

    for name, a in arms.items():
        assert len(a["checkpoints"]) == 4, name
        assert a["max_row_norm_final"] > 0.0
        assert 0.0 <= a["stability_occupancy_S"] <= 1.0
