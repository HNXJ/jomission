#!/usr/bin/env python3
"""Synthetic & configuration qualification tests for CL1 Minimal Closed-Loop 2x2 Protocol.

Zero spiking simulations executed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_closed_loop_2x2 as cl1  # noqa: E402


def test_cl1_interaction_contrast_exact_and_null():
    q00 = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    q10 = q00 + 0.5
    q01 = q00 + 0.3
    q11 = q00 + 0.8  # pure additive -> I == 0
    res_null = cl1.compute_interaction_contrast(q00, q10, q01, q11)
    assert abs(res_null["interaction_I"]["mean"]) < 1e-15
    assert res_null["interaction_I"]["p_perm_exact"] == 1.0
    assert abs(res_null["drive_main"]["mean"] - 0.5) < 1e-15
    assert abs(res_null["target_main"]["mean"] - 0.3) < 1e-15

    q11_int = q11 + 0.4
    res_int = cl1.compute_interaction_contrast(q00, q10, q01, q11_int)
    assert abs(res_int["interaction_I"]["mean"] - 0.4) < 1e-15
    assert abs(res_int["interaction_I"]["p_perm_exact"] - (2.0 / 32.0)) < 1e-15


def test_cl1_realized_synaptic_charge_detects_driving_force_shift():
    g = np.full((100, 2), 2.0)  # AMPA (0 mV), GABA (-80 mV)
    rev = np.array([0.0, -80.0])

    v_ref = np.full((100, 1), -65.0)
    res_eq = cl1.compute_realized_synaptic_charge(g, v_ref, rev, dt_ms=0.1, v_ref_mV=-65.0)
    assert max(abs(x) for x in res_eq["rel_discrepancy"]) < 1e-15

    v_dep = np.full((100, 1), -60.0)  # +5 mV depolarization
    res_dep = cl1.compute_realized_synaptic_charge(g, v_dep, rev, dt_ms=0.1, v_ref_mV=-65.0)
    assert abs(res_dep["rel_discrepancy"][0] - (-5.0 / 65.0)) < 1e-14
    assert abs(res_dep["rel_discrepancy"][1] - (5.0 / 15.0)) < 1e-14


def test_cl1_population_spike_spectra_band_recovery():
    t_ms = np.arange(6000, dtype=np.float64)
    s_20 = 10.0 + 3.0 * np.sin(2.0 * np.pi * 20.0 * t_ms * 1e-3)
    s_80 = 10.0 + 3.0 * np.sin(2.0 * np.pi * 80.0 * t_ms * 1e-3)
    counts = np.stack([s_20, s_80], axis=1)
    spec = cl1.compute_population_spike_spectra(counts)
    assert spec["ab_power"][0] > 100.0 * spec["gm_power"][0]
    assert spec["gm_power"][1] > 100.0 * spec["ab_power"][1]


def test_cl1_discovery_confirmation_disjoint_guard():
    cl1.verify_discovery_confirmation_split(cl1.DISCOVERY_SEEDS, cl1.CONFIRMATION_SEEDS)
    with pytest.raises(ValueError, match="overlap"):
        cl1.verify_discovery_confirmation_split((1, 2, 3), (3, 4, 5))


def test_cl1_tier1_caminos_layout_preserves_integrated_conductance():
    c0 = cl1.inspect_cl1_tier1_config("D0_canonical", seed=1)
    c1 = cl1.inspect_cl1_tier1_config("D1_deep_som_balance", seed=1)
    assert c0["sizes"] == c1["sizes"]
    assert c0["tau_sst"] == c1["tau_sst"] == {"S": 15.0, "M": 15.0, "D": 15.0}
    assert c0["triple_drive"] is None
    assert c1["triple_drive"] == [
        {"area": "C", "layer": "S", "cell_type": "SOM", "drive": -20.0},
        {"area": "C", "layer": "D", "cell_type": "SOM", "drive": 20.0},
    ]
    # Verify identical receptor definitions and synaptic connections across D0 and D1 (only metadata triple_drive differs)
    d0 = {k: v for k, v in vars(c0["cfg"]).items() if "metadata" not in k}
    d1 = {k: v for k, v in vars(c1["cfg"]).items() if "metadata" not in k}
    assert d0 == d1
