"""Tests for scripts/e2_t8a.py (SEAL_T8A.md). Synthetic fixtures plus one bitwise check against the scorer on the
tracked t8_ref s1 run. Each test asserts its fixture precondition."""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_scorer as sc  # noqa: E402
import e2_t8a as t8a  # noqa: E402

REF = "t8_ref_n4000_s1_T8"
HAS_REF = (ROOT / "results" / "laminar_e2" / f"{REF}.npz").exists()


def synth_S(seed: int = 0, n_f: int = 501) -> np.ndarray:
    """Hermitian PSD S [f, 3, 3] with distinct unit spectra and nonzero cross terms."""
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(n_f, 3, 4)) + 1j * rng.normal(size=(n_f, 3, 4))
    A *= (1.0 / (1.0 + np.arange(n_f)))[:, None, None] ** np.array([0.3, 0.6, 0.9])[None, :, None]
    return A @ np.conj(np.transpose(A, (0, 2, 1)))


def kernel() -> np.ndarray:
    zu = np.array([-0.4, 0.0, 0.3])
    return np.exp(-((sc.mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * sc.mf.SIGMA ** 2))


@pytest.mark.skipif(not HAS_REF, reason="tracked t8_ref npz absent")
def test_spectra_equals_scorer_bitwise():
    x, dt, disc, units, K, _ = t8a.load_x(REF)
    assert disc > 0 and units == ["S", "M", "D"]
    _, S_w, K_sc = sc.unit_spectra(REF, disc, sc.mf.D)
    S = t8a.spectra(x, dt, disc)
    assert S_w.shape[0] == 5  # stored verdict n_windows
    assert np.array_equal(S, S_w.mean(axis=0))
    assert np.array_equal(K, K_sc)


@pytest.mark.skipif(not HAS_REF, reason="tracked t8_ref npz absent")
def test_ref_measures_reproduce_stored_verdict():
    v = json.loads((sc.mf.D / f"{REF}_verdict.json").read_text(encoding="utf-8"))
    x, dt, disc, _, K, _ = t8a.load_x(REF)
    m = t8a.measures(t8a.spectra(x, dt, disc), K)
    assert abs(m["r_ab"] - v["r_ab"]) < 1e-12 and abs(m["r_gm"] - v["r_gm"]) < 1e-12


def test_gain_null_exact_for_constant_gain():
    S = synth_S()
    g2 = np.array([0.3025, 1.0, 3.6864])
    S_c = S * np.sqrt(np.outer(g2, g2))[None]
    a, S_null, rho = t8a.gain_null(S, S_c)
    np.testing.assert_allclose(a, g2, rtol=1e-12)
    assert rho.max() < 1e-12
    np.testing.assert_allclose(S_null, S_c, rtol=1e-12)
    out = t8a.per_seed(S, S_c, kernel(), np.ones(3), np.ones(3))
    assert max(abs(v) for v in out["e"].values()) < 1e-9
    assert max(abs(v) for v in out["D"]) < 1e-12
    assert max(abs(v) for p in out["dC"].values() for v in p.values()) < 1e-12


def test_gain_null_misses_composition_change():
    S = synth_S()
    hi = np.arange(S.shape[0]) >= 50
    S_c = S.copy()
    S_c[hi, 2, :] *= 3.0  # boost unit D above 50 Hz; row and column keep S Hermitian
    S_c[hi, :, 2] *= 3.0
    out = t8a.per_seed(S, S_c, kernel(), np.ones(3), np.ones(3))
    assert out["D"][2] > 0.5 and abs(out["D"][0]) < 1e-12
    assert out["rho"][2] > 0.3 and out["rho"][0] < 1e-12
    assert out["e"]["G"] > 0  # null overpredicts ab/gm at the D contacts


def test_contact_groups_match_sealed_depths():
    c = sc.mf.CHANNELS
    assert np.allclose(c[t8a.S_GROUP], np.round(np.arange(-0.6, -0.299, 0.05), 3))
    assert np.allclose(c[t8a.D_GROUP], np.round(np.arange(0.15, 0.401, 0.05), 3))


def test_decoherence_changes_dC_in_its_band_only():
    S = synth_S()
    f = np.arange(S.shape[0])
    gm = (f >= 50) & (f <= 150)
    S_c = S.copy()
    S_c[gm, 0, 2] *= 0.3  # weaker S-D cross-spectrum in gamma; diagonal larger, so S_c stays PSD
    S_c[gm, 2, 0] *= 0.3
    out = t8a.per_seed(S, S_c, kernel(), np.ones(3), np.ones(3))
    assert out["dC"]["02"]["gm"] > 0.05 and abs(out["dC"]["02"]["ab"]) < 1e-12
    assert abs(out["dC"]["01"]["gm"]) < 1e-12 and max(abs(v) for v in out["D"]) < 1e-12


def test_screen():
    assert t8a.screen([1.0, 1.1, 0.9]) == "nonzero"
    assert t8a.screen([-1.0, -1.1, -0.9]) == "nonzero"
    assert t8a.screen([1.0, -1.0, 1.0]) == "no consistent difference"
    assert t8a.screen([0.1, 2.0, 0.1]) == "no consistent difference"  # same sign, |mean| < 2 SD/sqrt(3)
    assert t8a.screen([1.0, 1.0, 5.0]) == "no consistent difference"  # 2.33 < 2.67 at ddof 1 (2.18 at ddof 0)


def test_gain_is_log_mean_not_power_ratio():
    S = synth_S()
    h = np.ones((S.shape[0], 3))
    h[: 31, 0] = 9.0  # unit S gains 9x at 0-30 Hz only
    S_c = S * np.sqrt(h[:, :, None] * h[:, None, :])
    a, _, rho = t8a.gain_null(S, S_c)
    want = np.exp(np.log(h[t8a.F, 0]).mean())  # 9^(30/150)
    assert abs(a[0] - want) < 1e-12 * want and abs(want - 9 ** 0.2) < 1e-12
    pr = np.real(S_c[t8a.F, 0, 0]).sum() / np.real(S[t8a.F, 0, 0]).sum()
    assert abs(pr - want) > 0.5  # fixture separates the two estimators
    assert rho[0] > 0.5 and rho[1] < 1e-12


def test_classify_matches_sealed_table():
    nz, nc = "nonzero", "no consistent difference"
    table = {(nc, False): "amplitude-consistent", (nc, True): "coherence flag only",
             (nz, True): "coherence change (collective-dynamics candidate)",
             (nz, False): "unexplained by gain, band ratio or coherence"}
    for e, d, c in itertools.product((nz, nc), (False, True), (False, True)):
        assert t8a.classify(e, d, c) == ("composition change" if d else table[(e, c)])


def test_bandpass_boost_raises_deep_gamma_only():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(40000, 3))
    y = t8a.bandpass_boost(x, 0.1, 2)
    assert np.array_equal(y[:, :2], x[:, :2])
    Sx, Sy = t8a.spectra(x, 0.1, 0.5), t8a.spectra(y, 0.1, 0.5)
    ratio = np.real(Sy[:, 2, 2] / Sx[:, 2, 2])
    assert ratio[80:121].mean() > 6 and abs(ratio[15:26].mean() - 1) < 0.1
