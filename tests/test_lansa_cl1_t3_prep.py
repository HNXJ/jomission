#!/usr/bin/env python3
"""Tests for H_CL1_T3 analytical prep and JaxFNE Phase B consumer parity."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))


def test_cl1_t3_analytical_predictions_receipts():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier3_prep" / "analytical_predictions.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_t3_analytical.v1"
    assert doc["zero_new_simulations"] is True
    assert doc["gates"]["all_ok"] is True
    assert doc["gates"]["max_reciprocity_err_MOhm"] < 1e-12
    assert doc["gates"]["max_uniform_mode_residue_norm"] < 1e-15
    assert doc["gates"]["all_8_mejias_corners_stable"] is True
    assert doc["gates"]["fig1_text_overlaps"] == 0
    assert (ROOT / doc["figure"]).is_file()
    # Dipole phase flip between soma vs dend AMPA > 140 deg
    assert doc["impedance_and_dipole_2comp"]["Q00_dend_SST_conf"]["dipole_phase_diff_15hz_deg"] > 170.0
    # Mazzoni M3 K=3 captures > 97% H2 energy
    assert doc["jaxfne_mazzoni_m3_reuse"]["S_GT1a_standard"]["h2_by_k"]["3"]["exact_h2_energy_captured"] > 0.97
    assert doc["jaxfne_mazzoni_m3_reuse"]["S_GT1b_distal"]["h2_by_k"]["3"]["exact_h2_energy_captured"] > 0.97
    # Mejias Factor A (FF soma) lifts M->S gamma DAI
    c = doc["jaxfne_mejias_3layer_pole_residue"]["corners"]
    assert c["A1_B0_C0"]["dai_M_to_S_gm_mean"] > c["A0_B0_C0"]["dai_M_to_S_gm_mean"]


def test_cl1_t3_phase_b_consumer_parity_receipts():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier3_prep" / "phase_b_consumer_parity.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_t3_phase_b_consumer_parity.v1"
    assert doc["zero_large_scale_simulations"] is True
    assert doc["gates"]["all_ok"] is True
    cp = doc["consumer_parity"]
    assert cp["total_spikes"] > 0
    assert cp["sources_equals_I_ax_solved"] is True
    assert max(cp["simulate_vs_direct_max_diff"].values()) == 0.0
    assert max(cp["tier2_c572d5b7_vs_phase_b_ddeca0a9_max_diff"].values()) == 0.0
    # OCMA stiff-coupling fix has < 1e-3 pA difference at gc=20 nS and < 1e-6 rel err at gc=1e6
    sc = doc["ocma_stiff_coupling_audit"]
    assert sc["gc_20"]["naive_f32_abs_err_pA"] < 1e-3
    assert sc["gc_1000000"]["ocma_alg_f32_rel_err"] < 1e-6
    # gL_exp_nS = gLs + gLd matches 1-comp AdEx f-I whereas gLs breaks it
    gl = doc["gl_exp_semantics_audit"]
    assert gl["isopotential_1c_spikes_2s"] == gl["gL_exp_sum_10nS_spikes_2s"]
    assert gl["gL_exp_soma_5nS_spikes_2s"] != gl["isopotential_1c_spikes_2s"]
