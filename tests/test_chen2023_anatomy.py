"""Unit tests for Chen et al. (2023) macaque cortical anatomy extraction."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from jomission.anatomy.chen2023 import (
    CONFLICT_7A_AREAS,
    DEFAULT_PORTAL_CSV,
    DEFAULT_SOURCE_DIR,
    FIXATION_TARGET_AREAS,
    VISUAL_TARGET_AREAS,
    build_chen2023_summary,
    load_mmc5_densities,
    verify_source_hashes,
)

ROOT = Path(__file__).resolve().parents[1]
SUMMARY_JSON = ROOT / "results/anatomy/chen2023_summary.json"


@pytest.fixture(scope="module")
def summary() -> dict:
    return build_chen2023_summary(DEFAULT_SOURCE_DIR, DEFAULT_PORTAL_CSV)


def test_source_hashes_exact() -> None:
    hashes = verify_source_hashes(DEFAULT_SOURCE_DIR, DEFAULT_PORTAL_CSV)
    assert len(hashes) == 6


def test_taxonomy_and_region_accounting(summary: dict) -> None:
    tax = summary["taxonomy_reconciliation"]
    assert tax["n_regions"] == 143
    assert tax["mmc2_total_types"] == 264
    assert tax["mmc5_observed_types"] == 257
    assert tax["absent_from_mmc5_count"] == 7
    assert set(tax["absent_from_mmc5"]) == {
        "ASC.17", "ASC.18", "L2.10", "L2.11", "L2/3.22", "L2/3.25", "L4/5.17",
    }
    assert tax["absent_gaba_types"] == []


def test_neuronal_and_inhibitory_simplices_sum_to_one() -> None:
    mmc5 = load_mmc5_densities(DEFAULT_SOURCE_DIR)
    for region, rec in mmc5["by_region"].items():
        assert math.isclose(sum(rec["neuronal_composition"].values()), 1.0, abs_tol=1e-12), region
        assert math.isclose(sum(rec["inhibitory_composition"].values()), 1.0, abs_tol=1e-12), region


def test_agranular_areas_have_missing_m_never_zero(summary: dict) -> None:
    portal_areas = summary["target_areas_portal_f001"]["areas"]
    for agranular in ("F1", "F2", "F7"):
        m_row = portal_areas[agranular]["modules"]["M"]
        assert m_row["missing"] is True
        assert m_row["R_sst_pvalb"] is None


def test_biological_sanity_and_provenance(summary: dict) -> None:
    mmc5_areas = summary["target_areas_mmc5"]
    for area in VISUAL_TARGET_AREAS + FIXATION_TARGET_AREAS:
        assert area in mmc5_areas
    for area in CONFLICT_7A_AREAS:
        assert summary["target_areas_portal_f001"]["areas"][area]["status"] == "CONFLICT_7A"
    # V1 has higher total cell density than high-hierarchy 46d and U-shaped R_M < R_S, R_D
    assert mmc5_areas["V1"]["density_per_mm2"]["total"] > mmc5_areas["46d"]["density_per_mm2"]["total"]
    v1_mods = summary["target_areas_portal_f001"]["areas"]["V1"]["modules"]
    assert v1_mods["M"]["R_sst_pvalb"] < v1_mods["S"]["R_sst_pvalb"]
    assert v1_mods["M"]["R_sst_pvalb"] < v1_mods["D"]["R_sst_pvalb"]
    assert summary["target_areas_portal_f001"]["n_animals"] == 1
    assert summary["monkey_f001_vs_mmc5_crosscheck"]["pearson_r"] > 0.90


def test_committed_summary_matches_live_extraction(summary: dict) -> None:
    assert SUMMARY_JSON.exists()
    committed = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    assert committed["schema"] == summary["schema"]
    assert committed["taxonomy_reconciliation"] == summary["taxonomy_reconciliation"]
    assert committed["monkey_f001_vs_mmc5_crosscheck"] == summary["monkey_f001_vs_mmc5_crosscheck"]
