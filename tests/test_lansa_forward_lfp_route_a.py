"""Unit tests for Forward-LFP Route A (scripts/lansa_forward_lfp_route_a.py)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lansa_forward_lfp_route_a as fa  # noqa: E402


def test_k1_synthetic_checks() -> None:
    res = fa.k1_synthetic_checks()
    assert res["ok"] is True
    assert res["k1a_apical_sup_neg_deep_pos"] is True
    assert res["k1b_monopole_max_err"] < 1e-12
    assert res["k1c_shuf_cross_max_err"] < 1e-12
    assert res["k1d_decomp_max_err"] < 1e-12
    assert res["k1d_cross_max_abs"] > 1e-15
    assert res["k1d_group12_err"] < 1e-12
    assert abs(res["vref_m55_gaba_ratio"] - 5.0 / 3.0) < 1e-12
    assert abs(res["vref_m55_ampa_ratio"] - 55.0 / 65.0) < 1e-12
    assert res["sigma_e_norm_invariance_err"] < 1e-12


def test_kirchhoff_and_rc_frequency_response() -> None:
    freqs = np.array([1.0, 20.0, 80.0, 150.0])
    for w in (
        np.array([1.0, 0.0, 0.0]),
        np.array([0.0, 1.0, 0.0]),
        np.array([0.0, 0.0, 1.0]),
        np.array([0.7, 0.0, 0.3]),
    ):
        it = fa.compute_cable_itrans(w, freqs, 20.0)
        np.testing.assert_allclose(it.sum(axis=1), 0.0, rtol=0.0, atol=1e-14)

    # Non-vacuous RC frequency-response check: longer electrotonic length at tau_m=20 ms
    # gives larger dipole transfer than shunted tau_eff=3.4 ms at 150 Hz, and rolls off from 1 Hz
    K_1 = fa.build_transfer_kernel(np.array([1.0]), tau_m_ms=20.0)
    K_20 = fa.build_transfer_kernel(np.array([150.0]), tau_m_ms=20.0)
    K_34 = fa.build_transfer_kernel(np.array([150.0]), tau_m_ms=3.4)
    ratio_shunt = float(np.linalg.norm(K_20[:, 0, 2]) / np.linalg.norm(K_34[:, 0, 2]))
    ratio_rolloff = float(np.linalg.norm(K_20[:, 0, 2]) / np.linalg.norm(K_1[:, 0, 2]))
    assert ratio_shunt > 1.05
    assert 0.1 < ratio_rolloff < 0.95


def test_dynamic_12col_grouping() -> None:
    rec = {
        "g_columns": [
            ["S", "ampa"], ["S", "gaba"], ["S", "gaba_sst"], ["S", "gaba_pve"],
            ["M", "ampa"], ["M", "gaba"], ["M", "gaba_sst"], ["M", "gaba_pve"],
            ["D", "ampa"], ["D", "gaba"], ["D", "gaba_sst"], ["D", "gaba_pve"],
        ],
        "g_reversal_mV": [0.0, -80.0, -80.0, -80.0] * 3,
    }
    g12 = np.ones((10, 12), dtype=np.float64)
    g12[:, 5] = 2.0  # M gaba
    g12[:, 7] = 3.0  # M gaba_pve
    g9, rev9 = fa.extract_grouped_conductances(g12, rec)
    assert g9.shape == (10, 9)
    np.testing.assert_allclose(g9[:, 4], 5.0)
    np.testing.assert_allclose(rev9, [0.0, -80.0, -80.0] * 3)
