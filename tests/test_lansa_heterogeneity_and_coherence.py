"""Unit tests for LANSA coherence attainability, cross-area heterogeneity, and Kirchhoff non-uniqueness."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_heterogeneity_and_coherence import prove_kirchhoff_non_uniqueness  # noqa: E402


def test_kirchhoff_non_uniqueness_lfp_matched_csd_divergent() -> None:
    z = np.linspace(-0.6, 0.4, 21)
    nu = prove_kirchhoff_non_uniqueness(z)
    assert nu["kirchhoff_residual_A_pA"] == 0.0
    assert nu["kirchhoff_residual_B_pA"] == 0.0
    assert nu["lfp_power_corr"] > 0.90
    assert nu["csd_second_diff_corr"] < nu["lfp_power_corr"]


def test_lansa_heterogeneity_and_coherence_receipt() -> None:
    res_path = ROOT / "results/anatomy/lansa_heterogeneity_and_coherence.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True
    assert data["quarantined_areas_excluded_from_anatomy_regression"] == ["7A"]
    assert "7A" not in data["heterogeneity_regression_8_unambiguous_areas"]["areas"]
    sw = data["finite_sweep_1dof_area_adapted_sink"]
    assert sw["n_passing_060_area_adapted"] >= sw["n_passing_060_fixed_z030"]
