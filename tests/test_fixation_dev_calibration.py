"""Tests for Stage 0 Fixation Boat development calibration (seed 2025 only, R1-R4 pass, P1/N1 controls)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_fixation_dev_calibration_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/dev_calibration_r1_r4_and_v1.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jaxfne_version"] == "0.5.13"

    cal = data["full_calibrated_r1_r4"]
    assert cal["g_d"] == 2.0
    assert cal["R1"]["E_rate_Hz"] == 0.0 and cal["R1"]["PV_rate_Hz"] == 0.0
    assert 1.0 <= cal["R2"]["E_rate_Hz"] <= 100.0
    assert len(cal["R3"]["positions"]) == 4
    assert all(p["diff_Hz"] > 0.0 for p in cal["R3"]["positions"])
    assert cal["R4"]["max_neuron_rate_Hz"] <= 100.0

    hist = data["full_historical_gd24_r1_r4"]
    assert hist["R2"]["E_rate_Hz"] == 250.0
    assert hist["R4"]["max_neuron_rate_Hz"] > 100.0

    rast = data["v1_1s_raster"]
    assert rast["duration_ms"] == 1000
    assert len(rast["spike_times_ms"]) > 0

    cl = data["closed_loop_dev_2025"]
    assert cl["restoring_k"] == 0.0
    assert cl["N1_zero_action"]["acquisition_rate"] == 0.0
    assert cl["P1"]["acquisition_rate"] > cl["N1_zero_action"]["acquisition_rate"]
    assert cl["P1"]["steady_median_episode_wall_s"] > 0.0
