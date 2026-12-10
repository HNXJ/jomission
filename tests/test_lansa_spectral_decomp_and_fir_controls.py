#!/usr/bin/env python3
"""Regression tests for exact spectral decomposition and qualified Raglio FIR controls."""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SUMMARY_JSON = ROOT / "results" / "lansa_divergence" / "spectral_decomp_and_fir_controls_summary.json"
FIG_PNG = ROOT / "results" / "lansa_divergence" / "fig_spectral_decomp_and_fir_controls.png"


def test_spectral_decomposition_exact_closures() -> None:
    assert SUMMARY_JSON.exists(), "Missing spectral_decomp_and_fir_controls_summary.json"
    assert FIG_PNG.exists(), "Missing fig_spectral_decomp_and_fir_controls.png"
    d = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    p1 = d["part1_spectral_decomposition"]
    assert p1["max_k_syn_ret_closure_err"] < 1e-12
    assert p1["max_kirchhoff_err"] < 1e-12
    assert p1["syn_ret_power_closure_err_ap"] < 1e-11
    assert p1["syn_ret_power_closure_err_som"] < 1e-11
    assert p1["max_coherence_closure_err"] < 1e-12
    assert p1["max_reference_closure_err"] < 1e-12


def test_qualified_fir_controls_and_positive_control() -> None:
    d = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    p2 = d["part2_qualified_fir_controls"]
    s10 = p2["synthetic_positive_control"]["snr_10"]
    assert s10["r2_test"] > 0.85
    assert s10["kernel_cosine_sim"] > 0.95
    s2 = p2["synthetic_positive_control"]["snr_2"]
    assert s2["r2_test"] > 0.55

    lfp = p2["adex_24s_comparison"]["base_lfp"]
    # Legacy under-regularized short k=1 is negative, whereas CV ridge k=0 achieves high R2
    assert lfp["rates_only"]["legacy_short_k1"]["r2_test"] < 0.0
    assert lfp["rates_only"]["cv_long_k0"]["r2_test"] > 0.90
    assert lfp["rates_plus_all"]["cv_long_k0"]["r2_test"] > 0.95
    # With k=0 included, fast 0-30 ms lags dominate (>90%) rather than 30-300 ms
    assert lfp["rates_only"]["cv_long_k0"]["fast_0_30ms_share"] > 0.90
