"""Unit tests for LANSA exact coherence envelope, distributed-return limit, and epistemic tags."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_t4_analytical import (  # noqa: E402
    distributed_return_dipole_potential,
    exact_coherence_envelope,
    two_point_dipole_potential,
)


def test_exact_coherence_envelope_matches_dense_grid() -> None:
    z = np.linspace(-0.6, 0.4, 21)
    v_s, _ = two_point_dipole_potential(z, -0.45, -0.25)
    v_d, _ = two_point_dipole_potential(z, 0.0, 0.30)
    y = np.exp(-((z - 0.30) ** 2) / 0.04)

    for gamma in (0.05, 0.20, 0.50, 1.0):
        env = exact_coherence_envelope(v_s, v_d, y, gamma)
        xis = np.linspace(-1.0, 1.0, 2001)
        a = gamma * (v_s ** 2) + (v_d ** 2)
        b = 2.0 * np.sqrt(gamma) * v_s * v_d
        yc = y - np.mean(y)
        r_grid = []
        for xi in xis:
            p = a + xi * b
            pc = p - np.mean(p)
            r_grid.append(float(np.dot(pc, yc) / (np.linalg.norm(pc) * np.linalg.norm(yc))))
        assert abs(env["r_min"] - min(r_grid)) < 1e-6
        assert abs(env["r_max"] - max(r_grid)) < 1e-6


def test_distributed_return_limit_recovers_two_point_dipole_and_conservation() -> None:
    z = np.linspace(-0.6, 0.4, 21)
    v_2pt, k_2pt = two_point_dipole_potential(z, -0.10, 0.30)
    v_dist, k_dist = distributed_return_dipole_potential(z, 0.30, -0.10 - 1e-6, -0.10 + 1e-6)
    assert k_2pt == 0.0 and k_dist == 0.0
    np.testing.assert_allclose(v_dist, v_2pt, rtol=1e-7, atol=1e-8)


def test_lansa_t4_coherence_and_asymmetry_receipt() -> None:
    res_path = ROOT / "results/anatomy/lansa_t4_coherence_and_asymmetry.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True
    assert data["max_kirchhoff_residual_pA"] < 1e-12
    eb = data["epistemic_boundaries"]
    assert "exact_mathematical_bounds" in eb and "finite_parameter_sweeps" in eb and "biological_hypotheses_held_H_CL1_T4" in eb
    ratios = [r["deep_to_return_power_ratio"] for r in data["exact_asymmetry_law"]]
    assert ratios[-1] > ratios[0]
