"""Tests for Fixation Stage 1 mechanistic dissection (seed 2025 only, seed 2026 locked)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_fixation_stage1_dissection_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/stage1_mechanistic_dissection_2025.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))

    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jaxfne_version"] == "0.5.13"
    assert data["jit_equivalence_check"]["bit_identical"] is True
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0

    decomp = data["part_a_policy_decomposition"]
    assert "S4_rpe_homeostatic" in decomp
    assert "S3_rpe_centered" in decomp
    assert "S5_fast_stdp_20ms" in decomp
    for arm in decomp.values():
        assert len(arm["quadrant_jacobians"]) == 4

    cf = data["part_b_2x2_counterfactual"]
    assert len(cf) == 5

    kv = data["part_c1_kv_eval_ablation"]
    assert set(kv.keys()) == {"kv_0.0", "kv_0.3", "kv_0.6", "kv_1.2"}

    zkv = data["part_c2_zero_kv_learning"]
    assert "S4_pos_only_kv0" in zkv
    assert "S4_neural_vel_kv0" in zkv
    assert data["total_dissection_gpu_wall_s"] > 0.0
