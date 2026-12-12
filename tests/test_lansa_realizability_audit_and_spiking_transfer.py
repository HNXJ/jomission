"""Read-only verification tests for LANSA realizability audits & GPU spiking transfer."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "results" / "lansa_divergence" / "realizability_audit_and_spiking_transfer_v1.json"


def _load() -> dict:
    assert ARTIFACT.exists(), f"Missing artifact: {ARTIFACT}"
    return json.loads(ARTIFACT.read_text(encoding="utf-8"))


def test_part1a_psd_and_hard_exclusion_invariants() -> None:
    d = _load()
    p1a = d["part1a_psd_and_hard_exclusion"]
    for k in ("top_1", "top_2", "top_4", "top_8"):
        row = p1a["topk_sparsification_audit"][k]
        assert row["is_psd_before_proj"] is True
        assert math.isfinite(row["r_ab_after_psd_proj"])
        assert math.isfinite(row["r_gm40_after_psd_proj"])

    for k in ("remove_D_AMPA__D_PV", "remove_M_SST__D_PV", "remove_both_67_and_57"):
        row = p1a["pair_removal_audit"][k]
        assert row["is_psd_before_proj"] is True
        assert math.isfinite(row["r_ab_after_psd_proj"])

    for k in (
        "unconstrained",
        "hard_exclude_D_AMPA__D_PV",
        "hard_exclude_M_SST__D_PV",
        "hard_exclude_both_67_and_57",
    ):
        row = p1a["hard_exclusion_reoptimization"][k]
        assert row["min_eig_ab"] >= -1e-8
        assert row["min_eig_gm"] >= -1e-8
        assert row["max_excluded_abs_entry"] < 1e-6
        assert row["r_ab"] > 0.80 and row["r_gm40"] > 0.65


def test_part1b_gain_bounds_nonnormality_ablations_and_loao() -> None:
    d = _load()
    p1b = d["part1b_gain_bounded_linear_circuit_audits"]
    for g_val in (0.5, 1.0, 2.0, 4.0):
        row = p1b["gain_bound_sweep"][f"G_max_{g_val}"]
        assert row["hurwitz_stable"] is True
        assert row["max_G_ij"] <= g_val + 1e-6
        assert row["spectral_abscissa_s_inv"] <= -5.0 + 1e-4
        assert math.isfinite(row["numerical_abscissa_s_inv"])
        assert row["peak_resolvent_norm"] > 0.0
        assert row["eigvec_cond_kappa_V"] >= 1.0

    avr = p1b["acute_vs_reoptimized_ablations_at_G2"]
    assert set(avr["acute_fixed_parameter"].keys()) == {
        "acute_no_interlaminar",
        "acute_no_SST",
        "acute_uniform_timescales",
    }
    assert set(avr["independently_reoptimized"].keys()) == {
        "reopt_M1_no_interlaminar",
        "reopt_M2_no_SST",
        "reopt_M3_uniform_timescales",
    }
    for row in avr["independently_reoptimized"].values():
        assert row["hurwitz_stable"] is True
        assert row["max_G_ij"] <= 2.0 + 1e-6

    loao = p1b["leave_one_area_out_holdout_at_G2"]
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        fold = loao[f"holdout_{area}"]
        assert fold["held_out_area"] == area
        assert area not in fold["train_areas"]
        ev = fold["held_out_eval"]
        for key in ("r_ab", "r_gm40", "P_sup_ab", "P_deep_ab", "peak_freq_ab_hz", "peak_freq_gm40_hz"):
            assert math.isfinite(ev[key])


def test_part2_spiking_transfer_finite_and_bounded() -> None:
    d = _load()
    assert d["backend"] == "gpu"
    p2 = d["part2_spectrum_blind_spiking_transfer"]
    for arm in (
        "S0_baseline_L0",
        "S1_L5_global_R4",
        "S2_M0_pathway_transfer",
        "S3_M0_pathway_plus_M_local",
    ):
        row = p2[arm]
        assert row["all_finite"] is True
        assert row["n_seeds"] == 3
        assert math.isfinite(row["V1_r_ab"]["mean"])
        assert math.isfinite(row["V1_r_gm40"]["mean"])
        assert math.isfinite(row["coh_D_AMPA__D_PV_ab"]["mean"])
        assert math.isfinite(row["coh_M_SST__D_PV_ab"]["mean"])
