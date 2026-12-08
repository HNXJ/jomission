#!/usr/bin/env python3
"""Unit and qualification tests for H_CL1_T3 Stage 1 pre-execution seal."""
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

QUAL_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_stage1_qual" / "stage1_qual_summary.json"
SEAL_MD = ROOT / "docs" / "laminar_motif" / "SEAL_CL1_T3_STAGE1_2026-12-07.md"


def test_multisine_orthogonality_zero_mean_and_matched_band_centers() -> None:
    n_steps = 80000  # 8.0 s at 0.1 ms
    um1, us1, _ = s1q.build_orthogonal_multisine(n_steps, 0.1, seed=3, a_tone_pA=2.5)
    um2, us2, _ = s1q.build_orthogonal_multisine(n_steps, 0.1, seed=3, a_tone_pA=2.5)
    assert np.array_equal(um1, um2)
    assert np.array_equal(us1, us2)

    # Post-discard 6.0 s = 15 x 0.4 s periods at 1 ms
    um_1ms = um1[20000:].reshape(6000, 10).mean(axis=1)
    us_1ms = us1[20000:].reshape(6000, 10).mean(axis=1)
    assert abs(float(np.mean(um_1ms))) < 1e-12
    assert abs(float(np.mean(us_1ms))) < 1e-12

    Um = np.fft.rfft(um_1ms.reshape(15, 400), axis=1)
    Us = np.fft.rfft(us_1ms.reshape(15, 400), axis=1)
    im = [int(round(f / s1q.DF_HZ)) for f in (s1q.F_M_AB + s1q.F_M_GM)]
    is_ = [int(round(f / s1q.DF_HZ)) for f in (s1q.F_S_AB + s1q.F_S_GM)]
    assert float(np.max(np.abs(Um[:, is_]))) < 1e-10
    assert float(np.max(np.abs(Us[:, im]))) < 1e-10

    assert np.isclose(np.mean(s1q.F_M_AB), np.mean(s1q.F_S_AB))
    assert np.isclose(np.mean(s1q.F_M_GM), np.mean(s1q.F_S_GM))


def test_synthetic_estimator_positive_negative_and_decoupled_controls() -> None:
    res = s1q.verify_transfer_estimator_synthetic()
    assert res["ok"] is True
    assert res["ff_enhanced_case"]["classification"] == "STAGE1_FF_ENHANCEMENT_SUPPORTED"
    assert res["rev_suppressed_only_case"]["classification"] == "STAGE1_DAI_VIA_REVERSE_SUPPRESSION_NOT_FF_ENHANCEMENT"
    assert res["decoupled_max_abs_G"] < 0.005


def test_stage1_qual_receipt_and_seal_guards() -> None:
    doc = json.loads(QUAL_JSON.read_text(encoding="utf-8"))
    assert doc["gates"]["all_ok"] is True
    assert doc["stage1_scope"]["n_runs"] == 16
    assert doc["stage1_scope"]["tests_routing_x_sst_interaction"] is False

    pin = doc["canonical_jaxfne_pin"]
    assert pin["canonical_jaxfne_code_sha"].startswith("3153d973")
    assert pin["jaxfne_dir_diff_since_3153d973"] == ""
    assert pin["spec_gl_exp_nS_aligned"] is True
    assert pin["delta_parity_n12"]["edge_compartment_vs_receptor_comp_max_diff"]["I_ax_solved_pA"] == 0.0

    assert doc["probe_qualification"]["probe_matched_max_diff_pA"] == 0.0
    assert doc["probe_qualification"]["max_relative_rate_distortion"] < 0.05
    assert doc["probe_qualification"]["min_self_snr_gamma"] >= 3.0
    assert doc["smoke_1s_seed1"]["CTRL_GC0"]["max_abs_iax_solved_sum_pA"] == 0.0

    for key in ("V0", "V1"):
        p = ROOT / doc["visualization"][key]
        assert p.is_file() and p.stat().st_size > 1000

    txt = SEAL_MD.read_text(encoding="utf-8")
    for token in ("DO_NOT_EXECUTE", "0.0078125", "F1", "F2", "F3", "NOT** test the routing"):
        assert token in txt
