#!/usr/bin/env python3
"""Synthetic & orthogonality qualification tests (C1-C6) for Node 0c Factorial.

Zero real-trajectory scoring.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
if str(JAXFNE_REPO) not in sys.path:
    sys.path.insert(0, str(JAXFNE_REPO))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

hc = importlib.import_module("jaxfne.fields.hagen2016_cells")
import lansa_node0_qual as n0q  # noqa: E402
import lansa_node0b_source_decomp as n0b  # noqa: E402
import lansa_node0c_factorial as n0c  # noqa: E402


def test_c1_targeting_orthogonality_and_baseline_parity():
    cells = [
        hc.hagen2016_cell("L23E", n0q.TARGET_BOUNDS_HAGEN_1750, merge=1),
        hc.hagen2016_cell("L4E", n0q.TARGET_BOUNDS_HAGEN_1750, merge=1),
        hc.hagen2016_cell("L5E", n0q.TARGET_BOUNDS_HAGEN_1750, merge=1),
        n0c.build_single_hagen_profile_cell("L5E_j4a", "L5"),
        n0c.build_single_hagen_profile_cell("L5E_oi15rpy4", "L5"),
        n0c.build_single_hagen_profile_cell("L6E_51-2a.CNG", "L6"),
    ]
    for cell in cells:
        weights = [n0c.targeting_weights(cell, t) for t in n0c.T_LEVELS]
        for w in weights:
            assert np.all(w >= 0.0)
            assert abs(float(w.sum()) - 1.0) < 1e-14
        for i in range(len(weights)):
            for j in range(i + 1, len(weights)):
                assert float(weights[i] @ weights[j]) == 0.0
        w_ref = n0q._hagen_synapse_weights(cell, "L5E", "GABA_SST")
        assert np.max(np.abs(weights[0] - w_ref)) < 1e-15


def test_c2_kinetics_dc_conservation_and_filter_equivalence():
    f_dc = n0c.kinetics_filter_ratio(np.array([0.0]), 15.0, 30.0)[0]
    assert abs(f_dc - (1.0 + 0.0j)) < 1e-15

    f_id = n0c.kinetics_filter_ratio(n0c.FREQS, 15.0, 15.0)
    assert np.max(np.abs(f_id - 1.0)) < 1e-15

    f_slow = n0c.kinetics_filter_ratio(n0c.FREQS, 15.0, 30.0)
    f_fast = n0c.kinetics_filter_ratio(n0c.FREQS, 15.0, 8.0)
    assert np.all(np.abs(f_slow) < 1.0)
    assert np.all(np.abs(f_fast) > 1.0)

    rng = np.random.default_rng(7)
    A = rng.standard_normal((150, 9, 4)) + 1j * rng.standard_normal((150, 9, 4))
    S = np.einsum("fui,fvi->fuv", A, A.conj())
    K = rng.standard_normal((21, 150, 9)) + 1j * rng.standard_normal((21, 150, 9))
    K_mod = K.copy()
    K_mod[:, :, 8] *= f_slow[None, :]
    S_mod = S.copy()
    S_mod[:, 8, :] *= f_slow[:, None]
    S_mod[:, :, 8] *= f_slow.conj()[:, None]
    P_k = np.einsum("cfi,fij,cfj->cf", K_mod, S, K_mod.conj()).real
    P_s = np.einsum("cfi,fij,cfj->cf", K, S_mod, K.conj()).real
    assert np.max(np.abs(P_k - P_s)) / max(float(np.max(np.abs(P_k))), 1e-30) < 1e-14


def test_c3_axial_coupling_scaling_and_kirchhoff():
    cell = hc.hagen2016_cell("L5E", n0q.TARGET_BOUNDS_HAGEN_1750, merge=1)
    c75, g75, lap75 = n0q.build_cable_laplacian(cell, cm_uF_cm2=1.0, rm_ohm_cm2=20000.0, ra_ohm_cm=75.0)
    c150, g150, lap150 = n0q.build_cable_laplacian(cell, cm_uF_cm2=1.0, rm_ohm_cm2=20000.0, ra_ohm_cm=150.0)
    c300, g300, lap300 = n0q.build_cable_laplacian(cell, cm_uF_cm2=1.0, rm_ohm_cm2=20000.0, ra_ohm_cm=300.0)
    assert np.max(np.abs(c75 - c150)) == 0.0 and np.max(np.abs(c300 - c150)) == 0.0
    assert np.max(np.abs(g75 - g150)) == 0.0 and np.max(np.abs(g300 - g150)) == 0.0
    assert np.max(np.abs(lap75 - 2.0 * lap150)) / np.max(np.abs(lap150)) < 1e-14
    assert np.max(np.abs(lap150 - 2.0 * lap300)) / np.max(np.abs(lap150)) < 1e-14


def test_c4_qualified_hagen_morphologies():
    l1_l23_um = n0q.TARGET_BOUNDS_HAGEN_1750[1]
    for name in ("L5E_mean", "L5E_j4a", "L5E_oi15rpy4"):
        c = n0c.build_single_hagen_profile_cell(name, "L5")
        assert float(min(c.z0.min(), c.z1.min())) < l1_l23_um
    c_l6 = n0c.build_single_hagen_profile_cell("L6E_51-2a.CNG", "L6")
    assert float(min(c_l6.z0.min(), c_l6.z1.min())) > l1_l23_um


def test_c5_reference_common_mode_and_node0b_kernel_parity():
    k_dict, meta = n0c.build_node0c_kernels()
    assert meta["n_primary_cells"] == 432
    assert meta["n_companion_cells"] == 36
    assert meta["max_kirchhoff_err"] < 1e-12
    assert meta["pia0_contact0_max_abs"] < 1e-15
    assert meta["gt200_common_mode_err"] < 1e-12
    assert meta["pia0_common_mode_err"] < 1e-12

    n0b_k, _ = n0b.build_node0b_kernels()
    K_base = k_dict["primary_grid"][0, 1, 1, 0, 0]
    rel = float(np.max(np.abs(K_base - n0b_k["primary"])) / np.max(np.abs(n0b_k["primary"])))
    assert rel < 1e-12


def test_c6_balanced_anova_5way_exact_partition_and_recovery():
    rng = np.random.default_rng(123)
    y = rng.standard_normal((4, 3, 3, 4, 3))
    res = n0c.compute_balanced_anova_5way(y)
    tot_eta = sum(res["main_eta2"].values()) + sum(res["two_way_eta2"].values()) + res["higher_order_eta2"]
    assert abs(tot_eta - 1.0) < 1e-12

    # Pure factor 0 (T_targeting) signal
    t_eff = np.array([1.0, -2.0, 0.5, 0.5])[:, None, None, None, None]
    y_t = np.broadcast_to(t_eff, (4, 3, 3, 4, 3)).copy()
    res_t = n0c.compute_balanced_anova_5way(y_t)
    assert abs(res_t["main_eta2"]["T_targeting"] - 1.0) < 1e-12
    assert res_t["higher_order_eta2"] < 1e-12

    # Pure two-way interaction (T_targeting x R_reference)
    tr_eff = np.array([[1, -1, 0], [-1, 1, 0], [0, 0, 0], [0, 0, 0]], dtype=np.float64)[:, None, None, None, :]
    y_tr = np.broadcast_to(tr_eff, (4, 3, 3, 4, 3)).copy()
    res_tr = n0c.compute_balanced_anova_5way(y_tr)
    assert abs(res_tr["two_way_eta2"]["T_targetingxR_reference"] - 1.0) < 1e-12
