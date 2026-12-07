#!/usr/bin/env python3
"""Tests for CL1 Tier 2 zero-new-simulation dynamics vs spatial expression decomposition."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_tier2_decomp as t2d  # noqa: E402


def test_shapley_and_path_identities_linear_and_nonlinear():
    # Linear (additive) positive control: Delta_path == 0
    f00 = np.array([1.0, 2.0, 3.0, 4.0, 1.5, 2.5, 3.5, 4.5])
    f10 = f00 + 0.3
    f01 = f00 + 0.5
    f11 = f00 + 0.8
    lin = t2d.compute_shapley_and_paths(f00, f10, f01, f11)
    assert lin["max_algebraic_err"] < 1e-12
    assert abs(lin["delta_path_interaction"]["mean"]) < 1e-12
    assert abs(lin["shapley_dyn"]["mean"] - 0.3) < 1e-12
    assert abs(lin["shapley_expr"]["mean"] - 0.5) < 1e-12

    # Nonlinear (interacting) control: Delta_path != 0, exact Shapley sum
    f11_nl = f11 + 0.4
    nl = t2d.compute_shapley_and_paths(f00, f10, f01, f11_nl)
    assert nl["max_algebraic_err"] < 1e-12
    assert abs(nl["delta_path_interaction"]["mean"] - 0.4) < 1e-12
    assert abs((nl["shapley_dyn"]["mean"] + nl["shapley_expr"]["mean"]) - nl["delta_tot"]["mean"]) < 1e-12


def test_cl1_tier2_decomp_receipts_and_physical_validity():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier2_decomp" / "decomp_summary.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_tier2_decomp.v1"
    assert doc["frozen_primary_outcome"] == "CL1_T2_NULL_OR_UNREPLICATED"
    assert doc["inference_tier"] == "SECONDARY_DESCRIPTIVE"
    assert doc["zero_new_simulations"] is True
    assert doc["gates"]["all_ok"] is True
    assert doc["gates"]["fig4_text_overlaps"] == 0
    assert doc["physical_validity_verdict"]["algebraically_exact"] is True
    assert doc["physical_validity_verdict"]["physically_separable_causal_claim"] is False
    assert (ROOT / doc["figure"]).is_file()
