"""Unit tests for LANSA exact non-identifiability vs. ill-conditioning and propagated LFP noise covariance."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_lansa_noise_and_identifiability_receipt() -> None:
    res_path = ROOT / "results/anatomy/lansa_noise_and_identifiability.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True

    ex = data["exact_vs_illconditioned"]
    assert ex["A_LFP_matched"]["numerical_rank"] == 20
    assert ex["A_LFP_matched"]["nullspace_dim"] == 0
    assert ex["A_LFP_underdetermined"]["nullspace_dim"] >= 19
    assert ex["A_LFP_underdetermined"]["silent_lfp_norm"] < 1e-13
    assert ex["A_CSD_interior"]["nullspace_dim"] == 1
    assert ex["A_CSD_interior"]["boundary_linear_null_norm"] < 1e-12

    pn = data["propagated_lfp_noise"]
    sw = {round(row["corr_length_mm"], 2): row for row in pn["noise_sweep"]}
    for row in pn["noise_sweep"]:
        assert row["snr_csd_whitened"] <= row["snr_lfp_whitened"] + 1e-12
    assert sw[0.0]["raw_ratio_csd_over_lfp"] < 1.0
    assert sw[0.40]["raw_ratio_csd_over_lfp"] > 1.0

    tax = data["constraint_epistemic_taxonomy"]
    assert set(tax.keys()) == {
        "INDEPENDENT_MEASURED_OR_PHYSICAL",
        "NON_BINDING_ON_TESTED_GRID",
        "ASSUMED_OR_WORKING",
    }
