"""LANSA: Exact non-identifiability vs. ill-conditioning, propagated LFP noise covariance, and constraint taxonomy."""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from jomission.anatomy.lansa_identifiability_and_constraints import (
    _build_1d_lfp_and_csd_operators,
    _deposit_point_current_linear,
)


def distinguish_exact_vs_illconditioned_nonidentifiability() -> dict[str, Any]:
    """Separate full-rank numerical ill-conditioning from exact algebraic nullspaces."""
    z_contacts = np.linspace(-0.6, 0.4, 21)
    k_lfp_21, d2, q_20 = _build_1d_lfp_and_csd_operators(z_contacts)

    # 1. Matched contacts & sources (M=21, N=21, dim H0 = 20): full column rank 20, ill-conditioned
    a_matched = k_lfp_21 @ q_20
    s_matched = np.linalg.svd(a_matched, compute_uv=False)
    rank_matched = int(np.sum(s_matched > 1e-12 * s_matched[0]))

    # 2. Underdetermined sub-grid sources (M=21, N=41, dim H0 = 40): exact algebraic non-identifiability
    z_sub = np.linspace(-0.6, 0.4, 41)
    r0_mm = 0.10
    sigma_s_per_m = 0.30
    dist_under = np.sqrt((z_contacts[:, None] - z_sub[None, :]) ** 2 + r0_mm**2)
    k_under = 1.0 / (4.0 * math.pi * sigma_s_per_m * dist_under)  # [21, 41]
    ones_41 = np.ones((41, 1), dtype=np.float64) / math.sqrt(41.0)
    u41, _, _ = np.linalg.svd(ones_41, full_matrices=True)
    q_40 = u41[:, 1:]  # [41, 40]
    a_under = k_under @ q_40  # [21, 40]
    _, s_under, vt_under = np.linalg.svd(a_under, full_matrices=True)
    rank_under = int(np.sum(s_under > 1e-12 * s_under[0]))
    null_dim_under = int(40 - rank_under)
    i_silent = q_40 @ vt_under[-1]
    i_silent /= np.linalg.norm(i_silent)
    silent_lfp_norm = float(np.linalg.norm(k_under @ i_silent))
    silent_kirchhoff_err = float(abs(np.sum(i_silent)))

    # 3. Interior 1D CSD operator (19 x 20): exact 1-D boundary-linear nullspace + well-conditioned 19-D range
    a_csd = (-d2 @ k_lfp_21) @ q_20  # [19, 20]
    _, s_csd, vt_csd = np.linalg.svd(a_csd, full_matrices=True)
    rank_csd = int(np.sum(s_csd > 1e-12 * s_csd[0]))
    null_dim_csd = int(20 - rank_csd)
    i_csd_null = q_20 @ vt_csd[-1]
    i_csd_null /= np.linalg.norm(i_csd_null)
    csd_null_norm = float(np.linalg.norm((-d2 @ k_lfp_21) @ i_csd_null))

    return {
        "A_LFP_matched": {
            "shape": [int(a_matched.shape[0]), int(a_matched.shape[1])],
            "numerical_rank": rank_matched,
            "nullspace_dim": int(20 - rank_matched),
            "kappa": float(s_matched[0] / s_matched[-1]),
            "sigma_min_over_sigma_max": float(s_matched[-1] / s_matched[0]),
            "regime": "ILL_CONDITIONED_FULL_RANK",
        },
        "A_LFP_underdetermined": {
            "shape": [int(a_under.shape[0]), int(a_under.shape[1])],
            "numerical_rank": rank_under,
            "nullspace_dim": null_dim_under,
            "silent_current_norm": float(np.linalg.norm(i_silent)),
            "silent_kirchhoff_err": silent_kirchhoff_err,
            "silent_lfp_norm": silent_lfp_norm,
            "regime": "EXACT_ALGEBRAIC_NONIDENTIFIABILITY",
        },
        "A_CSD_interior": {
            "shape": [int(a_csd.shape[0]), int(a_csd.shape[1])],
            "numerical_rank": rank_csd,
            "nullspace_dim": null_dim_csd,
            "kappa_19d_range": float(s_csd[0] / s_csd[rank_csd - 1]),
            "boundary_linear_null_norm": csd_null_norm,
            "regime": "ONE_DIM_BOUNDARY_NULLSPACE_WELL_CONDITIONED_RANGE",
        },
    }


