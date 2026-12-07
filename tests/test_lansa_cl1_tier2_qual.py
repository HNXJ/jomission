#!/usr/bin/env python3
"""Unit & analytical qualification tests for CL1 Tier 2 minimal AdEx2Comp (P0/P1).

Zero Tier 2 network simulations executed.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_tier2_qual as t2q  # noqa: E402


def test_q1_to_q4_analytical_controls():
    assert t2q.qualify_q1_decoupling()["ok"] is True
    assert t2q.qualify_q2_isopotential()["ok"] is True
    assert t2q.qualify_q3_passive_impedance()["ok"] is True
    assert t2q.qualify_q4_conservation()["ok"] is True


def test_q5_to_q8_convergence_reduction_and_targeting():
    assert t2q.qualify_q5_convergence_and_covariance()["ok"] is True
    assert t2q.qualify_q6_jaxfne_reduction()["ok"] is True
    res78 = t2q.qualify_q7_q8_targeting()
    assert res78["q7_positive_control"]["ok"] is True
    assert res78["q8_negative_control"]["ok"] is True


def test_tier2_qual_summary_receipts():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier2_qual" / "qual_summary.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_tier2_qual.v1"
    assert doc["all_ok"] is True
    assert doc["Q1_decoupling"]["max_abs_Vs_diff_mV"] == 0.0
    assert doc["Q4_current_conservation"]["max_kirchhoff_err_pA"] < 1e-9
    assert doc["Q5_dt_convergence_and_covariance"]["max_cov_identity_rel_err"] < 1e-13
    assert doc["Q8_targeting_negative_control"]["max_abs_Vs_diff_dend_sst_vs_no_sst_mV"] == 0.0
    assert doc["tier1_realized_charge_covariance_decomp"]["max_identity_rel_err"] < 1e-12
    for fname in (
        "fig1_adex2comp_q1_q8_qualification.png",
        "fig2_tier1_charge_covariance_and_tier2_comparability.png",
    ):
        assert (ROOT / "results" / "viz" / "lansa_cl1_tier2_qual" / fname).is_file()
