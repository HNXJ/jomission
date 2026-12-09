"""Tests for Fixation 3x3 reward- vs eligibility-timescale factorial at k_v=0.0 (seed 2025)."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY_PATH = ROOT / "results/fixation_boat/stage1_timescale_factorial_2025.json"


def test_fixation_timescale_factorial_invariants() -> None:
    assert STUDY_PATH.exists(), f"Missing {STUDY_PATH}"
    data = json.loads(STUDY_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.fixation_boat.stage1_timescale_factorial_2025.v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["k_v_autonomous_learning_and_eval"] == 0.0
    assert data["jit_equivalence_check"]["max_spike_diff"] == 0

    lqr = data["normative_lqr_reference"]
    assert abs(lqr["kp_star"] - 1.0) < 1e-9
    assert abs(lqr["kd_star"] - (math.sqrt(2.5) - 0.5)) < 1e-6
    assert lqr["sustained_fixation_rate"] == 1.0
    assert 35.0 < lqr["normative_J_mean"] < 45.0

    arms = data["factorial_3x3_arms"]
    assert len(arms) == 9
    for k, v in arms.items():
        assert v["normative_J_mean"] > lqr["normative_J_mean"]
    assert arms["lyap_av0p15__tau_0p15"]["normative_J_mean"] < arms["lyap_av1p0__tau_0p15"]["normative_J_mean"]
    assert arms["lyap_av0p15__tau_0p8"]["sustained_fixation_rate"] == 0.10
