"""Read-only regression and seed-guard tests for Fixation spiking realization & T4 forensics."""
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

RECEIPT_PATH = ROOT / "results" / "fixation_boat" / "stage1_spiking_realization_and_t4_forensics_2025.json"


def test_seed_2026_strictly_guarded() -> None:
    with pytest.raises(ValueError):
        _guard_seed(2026)


def test_fixation_spiking_realization_and_t4_forensics_receipt() -> None:
    assert RECEIPT_PATH.exists(), f"Missing receipt: {RECEIPT_PATH}"
    data = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "fixation_stage1_spiking_realization_and_t4_forensics_v1"
    assert data["seed_used"] == 2025
    assert data["held_out_seed_2026_touched"] is False
    assert data["jit_equivalence_check"]["bit_identical"] is True

    p1 = data["part1_spiking_realization_bridge"]
    assert "tau_lif_s" in p1["lif_characterization"]
    for cname in (
        "B0_linear_colored_noise",
        "B1_static_fI_nonlinearity_colored_noise",
        "B2_linear_plus_lif_lag_colored_noise",
        "B3_linear_plus_discrete_poisson_noise",
        "B4_static_fI_plus_lag_plus_poisson",
        "B5_native_spiking_C1",
    ):
        row = p1["conditions"][cname]
        assert 0.0 <= row["sustained_fixation_rate"] <= 1.0
        assert "vs_B0" in row and "vs_B5" in row

    p2 = data["part2_t4_negative_damping_forensics"]
    for arm in ("T0_baseline_L0", "T1_headroom_only", "T2_headroom_plus_bounded_mod"):
        row = p2[arm]
        assert "skewness" in row["mod_raw_stats"]
        assert "unclipped_mod" in row["counterfactual_delta_kd_raw"]
        assert "symmetric_tanh_2" in row["counterfactual_delta_kd_raw"]
        assert "zero_mean_clipped_mod" in row["counterfactual_delta_kd_raw"]
