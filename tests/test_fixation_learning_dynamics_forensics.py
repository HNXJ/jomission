"""Tests for Fixation learning-dynamics vector field & exit-mechanism forensics (seed 2025)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORENSICS_PATH = ROOT / "results/fixation_boat/stage1_learning_dynamics_forensics_2025.json"


def test_fixation_learning_dynamics_forensics_invariants() -> None:
    assert FORENSICS_PATH.exists(), f"Missing {FORENSICS_PATH}"
    data = json.loads(FORENSICS_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.fixation_boat.stage1_learning_dynamics_forensics_2025.v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0

    pa = data["part_a_all_15_sealed_arms"]
    assert pa["n_arms_analyzed"] == 15
    assert pa["stability_transitions_20ep"]["stable_checkpoints_with_next"] == 11
    assert pa["stability_transitions_20ep"]["exited_stability"] == 5
    assert pa["aggregate_common_mode_fractions"]["mean_cm_frac_total"] > 0.80

    pb = data["part_b_episode_wise_replays"]
    for arm in ("lyap_av0p15__tau_0p8", "A5_H1_H2_H3_combined"):
        assert pb[arm]["replay_parity_max_abs_diff"] < 1e-6
        assert len(pb[arm]["episode_records"]) == 121
        assert pb[arm]["episode_vector_field_summary"]["peclet_kp"] < 0.15
    assert pb["lyap_av0p15__tau_0p8"]["episode_vector_field_summary"]["first_absorbing_zero_episode"]["W_negx_pospx"] == 97
