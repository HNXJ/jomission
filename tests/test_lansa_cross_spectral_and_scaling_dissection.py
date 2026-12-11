"""Read-only regression and planted-defect tests for cross-spectral, scaling, and noise-matched HDP dissection."""
from __future__ import annotations

import inspect
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import endogenous_covariance as ec  # noqa: E402

RECEIPT_PATH = ROOT / "results" / "lansa_divergence" / "cross_spectral_and_scaling_dissection_v1.json"


def _load_receipt() -> dict:
    assert RECEIPT_PATH.exists(), f"Missing receipt: {RECEIPT_PATH}"
    return json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))


def test_cross_spectral_and_scaling_receipt_regression() -> None:
    data = _load_receipt()
    assert data["schema_version"] == "cross_spectral_and_scaling_dissection_v1"
    assert data["max_eph_kirchhoff_err"] < 1e-6
    assert data["max_pop_sum_rel_err"] < 1e-12
    assert data["max_endog_decomp_rel_err"] < 1e-12
    assert data["max_signed_lfp_closure_err"] < 1e-12
    assert data["max_pair_closure_err"] < 1e-12
    assert data["max_coh_disp_closure_err"] < 1e-12

    p1 = data["part1_population_pair_cross_spectra"]
    for k in ("L0_baseline", "L1_S_only", "L2_M_only", "L3_D_only", "L4_interlaminar_only", "L5_global_R4"):
        assert k in p1
        assert p1[k]["all_finite"] is True
        assert "pair_cross_v1" in p1[k]

    p2 = data["part2_targeted_recurrence_combinations"]
    for k in (
        "C1_M_plus_D",
        "C2_M_plus_D_plus_inter",
        "C3_D_plus_inter",
        "C4_S_plus_D_plus_inter",
        "C5_D_slow_SST_plus_S_fast_PV",
        "C6_M_all_plus_D_E_SST_feedback",
    ):
        assert k in p2
        assert p2[k]["all_finite"] is True

    p3 = data["part3_macrocolumn_scaling"]
    for k in ("fixed_K_N2400", "fixed_K_N3600", "fixed_K_N4800", "fixed_p_N2400", "fixed_p_N3600"):
        assert k in p3["scaled_columns"]
        assert p3["scaled_columns"][k]["alpha_0"]["all_finite"] is True
        assert p3["scaled_columns"][k]["alpha_1"]["all_finite"] is True

    p4 = data["part4_matched_noise_hdp_control"]
    for k in ("HDP_a0", "HDP_a1", "HDP_a10", "HDP_ctrl_noise_a1", "HDP_ctrl_noise_a10"):
        assert k in p4["arms"]
        assert p4["arms"][k]["test_on"]["all_finite"] is True


def test_hdp_training_remains_spectrum_blind() -> None:
    src = inspect.getsource(ec.train_hdp_with_ephaptic)
    for forbidden in ("PROTO", "r_ab", "r_gm", "welch", "evaluate_blind_spectra"):
        assert forbidden not in src


