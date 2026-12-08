"""Tests for macaque 6-layer/S-M-D population tensors, factorization, and prospective theory."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from jomission.anatomy.macaque_tensor import (
    CANONICAL_MACAQUE_18_AREAS,
    FactorizedCorticalArchitecture,
    build_macaque_population_tensor,
)
from jomission.anatomy.prospective_analysis import (
    analyze_h_cl1_t4_spatial_currents,
    analyze_sst_capacitive_admittance,
    quantify_model_discrepancies,
    verify_multiarea_macaque_symmetry_null,
)

ROOT = Path(__file__).resolve().parents[1]
TENSOR_JSON = ROOT / "results/anatomy/macaque_population_tensor.json"
ANALYSIS_JSON = ROOT / "results/anatomy/discrepancy_and_prospective_analysis.json"


@pytest.fixture(scope="module")
def tensor() -> dict:
    return build_macaque_population_tensor()


def test_6layer_tensor_conservation_and_agranular_missingness(tensor: dict) -> None:
    assert len(tensor["areas"]) == 22  # 18 canonical + 4 quarantined 7A
    for area in CANONICAL_MACAQUE_18_AREAS:
        rec = tensor["areas"][area]
        assert rec["status"] == "CANONICAL_MAPPED"
        assert rec["area_conservation_max_err"] < 1e-12
        for layer, lrec in rec["layers_6"].items():
            if lrec is not None:
                assert math.isclose(sum(lrec["derived_neuronal_simplex"].values()), 1.0, abs_tol=1e-12)
    # Agranular F1/F2/F7 have L4 = None (never 0) and V4 coverage ratio ~0.407
    for agr in ("F1", "F2", "F7"):
        assert tensor["areas"][agr]["layers_6"]["L4"] is None
        assert tensor["areas"][agr]["modules_4"]["M"] is None
    assert math.isclose(tensor["areas"]["V4"]["portal_layer_coverage_ratio"], 0.407, abs_tol=0.01)


def test_factorized_architecture_guard(tensor: dict) -> None:
    arch = FactorizedCorticalArchitecture(
        area="V1",
        population=tensor["areas"]["V1"],
        connectivity={"p_local": 0.07},
        synaptic_strength={"w_ee_nS": 2.0},
        receptor_kinetics={"tau_ampa_ms": 2.0},
        morphology_dipole={"z_soma_mm": 0.0},
        compartment_targeting={"ff_comp": "soma"},
    )
    arch.assert_factorized()

    bad = FactorizedCorticalArchitecture(
        area="V1",
        population={"L4": {"E": 0.8}, "weight_nS": 2.0},
        connectivity={},
        synaptic_strength={},
        receptor_kinetics={},
        morphology_dipole={},
        compartment_targeting={},
    )
    with pytest.raises(ValueError, match="Factorization violation"):
        bad.assert_factorized()


def test_discrepancies_and_prospective_theorems(tensor: dict) -> None:
    disc = quantify_model_discrepancies(tensor)
    assert disc["jaxfne_canonical_vs_V1"]["mean_js_divergence_bits"] > 0.1
    assert disc["jaxfne_suite2_v1_vs_V1"]["max_layer_E_abs_error"] > 0.5

    t4 = analyze_h_cl1_t4_spatial_currents()
    assert t4["theorem_t4_a_population_ratio_invariance"]["global_max_r_ab_across_all_arms_and_refs"] < 0.60
    assert t4["theorem_t4_b_spatial_current_shift"]["n_passing_dipole_configs"] > 0

    adm = analyze_sst_capacitive_admittance()
    assert adm["selectivity_ratio_20Hz_over_80Hz"] > 2.5

    sym = verify_multiarea_macaque_symmetry_null(tensor)
    assert sym["all_exact_zero"] is True


def test_committed_architecture_jsons_match() -> None:
    assert TENSOR_JSON.exists()
    assert ANALYSIS_JSON.exists()
    t = json.loads(TENSOR_JSON.read_text(encoding="utf-8"))
    a = json.loads(ANALYSIS_JSON.read_text(encoding="utf-8"))
    assert t["schema"] == "jomission.macaque_population_tensor.v1"
    assert a["zero_new_simulations"] is True
