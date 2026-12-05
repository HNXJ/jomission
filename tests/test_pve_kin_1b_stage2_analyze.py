"""Tier-0 known-answer tests for scripts/pve_kin_1b_stage2_analyze.py."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pve_kin_1b_stage2_analyze as an  # noqa: E402


def test_k1_planted_spectra_lminus_lplus_and_holm_m3():
    k1 = an.k1_synthetic_check()
    assert k1["ok"] is True
    assert k1["planted_good_r_gm"] > k1["planted_bad_r_gm"] + 0.5
    assert k1["lplus_80_power"] > 1e4 and k1["lminus_80_power"] < 1e-12
    assert abs(k1["holm_m3_first"] - 6.0 / 1024.0) < 1e-12


def test_coh_band_mean_known_answer():
    f = np.arange(0.0, 151.0)
    S = np.zeros((151, 3, 3), dtype=np.complex128)
    S[:, 0, 0] = 4.0
    S[:, 1, 1] = 4.0
    S[(f >= 50) & (f <= 80), 0, 1] = 2.0  # |2|^2 / (4*4) = 0.25
    assert abs(an._coh_band_mean(S, f, 0, 1, 50.0, 80.0) - 0.25) < 1e-12
    assert abs(an._coh_band_mean(S, f, 0, 1, 10.0, 30.0) - 0.0) < 1e-12


def test_outcome_classifications_all_branches():
    arms_ok = {a: {"tier3_Lminus_s015": {"mean_r_ab_150": 0.75}} for a in an.ARM_ORDER}
    arms_ab_bad = {a: {"tier3_Lminus_s015": {"mean_r_ab_150": 0.45 if a == "A2_tau3p0_rm" else 0.75}} for a in an.ARM_ORDER}

    c_rec = [
        {"arm_a": "A2_tau3p0_rm", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.25, "p_holm": 0.006}, "r_ab_150_Lminus_s015": {"mean_diff": 0.02}, "m_mod_50_80_db": {"mean_diff": 8.0, "p_holm": 0.006}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "W1_tau8_matchA1", "r_gm_150_Lminus_s015": {"mean_diff": 0.20, "p_holm": 0.006}, "r_ab_150_Lminus_s015": {"mean_diff": 0.01}, "m_mod_50_80_db": {"mean_diff": 5.0, "p_holm": 0.006}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.22, "p_holm": 0.006}, "r_ab_150_Lminus_s015": {"mean_diff": 0.02}, "m_mod_50_80_db": {"mean_diff": 6.0, "p_holm": 0.006}},
    ]
    assert an.classify_stage2_outcome(c_rec, arms_ok, True)["classification"] == "MOTIF_RECOVERED"
    assert an.classify_stage2_outcome(c_rec, arms_ab_bad, True)["classification"] == "GAMMA_RECOVERED_AB_DETERIORATED"
    assert an.classify_stage2_outcome(c_rec, arms_ok, False)["classification"] == "STOP_UNSTABLE"

    # Delta r_ab <= -0.10 deterioration even if mean_r_ab >= 0.6
    c_ab_drop = [
        dict(c_rec[0], r_ab_150_Lminus_s015={"mean_diff": -0.12}),
        c_rec[1],
        c_rec[2],
    ]
    assert an.classify_stage2_outcome(c_ab_drop, arms_ok, True)["classification"] == "GAMMA_RECOVERED_AB_DETERIORATED"

    # STRENGTH_ARTIFACT: A1 vs Ref recovers r_gm, A1 vs W1 is small, A2 vs Ref is small
    c_str = [
        {"arm_a": "A2_tau3p0_rm", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.05, "p_holm": 0.5}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 1.0, "p_holm": 0.2}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "W1_tau8_matchA1", "r_gm_150_Lminus_s015": {"mean_diff": 0.02, "p_holm": 0.6}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 0.5, "p_holm": 0.3}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.20, "p_holm": 0.006}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 4.0, "p_holm": 0.006}},
    ]
    assert an.classify_stage2_outcome(c_str, arms_ok, True)["classification"] == "STRENGTH_ARTIFACT"

    c_null = [
        {"arm_a": "A2_tau3p0_rm", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.01, "p_holm": 0.9}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 0.2, "p_holm": 0.8}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "W1_tau8_matchA1", "r_gm_150_Lminus_s015": {"mean_diff": 0.01, "p_holm": 0.9}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 0.1, "p_holm": 0.8}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.01, "p_holm": 0.9}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 0.2, "p_holm": 0.8}},
    ]
    assert an.classify_stage2_outcome(c_null, arms_ok, True)["classification"] == "COUPLED_NULL"
