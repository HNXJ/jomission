"""Tests for Fixation Stage 1 spiking development qualification (seed 2025 only, seed 2026 locked)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_fixation_stage1_dev_qualification_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/stage1_dev_qualification_2025.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))

    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jaxfne_version"] == "0.5.13"

    jit_eq = data["jit_equivalence_check"]
    assert jit_eq["bit_identical"] is True
    assert jit_eq["max_spike_diff"] == 0

    arms = data["arms"]
    assert len(arms) == 10
    assert arms["P1"]["acquisition_rate"] == 1.0
    assert arms["N1_zero_action"]["acquisition_rate"] == 0.0
    assert arms["N1_zero_action"]["sustained_fixation_rate"] == 0.0
    assert arms["S6_case1_unsigned"]["kp_eff_restoring"] == 0.0
    assert arms["S7_case3_scalar"]["kp_eff_restoring"] == 0.0
    assert arms["S4_rpe_homeostatic"]["kp_eff_restoring"] > 0.0
    assert arms["S4_rpe_homeostatic"]["cap_engagement_fraction"] > 0.05

    # Distinct behavioral metrics present on every arm
    for arm in arms.values():
        for key in (
            "acquisition_rate",
            "sustained_fixation_rate",
            "escape_probability_overall",
            "mean_occupancy",
            "rmst_10s_s",
            "eval_wall_s",
        ):
            assert key in arm

    assert data["total_stage1_gpu_wall_s"] > 0.0
    assert len(data["v2_s4_1s_raster"]["spike_times_ms"]) > 0
