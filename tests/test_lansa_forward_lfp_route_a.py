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


def test_rws_metrics_6ms_shift_parity() -> None:
    """Verify _rws_metrics applies the canonical 6 ms AMPA-to-GABA shift."""
    import e2_motif_figure as mf
    import e2_scorer as sc
    dt_ms = 0.1
    n_steps = 80000
    t_s = np.arange(n_steps, dtype=np.float64) * (dt_ms / 1000.0)
    # 83.33 Hz oscillation (period 12 ms -> 6 ms shift flips sign!)
    g_nS = np.zeros((n_steps, 9), dtype=np.float64)
    for u in range(3):
        g_nS[:, 3 * u] = 1.0 + 0.3 * np.sin(2.0 * np.pi * (1000.0 / 12.0) * t_s + 0.4 * u)
        g_nS[:, 3 * u + 1] = 2.0 + 0.5 * np.sin(2.0 * np.pi * (1000.0 / 12.0) * t_s + 0.4 * u)
        g_nS[:, 3 * u + 2] = 0.5
    rec = {
        "g_columns": [[u, r] for u in ("S", "M", "D") for r in ("ampa", "gaba", "gaba_sst")],
        "g_reversal_mV": [0.0, -80.0, -80.0] * 3,
    }
    zu = np.array([-0.4, 0.0, 0.3])
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    K020 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.20 ** 2))
    res = fa._rws_metrics(g_nS, dt_ms, rec, K015, K020)

    # Compare directly against e2_motif_figure.rws + cross_spectra
    x_ref = mf.rws(g_nS[20000:], dt_ms, rec, ["S", "M", "D"])
    # Downsample to 1 ms matching lansa_nulls_rws_scan.bin_1ms_post_discard
    n1 = x_ref.shape[0] // 10
    x_1ms = x_ref[: n1 * 10].reshape(n1, 10, 3).mean(axis=1)
    _, S_ref = mf.cross_spectra(x_1ms, 1000.0, 1000)
    rab_ref, rgm_ref = sc.band_r(sc.rp_map(S_ref.mean(axis=0), K015), ((10.0, 30.0), (50.0, 150.0)))
    assert abs(res["Lminus_s015"]["r_ab"] - rab_ref) < 1e-12
    assert abs(res["Lminus_s015"]["r_gm"] - rgm_ref) < 1e-12
