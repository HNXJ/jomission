#!/usr/bin/env python3
"""Verification tests for H_CL1_T3 Stage 1 executed campaign (16 runs)."""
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

import lansa_cl1_t3_stage1_qual as s1q  # noqa: E402

SUMMARY_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage1" / "stage1_summary.json"
PACKET_MD = ROOT / "docs" / "laminar_motif" / "CL1_T3_STAGE1_EVIDENCE_PACKET_2026-12-07.md"


def test_stage1_campaign_summary_gates_and_classifier_parity() -> None:
    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    assert doc["gates"]["all_ok"] is True
    assert doc["scope"]["n_runs"] == 16
    assert doc["scope"]["tests_routing_x_sst_interaction"] is False
    assert doc["gates"]["max_probe_diff_pA"] == 0.0
    assert doc["gates"]["max_cov_identity_rel_err"] < 1e-4
    assert doc["gates"]["max_decomp_rel_err"] < 1e-12
    assert doc["gates"]["max_kirchhoff_err"] < 1e-12
    assert doc["probe_non_distortion_vs_tier2_q00"]["lt_5pct"] is True

    ps = doc["per_seed_paired_arrays"]
    re_cls = s1q.classify_stage1_outcome(
        np.array(ps["A1_abs_G_MS_gm"]) - np.array(ps["A0_abs_G_MS_gm"]),
        np.array(ps["A1_abs_G_SM_gm"]) - np.array(ps["A0_abs_G_SM_gm"]),
        np.array(ps["A1_DAI_G_gm"]) - np.array(ps["A0_DAI_G_gm"]),
        stop_triggered=False,
        alpha=0.05,
    )
    assert re_cls["classification"] == doc["outcome"]["classification"] == "STAGE1_FF_ENHANCEMENT_SUPPORTED"
    assert np.isclose(
        re_cls["primary_holm"]["Delta_G_FF_gm"]["mean"],
        doc["outcome"]["primary_holm"]["Delta_G_FF_gm"]["mean"],
    )


def test_stage1_viz_and_evidence_packet_present() -> None:
    doc = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    for key in ("V0", "V1", "V2", "V3", "fig1", "fig2"):
        p = ROOT / doc["visualization"][key]
        assert p.is_file() and p.stat().st_size > 500

    txt = PACKET_MD.read_text(encoding="utf-8")
    for token in ("STAGE1_FF_ENHANCEMENT_SUPPORTED", "+0.24363", "+0.99232", "0.015625", "1.43%", "NOT** test the routing"):
        assert token in txt