def test_planted_pair_cross_spectral_mechanisms_and_closure() -> None:
    rng = np.random.default_rng(42)
    n_ms = 5000
    M = 4
    n_c = 16
    n_f = 150
    freqs = np.arange(1, 151, dtype=np.float64)
    channels = np.linspace(-0.5, 0.5, n_c)
    channel_order = (
        ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
        ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
        ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
    )
    t_s = np.arange(n_ms, dtype=np.float64) / 1000.0
    osc_20 = np.sin(2.0 * np.pi * 20.0 * t_s)
    osc_20_quad = np.cos(2.0 * np.pi * 20.0 * t_s)

    # Planted case A: S_AMPA_ext and D_AMPA_ext in-phase currents, opposite projection signs at S
    I_a = 0.05 * rng.standard_normal((n_ms, 3, M, 4))
    I_a[:, 0, :, 0] += osc_20[:, None]
    I_a[:, 2, :, 0] += osc_20[:, None]
    K_pop_a = np.zeros((M, n_c, n_f, 9), dtype=np.complex128)
    K_pop_a[:, :, :, 0] = 1.0 + 0.0j   # S_AMPA
    K_pop_a[:, :, :, 6] = -0.5 + 0.0j  # D_AMPA
    res_a = ec.decompose_lfp_population_pair_cross_spectra(
        I_a, K_pop_a, channel_order, M, freqs, channels, discard_ms=1000
    )
    assert res_a["max_pair_closure_err"] < 1e-12
    assert res_a["max_coh_disp_closure_err"] < 1e-12
    top_a = res_a["depths"]["S_z_neg0p40"]["ab"]["top8_offdiag_pairs"][0]
    assert top_a["pair"] == "S_AMPA_ext__D_AMPA_ext"
    assert top_a["negative_mechanism"] == "opposite_projection_inphase_current"

    # Planted case B: same projection sign, antiphase currents
    I_b = 0.05 * rng.standard_normal((n_ms, 3, M, 4))
    I_b[:, 0, :, 0] += osc_20[:, None]
    I_b[:, 2, :, 0] -= 0.5 * osc_20[:, None]
    K_pop_b = np.zeros((M, n_c, n_f, 9), dtype=np.complex128)
    K_pop_b[:, :, :, 0] = 1.0 + 0.0j
    K_pop_b[:, :, :, 6] = 1.0 + 0.0j
    res_b = ec.decompose_lfp_population_pair_cross_spectra(
        I_b, K_pop_b, channel_order, M, freqs, channels, discard_ms=1000
    )
    assert res_b["max_pair_closure_err"] < 1e-12
    top_b = res_b["depths"]["S_z_neg0p40"]["ab"]["top8_offdiag_pairs"][0]
    assert top_b["negative_mechanism"] == "same_projection_antiphase_current"

    # Planted case C: quadrature phase interaction (-Im(H)*Im(S) < 0)
    I_c = 0.05 * rng.standard_normal((n_ms, 3, M, 4))
    I_c[:, 0, :, 0] += osc_20[:, None]
    I_c[:, 2, :, 0] += 0.5 * osc_20_quad[:, None]
    K_pop_c = np.zeros((M, n_c, n_f, 9), dtype=np.complex128)
    K_pop_c[:, :, :, 0] = 1.0 + 0.0j
    K_pop_c[:, :, :, 6] = 0.0 + 1.0j
    res_c = ec.decompose_lfp_population_pair_cross_spectra(
        I_c, K_pop_c, channel_order, M, freqs, channels, discard_ms=1000
    )
    assert res_c["max_pair_closure_err"] < 1e-12
    top_c = res_c["depths"]["S_z_neg0p40"]["ab"]["top8_offdiag_pairs"][0]
    assert top_c["negative_mechanism"] == "quadrature_phase_interaction"


def test_planted_isi_cv_and_block_weight_divergence() -> None:
    sp = np.zeros((1000, 3), dtype=bool)
    sp[10::20, 0] = True  # perfectly periodic -> CV == 0
    sp[[5, 10, 100, 110, 400], 1] = True  # bursty -> CV > 0.5
    sp[[10, 30, 50, 70], 2] = True  # periodic -> CV == 0
    cv = ec.compute_isi_cv_by_layer(sp, ["S", "M", "D"], dt_ms=0.2)
    assert cv["S"]["mean_cv"] < 1e-12
    assert cv["M"]["mean_cv"] > 0.5
    assert cv["D"]["mean_cv"] < 1e-12

    w_a = np.array([1.0, 2.0, 3.0, 4.0])
    eb = np.array([0, 0, 1, 1])
    bnames = ["b0", "b1"]
    same = ec.compute_block_weight_divergence(w_a, w_a.copy(), eb, bnames)
    assert same["edge_rel_l2_diff"] == 0.0
    assert same["block_mean_rel_l2_diff"] == 0.0

    # Swap edges within each block -> edge diff > 0, block-mean diff == 0
    w_swap = np.array([2.0, 1.0, 4.0, 3.0])
    sw = ec.compute_block_weight_divergence(w_a, w_swap, eb, bnames)
    assert sw["edge_rel_l2_diff"] > 0.1
    assert sw["block_mean_rel_l2_diff"] < 1e-12
