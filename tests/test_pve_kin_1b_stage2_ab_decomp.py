"""Unit tests for Stage 2 alpha-beta decomposition (scripts/pve_kin_1b_stage2_ab_decomp.py)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage2_ab_decomp as ab  # noqa: E402


def test_k1_synthetic_check() -> None:
    res = ab.k1_synthetic_check()
    assert res["ok"] is True
    assert res["decomp_max_err"] < 1e-12
    assert res["cross_max_abs"] > 1e-3
    assert res["ampa_gaba_cross_err"] < 1e-10
    assert res["ampa_gaba_cross_abs"] > 1e-3
    assert res["swap_s_iso_err"] < 1e-12
    assert res["swap_m_iso_err"] < 1e-12
    assert res["swap_d_iso_err"] < 1e-12
    assert res["waterfall_err"] < 1e-12
    assert res["norm_vs_raw_diff"] > 0.05


def test_probe_decomp_diag_plus_cross_identity() -> None:
    rng = np.random.default_rng(42)
    A = rng.standard_normal((151, 3, 3)) + 1j * rng.standard_normal((151, 3, 3))
    S = np.einsum("fui,fvi->fuv", A, A.conj())
    K = ab.build_kernel_015()
    pd = ab.probe_decomp(S, K)
    np.testing.assert_allclose(pd["P_full"], pd["P_diag"] + pd["P_cross"], rtol=0.0, atol=1e-12)
    assert np.max(np.abs(pd["P_cross"])) > 1e-3


def test_ampa_gaba_cross_identity() -> None:
    rng = np.random.default_rng(99)
    t_s = np.arange(3000, dtype=np.float64)[:, None] / 1000.0
    ga = 0.02 * np.sin(2.0 * np.pi * 18.0 * t_s) + 0.004 * rng.standard_normal((3000, 3))
    gg = 0.04 * np.sin(2.0 * np.pi * 18.0 * t_s + 0.5) + 0.004 * rng.standard_normal((3000, 3))
    _, Fa = rws.dpss_rfft(ga)
    _, Fg = rws.dpss_rfft(gg)
    Flm = 65.0 * Fa - 24.75 * Fg
    p_lm = (np.abs(Flm) ** 2).mean(axis=(0, 1))[1:151]
    p_a = ((65.0 ** 2) * (np.abs(Fa) ** 2)).mean(axis=(0, 1))[1:151]
    p_g = ((24.75 ** 2) * (np.abs(Fg) ** 2)).mean(axis=(0, 1))[1:151]
    p_ag = (-2.0 * 65.0 * 24.75 * (Fa * Fg.conj()).real).mean(axis=(0, 1))[1:151]
    np.testing.assert_allclose(p_lm, p_a + p_g + p_ag, rtol=0.0, atol=1e-10)
    assert np.max(np.abs(p_ag)) > 1e-3


def test_counterfactual_swap_isolation() -> None:
    K = ab.build_kernel_015()
    S_base = np.zeros((151, 3, 3), dtype=np.complex128)
    S_base[:, 0, 0] = 1.0
    S_base[:, 1, 1] = 2.0
    S_base[:, 2, 2] = 5.0
    S_base[10:31, 2, 2] = 15.0

    S_alt = S_base.copy()
    S_alt[10:31, 0, 0] = 8.0
    S_alt[10:31, 1, 1] = 12.0
    S_alt[10:31, 2, 2] = 4.0

    for u_idx in (0, 1, 2):
        S_sw = ab.replace_diag_unit(S_base, S_alt, u_idx)
        for j in (0, 1, 2):
            if j == u_idx:
                np.testing.assert_allclose(S_sw[:, j, j], S_alt[:, j, j], rtol=0.0, atol=1e-15)
            else:
                np.testing.assert_allclose(S_sw[:, j, j], S_base[:, j, j], rtol=0.0, atol=1e-15)

    r_base = ab.r_ab_from_S(S_base, K)
    r_m_only = ab.r_ab_from_S(ab.replace_diag_unit(S_base, S_alt, 1), K)
    assert abs(r_m_only - r_base) > 0.05


def test_normalization_divergence() -> None:
    K = ab.build_kernel_015()
    S = np.zeros((151, 3, 3), dtype=np.complex128)
    S[:, :, :] = 0.0
    S[:, 0, 0] = 0.5
    S[:, 1, 1] = 0.5
    S[:, 2, 2] = 0.5
    S[10:31, 2, 2] = 6.0
    S[10:31, 1, 1] = 8.0
    S[16:21, 1, 1] = 45.0
    pd = ab.probe_decomp(S, K)
    assert abs(pd["r_ab_full"] - pd["r_ab_raw"]) > 0.05
