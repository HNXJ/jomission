#!/usr/bin/env python3
"""Regression & planted-defect tests for P0 producer repair, SxMxD geometry factorial, and emergence diagnosis."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402


def test_repaired_spectral_decomp_and_fir_controls_v2() -> None:
    v1_path = ROOT / "results" / "lansa_divergence" / "spectral_decomp_and_fir_controls_summary.json"
    v2_path = ROOT / "results" / "lansa_divergence" / "spectral_decomp_and_fir_controls_v2_summary.json"
    fig_v2 = ROOT / "results" / "lansa_divergence" / "fig_spectral_decomp_and_fir_controls_v2.png"
    assert v1_path.is_file() and v2_path.is_file() and fig_v2.is_file()

    # Sealed v1 JSON untouched
    v1 = json.loads(v1_path.read_text(encoding="utf-8"))
    assert v1["schema"] == "jomission.lansa_divergence.spectral_decomp_and_fir_controls.v1"

    txt = v2_path.read_text(encoding="utf-8")
    v2 = json.loads(txt)
    p2_txt = json.dumps(v2["part2_qualified_fir_controls"])
    assert "cap_3" not in p2_txt
    assert "rates_plus_all" not in p2_txt
    assert v2["schema"] == "jomission.lansa_divergence.spectral_decomp_and_fir_controls.v2"
    p1 = v2["part1_spectral_decomposition"]
    assert p1["max_k_syn_ret_closure_err"] < 1e-12
    assert p1["max_kirchhoff_err"] < 1e-12
    assert p1["syn_ret_power_closure_err_ap"] < 1e-11
    assert p1["max_coherence_closure_err"] < 1e-12
    assert p1["max_reference_closure_err"] < 1e-12

    lfp = v2["part2_qualified_fir_controls"]["adex_24s_comparison"]["base_syn_lfp"]
    assert lfp["rates_only"]["cv_long_k0"]["r2_test"] < 0.50
    assert lfp["rates_plus_syn"]["cv_long_k0"]["r2_test"] > 0.95
    assert lfp["rates_plus_syn"]["cv_long_k1"]["r2_test"] < 0.40

    cr = v2["part2_qualified_fir_controls"]["cross_regime_1x_to_1p5x"]
    assert "cross_1p5x_train1x_norm_r2" in cr["rates_only_k0"]
    assert "cross_1p5x_self_norm_r2" in cr["rates_only_k0"]


def test_source_geometry_factorial_and_planted_cov_defect() -> None:
    path = ROOT / "results" / "lansa_divergence" / "source_geometry_factorial_and_heterogeneity.json"
    fig = ROOT / "results" / "lansa_divergence" / "source_geometry_factorial_and_heterogeneity.png"
    assert path.is_file() and fig.is_file()
    d = json.loads(path.read_text(encoding="utf-8"))
    assert d["parity_rung0_err"] < 1e-12
    assert d["max_kirchhoff_err"] < 1e-13
    assert d["max_cov_rel_closure_err"] < 1e-12

    for key in ("physical_units", "shape_only_matched_layer_norm"):
        assert d["partA_hagen_vs_toy_2x2x2"][key]["factorial_r_ab"]["shapley_sum_err"] < 1e-12
        assert d["partA_hagen_vs_toy_2x2x2"][key]["factorial_log10_ds"]["shapley_sum_err"] < 1e-12

    # Planted-defect check on decompose_source_covariance
    rng = np.random.default_rng(7)
    ch_ord = (("S", "AMPA"), ("S", "PV"), ("M", "AMPA"), ("M", "PV"), ("D", "AMPA"), ("D", "PV"))
    K = rng.normal(size=(5, 4, 6)) + 1j * rng.normal(size=(5, 4, 6))
    A = rng.normal(size=(4, 6, 6)) + 1j * rng.normal(size=(4, 6, 6))
    S = np.einsum("fki,fkj->fij", A, A.conj())
    dec = sgf.decompose_source_covariance(K, S, ch_ord)
    assert dec["rel_closure_err"] < 1e-12

    # Corrupt P_cross by 5% -> closure fails
    corrupted = dec["P_diag"] + dec["P_within"] + 1.05 * dec["P_cross"]
    defect_rel = float(np.max(np.abs(dec["P_full"] - corrupted)) / np.max(np.abs(dec["P_full"])))
    assert defect_rel > 1e-4


def test_emergence_failure_diagnosis_receipt() -> None:
    path = ROOT / "results" / "lansa_emergence" / "emergence_failure_diagnosis_v1.json"
    fig = ROOT / "results" / "lansa_emergence" / "emergence_failure_diagnosis_v1.png"
    assert path.is_file() and fig.is_file()
    d = json.loads(path.read_text(encoding="utf-8"))
    assert d["smoke"] is False
    assert d["backend"] == "gpu"
    assert d["anti_leakage_checked"] is True

    b0 = d["arms"]["B0_baseline_E2"]
    i1 = d["arms"]["I1_recurrent_balanced"]
    assert b0["n_seeds"] == 3 and i1["n_seeds"] == 3
    assert b0["rate_err_mean"] < 0.15
    assert max(b0["g_rec_E_over_g_ext_mean"].values()) < 0.05
    assert i1["rate_err_mean"] < 0.50
    assert max(i1["g_rec_E_over_g_ext_mean"].values()) > 2.0 * max(b0["g_rec_E_over_g_ext_mean"].values())
