#!/usr/bin/env python3
"""Build macaque 6-layer/S-M-D population tensors and discrepancy/prospective analysis JSONs."""

from __future__ import annotations

import json
from pathlib import Path

from jomission.anatomy.macaque_tensor import build_macaque_population_tensor
from jomission.anatomy.prospective_analysis import (
    analyze_h_cl1_t4_spatial_currents,
    analyze_sst_capacitive_admittance,
    quantify_model_discrepancies,
    quantify_tensor_uncertainty_and_missingness,
    verify_multiarea_macaque_symmetry_null,
)

ROOT = Path(__file__).resolve().parents[1]
TENSOR_OUT = ROOT / "results/anatomy/macaque_population_tensor.json"
ANALYSIS_OUT = ROOT / "results/anatomy/discrepancy_and_prospective_analysis.json"


def main() -> int:
    tensor = build_macaque_population_tensor()
    TENSOR_OUT.parent.mkdir(parents=True, exist_ok=True)
    TENSOR_OUT.write_text(json.dumps(tensor, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    discrepancies = quantify_model_discrepancies(tensor)
    t4 = analyze_h_cl1_t4_spatial_currents()
    admittance = analyze_sst_capacitive_admittance()
    fix_sym = verify_multiarea_macaque_symmetry_null(tensor)
    uncertainty = quantify_tensor_uncertainty_and_missingness(tensor)

    analysis = {
        "schema": "jomission.discrepancy_and_prospective_analysis.v1",
        "zero_new_simulations": True,
        "discrepancies": discrepancies,
        "h_cl1_t4_spatial_currents": t4,
        "sst_capacitive_admittance": admittance,
        "fixation_multiarea_symmetry_null": fix_sym,
        "tensor_uncertainty_and_missingness": uncertainty,
    }
    ANALYSIS_OUT.write_text(json.dumps(analysis, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"MACAQUE_ARCH_BUILD_PASS: areas={len(tensor['areas'])} "
        f"t4a_max_r={t4['theorem_t4_a_population_ratio_invariance']['global_max_r_ab_across_all_arms_and_refs']:.4f} "
        f"admittance_20_over_80={admittance['selectivity_ratio_20Hz_over_80Hz']:.2f}x "
        f"fix_sym={fix_sym['all_exact_zero']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
