#!/usr/bin/env python3
"""Verification tests for H_CL1_T3 Stage 2A (2x2 A x C shunting-shielding factorial)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import lansa_cl1_t3_stage2a_run as s2a  # noqa: E402

QUAL_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage2a_qual" / "stage2a_qual_summary.json"
SUMMARY_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage2a" / "stage2a_summary.json"
PACKET_MD = ROOT / "docs" / "laminar_motif" / "CL1_T3_STAGE2A_EVIDENCE_PACKET_2026-12-07.md"


def test_stage2a_qual_and_summary_gates_and_classifier() -> None:
    qdoc = json.loads(QUAL_JSON.read_text(encoding="utf-8"))
    assert qdoc["gates"]["all_ok"] is True
    assert qdoc["chosen_i_som_s_pA"] == 700.0

    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    assert doc["gates"]["all_ok"] is True
    assert doc["scope"]["total_2x2_runs"] == 32
    assert doc["scope"]["factor_b_tested"] is False
    assert doc["gates"]["max_probe_diff_pA"] == 0.0
    assert doc["gates"]["max_cov_identity_rel_err"] < 1e-4
    assert doc["gates"]["max_decomp_rel_err"] < 1e-12
    assert doc["gates"]["max_kirchhoff_err"] < 1e-12

    ps = doc["per_seed_2x2_arrays"]
    re_cls = s2a.classify_stage2a_outcome(
        np.array(ps["A0_B0_C0_G_MS"]), np.array(ps["A1_B0_C0_G_MS"]),
        np.array(ps["A0_B0_C1_G_MS"]), np.array(ps["A1_B0_C1_G_MS"]),
        np.array(ps["A0_B0_C0_DAI"]), np.array(ps["A1_B0_C0_DAI"]),
        np.array(ps["A0_B0_C1_DAI"]), np.array(ps["A1_B0_C1_DAI"]),
        np.array(ps["gsst_A0_C1"]) - np.array(ps["gsst_A0_C0"]),
        np.array(ps["gsst_A1_C1"]) - np.array(ps["gsst_A1_C0"]),
    )
    assert re_cls["classification"] == doc["outcome"]["classification"] == "STAGE2A_NO_SHIELDING_INTERACTION_NULL"
    assert np.isclose(
        re_cls["primary_holm"]["I_log_G_FF"]["mean"],
        doc["outcome"]["primary_holm"]["I_log_G_FF"]["mean"],
    )


def test_stage2a_viz_and_evidence_packet_present() -> None:
    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    for key in ("V0", "V1", "V2", "V3", "fig1", "fig2"):
        p = ROOT / doc["visualization"][key]
        assert p.is_file() and p.stat().st_size > 500

    txt = PACKET_MD.read_text(encoding="utf-8")
    for token in ("STAGE2A_NO_SHIELDING_INTERACTION_NULL", "-0.03806", "+0.07615", "700.0 pA", "+12.82 nS", "+7.22 nS"):
        assert token in txt
