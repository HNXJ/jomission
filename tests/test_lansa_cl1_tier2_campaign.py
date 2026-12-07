#!/usr/bin/env python3
"""Unit & qualification tests for CL1 Tier 2 campaign harness and Phase A NetQual receipts."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_tier2_run as t2r  # noqa: E402


def test_tier2_passive_zsd_monotonic_and_attenuated_by_dendritic_gd():
    z_low_gd = t2r.compute_passive_zsd_band(g_s_nS=10.0, g_d_nS=5.0, g_c_nS=20.0)
    z_high_gd = t2r.compute_passive_zsd_band(g_s_nS=10.0, g_d_nS=25.0, g_c_nS=20.0)
    assert z_low_gd["zsd_10hz_MOhm"] > z_low_gd["zsd_30hz_MOhm"] > z_low_gd["zsd_80hz_MOhm"]
    assert z_high_gd["zsd_ab_mean_MOhm"] < z_low_gd["zsd_ab_mean_MOhm"]


def test_tier2_outcome_classifier_branches():
    def _mk_split(rab=0.2, rgm=0.2, p_endo=1.0, p_field=1.0, sign=1.0):
        c_ok = {"Q00": rab, "Q10": rab, "Q01": rab, "Q11": rab}
        c_gm = {"Q00": rgm, "Q10": rgm, "Q01": rgm, "Q11": rgm}
        return {
            "field_all_SST": {
                "I_real": {
                    rn: {"r_ab": {"cell_means": c_ok}, "r_gm": {"cell_means": c_gm}}
                    for rn in ("unipolar_inf", "ref_guide_tube_200um")
                }
            },
            "primary_contrasts_holm": {
                "I_spike_ab_D_E": {"mean": sign * 1.0, "p_holm": p_endo},
                "I_burst_duty": {"mean": 0.0, "p_holm": 1.0},
                "I_r_ab_gt200": {"mean": sign * 0.1, "p_holm": p_field},
                "I_P_D_over_P_S_gt200": {"mean": 0.0, "p_holm": 1.0},
            },
        }

    assert t2r.classify_cl1_tier2_outcome({}, stop_triggered=True)["classification"] == "CL1_T2_STOP_STATE_TRIGGERED"
    assert t2r.classify_cl1_tier2_outcome({"discovery": _mk_split(0.65, 0.70, 0.03, 0.03), "confirmation": _mk_split(0.62, 0.68, 0.03, 0.03)})["classification"] == "CL1_T2_RECOVERY_AND_DENDRITIC_FEEDBACK"
    assert t2r.classify_cl1_tier2_outcome({"discovery": _mk_split(0.10, 0.20, 0.03, 1.0), "confirmation": _mk_split(0.12, 0.22, 0.03, 1.0)})["classification"] == "CL1_T2_ENDOGENOUS_DENDRITIC_INTERACTION_NO_RECOVERY"
    assert t2r.classify_cl1_tier2_outcome({"discovery": _mk_split(0.10, 0.20, 1.0, 0.03), "confirmation": _mk_split(0.12, 0.22, 1.0, 0.03)})["classification"] == "CL1_T2_FIELD_ONLY_INTERACTION_NO_RECOVERY"
    assert t2r.classify_cl1_tier2_outcome({"discovery": _mk_split(0.10, 0.20, 0.03, 0.03, 1.0), "confirmation": _mk_split(0.12, 0.22, 0.03, 0.03, -1.0)})["classification"] == "CL1_T2_NULL_OR_UNREPLICATED"


def test_phase_a_netqual_summary_receipts():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier2_netqual" / "netqual_summary.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_tier2_netqual.v1"
    assert doc["all_ok"] is True
    assert doc["runtime_float32_stiffness"]["ok"] is True
    assert doc["isopotential_parity_gc1e6"]["ok"] is True
    assert doc["finite_coupling_baselines"]["ok"] is True
    assert doc["finite_coupling_baselines"]["selected_gc_nS"] == 20.0


def test_cl1_tier2_summary_receipts():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier2_2comp" / "summary.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_tier2_2comp.v1"
    assert len(doc["run_receipts"]) == 64
    assert doc["gates"]["all_ok"] is True
    assert doc["outcome"]["classification"] == "CL1_T2_NULL_OR_UNREPLICATED"
    assert doc["outcome"]["recovery_cells"] == []
    assert doc["outcome"]["replicated_primary"] == []
    for k in ("V0", "V1", "V2", "V3"):
        vp = ROOT / doc["visualization"][k]
        assert vp.exists(), f"Missing {k}: {vp}"
    pkt = ROOT / "docs" / "laminar_motif" / "CL1_TIER2_EVIDENCE_PACKET_2026-12-07.md"
    txt = pkt.read_text(encoding="utf-8")
    for k in ("V0", "V1", "V2", "V3"):
        assert doc["visualization"][k] in txt
