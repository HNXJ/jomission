"""Read-only regression and seed-guard tests for Fixation gain compensation, credit oracle, and causal learning."""
from __future__ import annotations

import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from run_fixation_stage1_mechanistic_dissection import _guard_seed  # noqa: E402

RECEIPT_PATH = ROOT / "results" / "fixation_boat" / "stage1_gain_compensation_and_credit_oracle_2025.json"


def test_seed_2026_strictly_guarded() -> None:
    with pytest.raises(ValueError):
        _guard_seed(2026)


def test_gain_compensation_and_credit_oracle_receipt() -> None:
    assert RECEIPT_PATH.exists(), f"Missing receipt: {RECEIPT_PATH}"
    data = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "fixation_stage1_gain_compensation_and_credit_oracle_v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jit_equivalence_check"]["bit_identical"] is True

    p1 = data["part1_nonlinear_gain_compensation"]
    for cname in (
        "I0_native_baseline",
        "I1_operating_point_bias",
        "I2_gain_scheduling",
        "I3_distributed_recruitment",
        "I4_combined_recruitment_plus_sched",
    ):
        assert 0.0 <= p1[cname]["sustained_fixation_rate"] <= 1.0
        assert "vs_I0" in p1[cname]

    p2 = data["part2_lagged_credit_and_oracle"]
    assert "W_ep15" in p2["finite_diff_oracles"]
    assert "W_ep100" in p2["finite_diff_oracles"]
    assert len(p2["cov_m_ed_fast_tau0p10"]) == 21

    p3 = data["part3_closed_loop_learning"]
    for aname in (
        "A0_baseline_learning",
        "A1_timing_corrected_elig",
        "A2_distributed_recruitment_only",
        "A3_combined_timing_plus_recruitment",
    ):
        assert 0.0 <= p3[aname]["eval"]["sustained_fixation_rate"] <= 1.0
        assert "vs_A0" in p3[aname]
