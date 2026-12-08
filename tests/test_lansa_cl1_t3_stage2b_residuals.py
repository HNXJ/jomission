#!/usr/bin/env python3
"""Verification tests for Stage 2B zero-simulation residual dissection."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
for p in (str(ROOT), str(SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import lansa_cl1_t3_stage2b_residuals as res2b  # noqa: E402

OUT_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage2b_residuals" / "stage2b_residuals_summary.json"
REPORT_MD = ROOT / "docs" / "laminar_motif" / "CL1_T3_STAGE2B_RESIDUAL_DISSECTION_2026-12-08.md"


def test_stage2b_residuals_gates_and_identities() -> None:
    synth = res2b.verify_passive_2comp_admittance_synthetic()
    assert synth["ok"] is True
    assert synth["max_rel_err"] < 1e-12

    doc = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert doc["zero_new_simulations"] is True
    assert doc["gates"]["all_ok"] is True
    assert doc["gates"]["max_lfp_closure_rel_err"] < 1e-12
    assert doc["gates"]["max_kirchhoff_err_12ch"] < 1e-12

    pa = doc["part_a_m_layer_dipole_decomposition"]["by_arm"]
    assert pa["A0_Bsoma_C0"]["proj_pA_per_Hz"]["AMPA_soma"]["mean"] < -50_000.0
    assert pa["A0_Bsoma_C0"]["proj_pA_per_Hz"]["AMPA_dend"]["mean"] > 500_000.0

    pb = doc["part_b_lfp_12ch_ab_decomposition"]["ref_guide_tube_200um"]
    for arm in res2b.ARMS:
        assert pb[arm]["descriptive_noncausal_max_r_nonneg_weights"]["reaches_0p60"] is False


def test_stage2b_residuals_figure_and_report() -> None:
    doc = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    fig_p = ROOT / doc["figure"]
    assert fig_p.is_file() and fig_p.stat().st_size > 500
    txt = REPORT_MD.read_text(encoding="utf-8")
    for tok in ("-77,351", "+792,254", "5.45e-16", "+0.2186", "H_CL1_T4", "DO_NOT_EXECUTE"):
        assert tok in txt