def qualify_csd_under_propagated_lfp_noise() -> dict[str, Any]:
    """Propagate spatially correlated LFP noise Sigma_Phi to Sigma_CSD = D2 Sigma_Phi D2^T."""
    z_mm = np.linspace(-0.6, 0.4, 21)
    k_lfp, d2, _ = _build_1d_lfp_and_csd_operators(z_mm)

    ret_mask = (z_mm >= -0.10 - 1e-9) & (z_mm <= 0.25 + 1e-9)
    i_ret = np.zeros_like(z_mm)
    i_ret[ret_mask] = 100.0 / float(np.sum(ret_mask))
    i_a = i_ret + _deposit_point_current_linear(z_mm, 0.30, -100.0)
    i_b = (
        i_ret
        + _deposit_point_current_linear(z_mm, 0.24, -50.0)
        + _deposit_point_current_linear(z_mm, 0.36, -50.0)
    )

    delta_phi = k_lfp @ (i_b - i_a)
    delta_csd = -d2 @ delta_phi
    dist_mat = np.abs(z_mm[:, None] - z_mm[None, :])

    corr_lengths = [0.0, 0.05, 0.10, 0.20, 0.40, 0.80]
    sweep = []
    for ell in corr_lengths:
        sigma_phi = np.eye(len(z_mm), dtype=np.float64) if ell <= 0.0 else np.exp(-dist_mat / ell)
        sigma_csd = d2 @ sigma_phi @ d2.T

        snr_lfp_w = float(math.sqrt(float(delta_phi @ np.linalg.solve(sigma_phi, delta_phi))))
        snr_csd_w = float(math.sqrt(float(delta_csd @ np.linalg.solve(sigma_csd, delta_csd))))

        snr_lfp_raw = float(np.linalg.norm(delta_phi) / math.sqrt(float(np.trace(sigma_phi))))
        snr_csd_raw = float(np.linalg.norm(delta_csd) / math.sqrt(float(np.trace(sigma_csd))))

        sweep.append({
            "corr_length_mm": ell,
            "snr_lfp_whitened": snr_lfp_w,
            "snr_csd_whitened": snr_csd_w,
            "dpi_ratio_csd_over_lfp_whitened": float(snr_csd_w / snr_lfp_w),
            "snr_lfp_raw": snr_lfp_raw,
            "snr_csd_raw": snr_csd_raw,
            "raw_ratio_csd_over_lfp": float(snr_csd_raw / snr_lfp_raw),
        })

    # Find exact crossover ell_c* where raw_ratio_csd_over_lfp == 1.0
    crossover_mm = None
    for a, b in zip(sweep, sweep[1:]):
        ra, rb = a["raw_ratio_csd_over_lfp"], b["raw_ratio_csd_over_lfp"]
        if ra < 1.0 <= rb:
            frac = (1.0 - ra) / (rb - ra)
            crossover_mm = float(a["corr_length_mm"] + frac * (b["corr_length_mm"] - a["corr_length_mm"]))
            break

    return {
        "split_half_width_mm": 0.06,
        "kirchhoff_residual_A_pA": float(np.sum(i_a)),
        "kirchhoff_residual_B_pA": float(np.sum(i_b)),
        "crossover_corr_length_mm": crossover_mm,
        "noise_sweep": sweep,
    }


def build_constraint_epistemic_taxonomy() -> dict[str, list[dict[str, str]]]:
    """Classify all modeling constraints into independent, non-binding, and assumed/working tiers."""
    return {
        "INDEPENDENT_MEASURED_OR_PHYSICAL": [
            {"constraint": "Kirchhoff conservation (1^T I = 0)", "basis": "Maxwell quasi-static charge conservation"},
            {"constraint": "Empirical PROTO + 11-area LFP targets", "basis": "Mendoza-Halliday et al. (2024) laminar profiles"},
            {"constraint": "Chen et al. (2023) E/PV/SST/VIP/CHC fractions", "basis": "Stereo-seq mmc5.xlsx (3 monkeys, CC BY 4.0)"},
            {"constraint": "L5/L6 apical span L_ap in [0.20, 0.50] mm", "basis": "Amatrudo et al. (2012); Gilman et al. (2017) morphology"},
        ],
        "NON_BINDING_ON_TESTED_GRID": [
            {"constraint": "C2 unimodal infragranular CSD polarity", "basis": "Redundant after C1 (Delta z <= 0.04 mm < 0.05 mm spacing)"},
            {"constraint": "C3 macaque L5/L6 morphology window", "basis": "Redundant after C1 (L_ap in [0.30, 0.40] mm already inside)"},
        ],
        "ASSUMED_OR_WORKING": [
            {"constraint": "Working physiological coherence |xi| <= 0.40", "basis": "Working bound separating plausible from extreme anti-phase"},
            {"constraint": "Fixed S/D power ratio gamma_S/D = 0.20", "basis": "Canonical baseline ratio for cross-area attainability audit"},
            {"constraint": "Quasi-static r0 = 0.10 mm, sigma = 0.30 S/m", "basis": "Standard isotropic extracellular volume-conduction constants"},
            {"constraint": "Effective uniform synaptic delay (OPEN-80)", "basis": "AdEx2Comp omits physical axonal conduction delays"},
        ],
    }
