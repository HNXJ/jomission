#!/usr/bin/env python3
"""Read-only regression and planted-defect tests for coherence vs. morphological dispersion."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402


def test_coherence_vs_dispersion_receipt() -> None:
    path = ROOT / "results" / "lansa_divergence" / "coherence_vs_dispersion_analysis.json"
    assert path.is_file(), f"Missing receipt: {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "lansa_coherence_vs_dispersion_v1"
    assert data["parity_rung0_err"] < 1e-12
    assert data["max_kirchhoff_err"] < 1e-13
    assert data["max_uniform_direct_rel_err"] < 1e-13
    assert data["min_psd_eig"] >= -1e-12
    assert "does NOT independently estimate arbitrary cross-cell covariance" in data["model_scope"]
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        assert area in data["areas"]
        unif500 = data["areas"][area]["uniform_coherence_sweep"]["500"]
        assert "0" in unif500 and "0.01" in unif500 and "1" in unif500
        assert "deep_enhanced" in data["areas"][area]["layer_and_band_differential_factor_m500"]
        assert "inf" in data["areas"][area]["depth_localized_coherence"]


def test_planted_defect_coherence_vs_dispersion() -> None:
    rng = np.random.default_rng(11)
    n_cells, n_ch_z, n_freqs, n_src = 6, 5, 4, 6
    ch_ord = (("S", "AMPA"), ("S", "PV"), ("M", "AMPA"), ("M", "PV"), ("D", "AMPA"), ("D", "PV"))
    freqs = np.array([15.0, 25.0, 50.0, 80.0], dtype=np.float64)
    K_pop = rng.normal(size=(n_cells, n_ch_z, n_freqs, n_src)) + 1j * rng.normal(
        size=(n_cells, n_ch_z, n_freqs, n_src)
    )
    A = rng.normal(size=(n_freqs, n_src, n_src)) + 1j * rng.normal(size=(n_freqs, n_src, n_src))
    S = np.einsum("fki,fkj->fij", A, A.conj())
    z_somas = {mod: rng.uniform(-0.4, 0.4, size=n_cells) for mod in ("S", "M", "D")}

    res = sgf.evaluate_cross_cell_coherence_vs_dispersion(
        K_pop,
        S,
        ch_ord,
        z_somas,
        freqs,
        uniform_rhos=(0.0, 0.1, 1.0),
        m_eff_list=(n_cells,),
        lambda_c_mm_list=(0.05, None),
    )
    assert res["uniform_direct_rel_err"] < 1e-13
    assert res["min_psd_eig"] >= -1e-12

    # Perturbing P_disp by 5% must break the exact rho=0.1 identity
    p_corrupted = (0.1 + 0.9 / n_cells) * res["P_coh"] + (0.9 / n_cells) * (1.05 * res["P_disp"])
    rel_err = float(
        np.max(np.abs(res["uniform_maps"][str(n_cells)]["0.1"] - p_corrupted))
        / max(float(np.max(np.abs(p_corrupted))), 1e-30)
    )
    assert rel_err > 1e-4
