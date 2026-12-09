"""Unit tests for LANSA Kirchhoff-LFP non-identifiability and non-circular joint constraint funnel."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def test_lansa_identifiability_and_constraints_receipt() -> None:
    res_path = ROOT / "results/anatomy/lansa_identifiability_and_constraints.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True

    ni = data["kirchhoff_lfp_nonidentifiability"]
    assert ni["hyperplane_orthogonality_err"] < 1e-12
    assert ni["kappa_lfp"] > ni["kappa_csd"]
    sw = {round(row["split_half_width_mm"], 2): row for row in ni["quadrupolar_perturbation_sweep"]}
    assert abs(sw[0.06]["kirchhoff_residual_mono_pA"]) < 1e-12
    assert abs(sw[0.06]["kirchhoff_residual_split_pA"]) < 1e-12
    assert sw[0.06]["csd_to_lfp_discrimination_gain"] > 2.0

    fn = data["joint_constraint_funnel"]
    counts = [st["count"] for st in fn["stages"]]
    assert counts[0] == 1512
    for a, b in zip(counts, counts[1:]):
        assert a >= b
    assert counts[-1] > 0

    ea = fn["eleven_area_math_vs_phys_summary"]
    assert ea["incoherent_pass"] == 4
    assert ea["phys_plausible_pass_xi_le_0p40"] == 6
    assert ea["math_attainable_pass_xi_le_1p0"] == 9
    assert ea["unattainable"] == 2
    assert ea["one_dof_sink_only_pass"] == 4
