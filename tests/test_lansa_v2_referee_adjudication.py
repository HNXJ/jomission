"""Tests for LANSA v2 referee findings forensic adjudication and frozen PDF invariance."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADJ_PATH = ROOT / "results/anatomy/lansa_v2_referee_adjudication.json"


def test_lansa_v2_referee_adjudication_complete_and_frozen_invariant() -> None:
    assert ADJ_PATH.exists(), f"Missing {ADJ_PATH}"
    data = json.loads(ADJ_PATH.read_text(encoding="utf-8"))
    assert data["schema"] == "jomission.lansa_v2.referee_adjudication.v1"
    assert data["zero_spiking_simulations"] is True
    assert data["n_findings_adjudicated"] == 9
    assert data["n_requiring_resimulation"] == 0

    for rel, info in data["frozen_artifacts_verified_byte_identical"].items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert actual == info["sha256"], f"Frozen PDF modified: {rel}"
        assert info["matches_frozen"] is True

    by_id = {f["finding_id"]: f for f in data["findings"]}
    assert set(by_id.keys()) == {f"F{i}" for i in range(1, 10)}

    # F1 & F2 transcription checks
    assert by_id["F1"]["code_implements_exact_derivative"] is True
    assert by_id["F1"]["supplement_has_linear_norm_typo"] is True
    assert by_id["F2"]["verified_in_script_and_tex"] is True

    # F4 432 vs 324 ANOVA
    f4 = by_id["F4"]
    assert f4["reproduction_parity_err_vs_stored_432"] < 1e-12
    assert f4["admissible_324_r_ab"]["n_cells"] == 324
    assert f4["admissible_324_r_ab"]["main_eta2"]["R_reference"] > 0.65
    assert f4["conclusion_preserved"] is True

    # F5 referencing DPI & conditioning
    f5 = by_id["F5"]
    assert f5["csd_constant_reference_invariance_err"] < 1e-12
    for ref_name in ("ref_pia_0um", "ref_guide_tube_200um"):
        ref_info = f5["referenced_operators"][ref_name]
        assert ref_info["dpi_holds_le_1"] is True
        assert ref_info["kappa_referenced"] > ref_info["kappa_unreferenced"]

    # F6 exact continuous root
    f6 = by_id["F6"]
    assert abs(f6["exact_continuous_root_unnorm_mm"] - 0.200458) < 1e-4
    assert abs(f6["exact_continuous_root_per_channel_mm"] - f6["exact_continuous_root_unnorm_mm"]) < 1e-12

    # F7 r0 sensitivity
    f7 = by_id["F7"]["r0_sensitivity"]
    assert f7["r0_0.08mm"]["c4_count"] == 4
    assert f7["r0_0.10mm"]["kappa_lfp"] > f7["r0_0.10mm"]["kappa_csd"]
    assert f7["r0_0.12mm"]["kappa_lfp"] > f7["r0_0.12mm"]["kappa_csd"]

    # F8 OLS exclusions & power
    f8 = by_id["F8"]
    assert set(f8["excluded_3_areas"]) == {"7A", "PMD", "V3"}
    assert 0.20 < f8["two_sided_ols_power_n8_alpha05"]["r_0.50"] < 0.25

    # F9 P-SST-1 baseline
    assert by_id["F9"]["p_sst_1_baseline_in_code"] is True
