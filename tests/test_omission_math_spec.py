"""Tests for Paper III (Omission) mathematical specification and Theorem 1-3 numerical verification."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_MD = ROOT / "docs/subprojects/omission/OMISSION_MATHEMATICAL_SPEC_2026-12-09.md"
VER_JSON = ROOT / "results/omission_theory/omission_math_spec_verification.json"


def test_omission_spec_and_theorems_verified() -> None:
    assert SPEC_MD.exists()
    spec_txt = SPEC_MD.read_text(encoding="utf-8")
    for tok in ("D-OM-1", "D-OM-2", "D-OM-3", "AAAA", "AAAB", "AAAO", "Theorem 1", "Theorem 2", "Theorem 3"):
        assert tok in spec_txt

    assert VER_JSON.exists()
    data = json.loads(VER_JSON.read_text(encoding="utf-8"))
    assert data["empirical_omission_data_accessed"] is False
    assert data["omission_firewall_preserved"] is True
    assert data["reserved_owner_decisions"] == ["D-OM-1", "D-OM-2", "D-OM-3"]

    # Orthogonal 45 / 135 deg vectors
    assert abs(data["geometry"]["v_A_dot_v_B"]) < 1e-12

    # Theorem 1: memoryless controller fails
    t1 = data["theorem_1_memoryless_impossibility"]
    assert abs(t1["from_equilibrium"]["E_A_omit"]) < 1e-12
    assert abs(t1["delta_E_A_omit"]) < 1e-12

    # Theorem 2: normative predictive control cancels expected AAAA and overshoots on AAAO
    t2 = data["theorem_2_normative_predictive_control"]
    assert t2["aaaa_exact_cancellation"]["max_x_norm"] < 1e-12
    assert t2["aaao_overshoot"]["E_A_omit"] > 1.0
    assert abs(t2["aaao_overshoot"]["E_B_omit"]) < 1e-12
    assert t2["aaao_overshoot"]["disp_A_min"] < -0.01
    assert t2["delta_E_A_omit"] > 1.0

    # Theorem 3: minimal recurrent phase bank learns orthogonal directional predictions
    t3 = data["theorem_3_minimal_recurrent_substrate"]
    assert t3["d_mem"] >= 2
    assert t3["aaaa_trained_tested_on_aaao"]["E_A_omit"] > 0.5
    assert abs(t3["aaaa_trained_tested_on_aaao"]["E_B_omit"]) < 1e-3
    assert t3["aaab_trained_tested_on_aaao"]["E_B_omit"] > 0.3
