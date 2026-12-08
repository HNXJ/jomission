#!/usr/bin/env python3
"""Verification tests for H_CL1_T3 Stage 2B (2x2 Factor A x Factor B at C0)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
for p in (str(ROOT), str(SCRIPTS)):
    if p not in sys.path:
        sys.path.insert(0, p)

import lansa_cl1_t3_stage2b_run as s2b  # noqa: E402

QUAL_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage2b_qual" / "stage2b_qual_summary.json"
SUMMARY_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage2b" / "stage2b_summary.json"
PACKET_MD = ROOT / "docs" / "laminar_motif" / "CL1_T3_STAGE2B_EVIDENCE_PACKET_2026-12-07.md"


def test_stage2b_qual_summary_and_synthetic_dipole() -> None:
    qdoc = json.loads(QUAL_JSON.read_text(encoding="utf-8"))
    assert qdoc["gates"]["all_ok"] is True
    assert qdoc["canonical_emitter_pin"]["ok"] is True
    synth = s2b.verify_dipole_phase_estimator_synthetic()
    assert synth["ok"] is True
    assert synth["inverted_180_ctrl"]["cos_dphi"] < -0.95
    assert synth["inphase_0_ctrl"]["cos_dphi"] > 0.95


def test_stage2b_summary_gates_and_classifier() -> None:
    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    assert doc["gates"]["all_ok"] is True
    assert doc["scope"]["total_2x2_runs"] == 32
    assert doc["scope"]["n_new_bsoma_runs"] == 16
    assert doc["scope"]["n_reused_bdend_runs"] == 16
    assert doc["gates"]["max_probe_diff_pA"] == 0.0
    assert doc["gates"]["max_cov_identity_rel_err"] < 1e-4
    assert doc["gates"]["max_decomp_rel_err"] < 1e-12
    assert doc["gates"]["max_kirchhoff_err"] < 1e-12

    ps = doc["per_seed_2x2_arrays"]
    re_cls = s2b.classify_stage2b_outcome(
        np.array(ps["A0_B0_C0_G_SM_ab"]), np.array(ps["A1_B0_C0_G_SM_ab"]),
        np.array(ps["A0_Bsoma_C0_G_SM_ab"]), np.array(ps["A1_Bsoma_C0_G_SM_ab"]),
        np.array(ps["A0_B0_C0_DAI_SM_ab"]), np.array(ps["A1_B0_C0_DAI_SM_ab"]),
        np.array(ps["A0_Bsoma_C0_DAI_SM_ab"]), np.array(ps["A1_Bsoma_C0_DAI_SM_ab"]),
        np.array(ps["A0_cos_dphi_ab"]), np.array(ps["A1_cos_dphi_ab"]),
        np.array(ps["M_AMPA_soma_A0_Bsoma"]) - np.array(ps["M_AMPA_soma_A0_Bdend"]),
        np.array(ps["M_AMPA_soma_A1_Bsoma"]) - np.array(ps["M_AMPA_soma_A1_Bdend"]),
    )
    assert re_cls["classification"] == doc["outcome"]["classification"] == "STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP"
    for k in ("Delta_G_FB_ab", "Delta_DAI_SM_ab", "Cos_Dipole_Flip_ab"):
        assert np.isclose(re_cls["primary_holm"][k]["mean"], doc["outcome"]["primary_holm"][k]["mean"])
        assert np.isclose(re_cls["primary_holm"][k]["p_holm"], doc["outcome"]["primary_holm"][k]["p_holm"])


def test_stage2b_viz_and_evidence_packet_present() -> None:
    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    for key in ("V0", "V1", "V2", "V3", "fig1", "fig2"):
        p = ROOT / doc["visualization"][key]
        assert p.is_file() and p.stat().st_size > 500

    txt = PACKET_MD.read_text(encoding="utf-8")
    for token in ("STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP", "-0.21594", "-0.63636", "+0.30345", "+84.02", "+196.10"):
        assert token in txt
