"""Read-only regression and planted-defect tests for LANSA inverse source covariance & slow-NMDA dissection."""
from __future__ import annotations

import inspect
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import emergence_adex as em  # noqa: E402
from jomission.laminar import endogenous_covariance as ec  # noqa: E402

RECEIPT_PATH = ROOT / "results" / "lansa_divergence" / "inverse_cov_and_slow_nmda_dissection_v1.json"


def test_inverse_cov_and_slow_nmda_receipt_regression() -> None:
    assert RECEIPT_PATH.exists(), f"Missing receipt: {RECEIPT_PATH}"
    data = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    assert data["schema_version"] == "inverse_cov_and_slow_nmda_dissection_v1"
    assert data["max_eph_kirchhoff_err"] < 1e-6
    assert data["max_pop_sum_rel_err"] < 1e-12
    assert data["max_endog_decomp_rel_err"] < 1e-12
    assert data["max_signed_lfp_closure_err"] < 1e-12
    assert data["max_pair_closure_err"] < 1e-12
    assert data["max_coh_disp_closure_err"] < 1e-12
    assert data["max_nmda_charge_err"] < 1e-6

    p1 = data["part1_inverse_source_covariance"]
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        assert area in p1
        for k in ("freq_invariant", "diagonal", "within_layer", "full_cross_g0p05", "full_cross_g0p3", "full_cross_g0p8"):
            row = p1[area][k]
            assert row["S_ab_stats"]["min_eig"] >= -1e-10
            assert row["S_gm_stats"]["min_eig"] >= -1e-10
            assert row["S_ab_stats"]["max_offdiag_coherency"] <= row["gamma_cap"] + 1e-6
            assert row["S_gm_stats"]["max_offdiag_coherency"] <= row["gamma_cap"] + 1e-6

    p2 = data["part2_slow_nmda_vs_fast_ampa"]
    for arm in (
        "N0_L0_AMPA_baseline",
        "N1_L5_AMPA_only",
        "N2_D_FB_NMDA50_M_fast",
        "N3_L5_D_FB_NMDA50",
        "N4_NEG_CTRL_S_NMDA50_D_AMPA",
    ):
        assert arm in p2
        assert p2[arm]["all_finite"] is True


def test_hdp_training_remains_spectrum_blind() -> None:
    src = inspect.getsource(ec.train_hdp_with_ephaptic)
    for forbidden in ("PROTO", "r_ab", "r_gm", "welch", "evaluate_blind_spectra"):
        assert forbidden not in src


def test_planted_nmda_charge_conservation_and_inverse_psd() -> None:
    spec = em.build_independent_column_spec(include_vip=False, n_total=300, seed=1)
    exc_mask = spec["edge_receptor"] == 0
    split = ec.build_nmda_split_column_spec(spec, nmda_edge_mask=exc_mask, nmda_frac=0.80, tau_nmda_ms=50.0)
    assert split["nmda_charge_rel_err"] < 1e-6
    assert abs(split["nmda_charge_ratio"] - 1.0) < 1e-6
    assert len(split["receptor_tau_ms"]) == 4

    rng = np.random.default_rng(11)
    freqs = np.arange(1, 151, dtype=np.float64)
    channels = np.linspace(-0.5, 0.5, 16)
    ch_ord = (
        ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
        ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
        ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
    )
    K_pop = rng.normal(size=(4, 16, 150, 9)) + 1j * rng.normal(size=(4, 16, 150, 9))
    proto_ab = np.linspace(-1.0, 1.0, 16)
    proto_gm = np.linspace(1.0, -1.0, 16)
    inv = ec.reconstruct_inverse_source_covariance(
        K_pop, ch_ord, freqs, proto_ab, proto_gm, channels,
        classes=("diagonal", "full_cross"), gamma_caps=(0.20,), n_restarts=2, seed=7,
    )
    for k, row in inv.items():
        assert row["S_ab_stats"]["min_eig"] >= -1e-10
        assert row["S_gm_stats"]["min_eig"] >= -1e-10
        assert row["S_ab_stats"]["max_offdiag_coherency"] <= row["gamma_cap"] + 1e-6
