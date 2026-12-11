#!/usr/bin/env python3
"""Read-only regression and planted-defect tests for endogenous source covariance & EPH-1."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import endogenous_covariance as ec  # noqa: E402


def test_endogenous_covariance_receipt() -> None:
    path = ROOT / "results" / "lansa_divergence" / "endogenous_source_covariance_v1.json"
    assert path.is_file(), f"Missing receipt: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "lansa_endogenous_source_covariance_v1"
    assert data["backend"] == "gpu"
    assert data["anti_leakage_checked"] is True
    assert data["parity_max_spike_diff"] == 0
    assert data["max_eph_kirchhoff_err"] < 1e-6
    assert data["max_pop_sum_rel_err"] < 1e-12
    assert data["max_endog_decomp_rel_err"] < 1e-12

    expected_arms = (
        "B0_baseline",
        "I1_recurrent",
        "CTRL_shared5pct",
        "EPH_I1_alpha1",
        "EPH_I1_alpha20",
    )
    for arm in expected_arms:
        assert arm in data["arms"], f"Missing arm {arm}"

    # Positive control: 5% shared external input raises total-current rho_endog in all layers
    b0 = data["arms"]["B0_baseline"]["cov_total_currents"]["within"]
    ctrl = data["arms"]["CTRL_shared5pct"]["cov_total_currents"]["within"]
    for lay in ("S", "M", "D"):
        assert ctrl[lay]["rho_ab"] > b0[lay]["rho_ab"]
        assert ctrl[lay]["rho_gm40"] > b0[lay]["rho_gm40"]


def test_planted_defect_endogenous_covariance_and_lfp() -> None:
    rng = np.random.default_rng(19)
    n_ms, m_cells, n_rec = 4000, 4, 3
    I_1ms = rng.normal(size=(n_ms, 3 * m_cells, n_rec))
    freqs = np.arange(1.0, 151.0, dtype=np.float64)

    cov = ec.compute_endogenous_covariance_metrics(I_1ms, m_cells, freqs, discard_ms=1000, rng_seed=3)
    assert cov["max_pop_sum_rel_err"] < 1e-12

    ch_ord = (
        ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
        ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
        ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
    )
    K_pop = rng.normal(size=(m_cells, 5, 150, 9)) + 1j * rng.normal(size=(m_cells, 5, 150, 9))
    lfp = ec.evaluate_endogenous_lfp_forward(I_1ms, K_pop, ch_ord, m_cells, freqs, discard_ms=1000, m_eff_extrap=m_cells)
    assert lfp["max_endog_decomp_rel_err"] < 1e-12
    # At m_eff_extrap == m_cells, P_m500 must match P_endog
    assert np.allclose(lfp["P_m500"], lfp["P_endog"], rtol=1e-12, atol=1e-12)

    # Planted defect: corrupting P_cross_within by 5% breaks exact 3-way decomposition
    corrupted = lfp["P_auto"] + 1.05 * lfp["P_cross_within"] + lfp["P_cross_between"]
    rel_err = float(np.max(np.abs(lfp["P_endog"] - corrupted)) / max(float(np.max(np.abs(lfp["P_endog"]))), 1e-30))
    assert rel_err > 1e-4
