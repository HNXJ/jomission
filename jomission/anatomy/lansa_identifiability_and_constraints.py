"""LANSA current-source non-identifiability (SVD/Laplacian) and non-circular joint constraint funnel."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from jomission.anatomy.lansa_heterogeneity_and_coherence import analyze_lansa_heterogeneity_and_coherence
from jomission.anatomy.lansa_t4_analytical import (
    distributed_return_dipole_potential,
    two_point_dipole_potential,
)
from jomission.anatomy.prospective_analysis import DEFAULT_LFP_Y

ROOT = Path(__file__).resolve().parents[2]


def _build_1d_lfp_and_csd_operators(
    z_mm: np.ndarray,
    r0_mm: float = 0.10,
    sigma_s_per_m: float = 0.30,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (K_LFP [N,N], D2_CSD [N-2,N], Q_kirchhoff [N,N-1])."""
    n = len(z_mm)
    dz = float(z_mm[1] - z_mm[0])
    dist = np.sqrt((z_mm[:, None] - z_mm[None, :]) ** 2 + r0_mm**2)
    # 1 pA at 1 mm -> nV scale factor 1 / (4*pi*sigma)
    k_lfp = 1.0 / (4.0 * math.pi * sigma_s_per_m * dist)

    d2 = np.zeros((n - 2, n), dtype=np.float64)
    for i in range(n - 2):
        d2[i, i] = 1.0 / (dz * dz)
        d2[i, i + 1] = -2.0 / (dz * dz)
        d2[i, i + 2] = 1.0 / (dz * dz)

    # Orthonormal basis for Kirchhoff hyperplane {1^T I = 0}
    ones = np.ones((n, 1), dtype=np.float64) / math.sqrt(n)
    u_full, _, _ = np.linalg.svd(ones, full_matrices=True)
    q_kirchhoff = u_full[:, 1:]  # [N, N-1], orthogonal to 1
    return k_lfp, d2, q_kirchhoff


def _deposit_point_current_linear(z_mm: np.ndarray, z_pos: float, amp_pA: float) -> np.ndarray:
    """Deposit point current onto discrete grid via linear interpolation, preserving exact sum == amp_pA."""
    out = np.zeros_like(z_mm, dtype=np.float64)
    if z_pos <= z_mm[0]:
        out[0] = amp_pA
        return out
    if z_pos >= z_mm[-1]:
        out[-1] = amp_pA
        return out
    idx = int(np.searchsorted(z_mm, z_pos) - 1)
    w_hi = (z_pos - z_mm[idx]) / (z_mm[idx + 1] - z_mm[idx])
    out[idx] = amp_pA * (1.0 - w_hi)
    out[idx + 1] = amp_pA * w_hi
    return out


def analyze_kirchhoff_lfp_nonidentifiability() -> dict[str, Any]:
    """Prove and quantify Kirchhoff-LFP volume-conduction ill-conditioning vs. 1D CSD Laplacian."""
    z_mm = np.linspace(-0.6, 0.4, 21)
    k_lfp, d2, q_kirch = _build_1d_lfp_and_csd_operators(z_mm)

    a_lfp = k_lfp @ q_kirch
    a_csd = (-d2 @ k_lfp) @ q_kirch

    s_lfp = np.linalg.svd(a_lfp, compute_uv=False)
    s_csd = np.linalg.svd(a_csd, compute_uv=False)

    kappa_lfp = float(s_lfp[0] / s_lfp[-1])
    kappa_csd = float(s_csd[0] / s_csd[-1])
    s_lfp_norm = (s_lfp / s_lfp[0]).tolist()
    s_csd_norm = (s_csd / s_csd[0]).tolist()

    # Baseline monopolar sink at z=+0.30 mm (-100 pA) + uniform distributed return over [-0.10, +0.25] mm
    ret_mask = (z_mm >= -0.10 - 1e-9) & (z_mm <= 0.25 + 1e-9)
    i_ret = np.zeros_like(z_mm)
    i_ret[ret_mask] = 100.0 / float(np.sum(ret_mask))
    i_mono = i_ret + _deposit_point_current_linear(z_mm, 0.30, -100.0)
    phi_mono = k_lfp @ i_mono
    csd_mono = -d2 @ phi_mono

    perturbation_sweep = []
    for dz_split in (0.02, 0.04, 0.06, 0.08, 0.10, 0.12):
        i_split = (
            i_ret
            + _deposit_point_current_linear(z_mm, 0.30 - dz_split, -50.0)
            + _deposit_point_current_linear(z_mm, 0.30 + dz_split, -50.0)
        )
        delta_i = i_split - i_mono
        phi_split = k_lfp @ i_split
        csd_split = -d2 @ phi_split

        rel_i = float(np.linalg.norm(delta_i) / np.linalg.norm(i_mono))
        rel_phi = float(np.linalg.norm(phi_split - phi_mono) / np.linalg.norm(phi_mono))
        rel_csd = float(np.linalg.norm(csd_split - csd_mono) / np.linalg.norm(csd_mono))
        perturbation_sweep.append({
            "split_half_width_mm": dz_split,
            "kirchhoff_residual_mono_pA": float(np.sum(i_mono)),
            "kirchhoff_residual_split_pA": float(np.sum(i_split)),
            "rel_current_perturbation": rel_i,
            "rel_lfp_change": rel_phi,
            "rel_csd_change": rel_csd,
            "csd_to_lfp_discrimination_gain": float(rel_csd / max(rel_phi, 1e-12)),
        })

    return {
        "n_depths": int(len(z_mm)),
        "kirchhoff_subspace_dim": int(q_kirch.shape[1]),
        "hyperplane_orthogonality_err": float(np.max(np.abs(np.sum(q_kirch, axis=0)))),
        "kappa_lfp": kappa_lfp,
        "kappa_csd": kappa_csd,
        "condition_number_ratio_lfp_over_csd": float(kappa_lfp / kappa_csd),
        "singular_values_lfp_norm": s_lfp_norm,
        "singular_values_csd_norm": s_csd_norm,
        "high_freq_mode_attenuation_lfp_mode15": float(s_lfp_norm[14]),
        "high_freq_mode_retention_csd_mode15": float(s_csd_norm[14]),
        "quadrupolar_perturbation_sweep": perturbation_sweep,
    }


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    den = math.sqrt(float(np.dot(ac, ac) * np.dot(bc, bc)))
    return float(np.dot(ac, bc) / den) if den > 1e-24 else 0.0


def _has_unimodal_infragranular_sink(csd_d: np.ndarray, z_csd: np.ndarray) -> bool:
    """Check whether -D2(v_d) has a single dominant negative sink below L4 (z > 0) without double-peak splitting."""
    infra = csd_d[z_csd > 0.0]
    if len(infra) < 3:
        return False
    # Count strict local minima in infragranular CSD that are at least 20% of the global sink magnitude
    global_min = float(np.min(infra))
    if global_min >= 0.0:
        return False
    n_deep_minima = 0
    for k in range(1, len(infra) - 1):
        if infra[k] < infra[k - 1] and infra[k] < infra[k + 1] and infra[k] <= 0.20 * global_min:
            n_deep_minima += 1
    if infra[0] < infra[1] and infra[0] <= 0.20 * global_min:
        n_deep_minima += 1
    if infra[-1] < infra[-2] and infra[-1] <= 0.20 * global_min:
        n_deep_minima += 1
    return n_deep_minima == 1


def analyze_joint_constraint_funnel() -> dict[str, Any]:
    """Evaluate non-circular nested constraint funnel C0..C4 over 1,512 Kirchhoff-exact configurations."""
    y_data = json.loads(DEFAULT_LFP_Y.read_text(encoding="utf-8"))
    z_mm = np.asarray(y_data["axes"]["bin_center_rel_L4"], dtype=np.float64)
    freqs = np.asarray(y_data["axes"]["freq_hz"], dtype=np.float64)
    b_ab = (freqs >= 10.0) & (freqs <= 30.0)
    proto = np.median(np.asarray(y_data["Y"], dtype=np.float64), axis=2)[:, b_ab].mean(axis=1)

    dz = float(z_mm[1] - z_mm[0])
    z_csd = z_mm[1:-1]
    gamma = 0.20

    # Superficial 2-point dipole basis (matching lansa_heterogeneity_and_coherence.py)
    v_s, _ = two_point_dipole_potential(z_mm, -0.45, -0.25, sigma_e_S_per_m=0.3, eps_mm=0.08)

    z_snks = [round(float(x), 4) for x in np.linspace(0.05, 0.35, 7)]
    l_aps = [round(float(x), 4) for x in np.linspace(0.10, 0.90, 9)]
    splits = [0.0, 0.04, 0.06, 0.10]
    xis = [-1.0, -0.8, -0.6, -0.4, -0.2, 0.0]

    records = []
    for z_snk in z_snks:
        for l_ap in l_aps:
            z_lo = z_snk - l_ap
            z_hi = max(z_snk - 0.05, z_lo + 0.02)
            for sw in splits:
                if sw == 0.0:
                    v_d, _ = distributed_return_dipole_potential(
                        z_mm, z_snk, z_lo, z_hi, i_amp_pA=100.0, sigma_e_S_per_m=0.3, eps_mm=0.08
                    )
                else:
                    v1, _ = distributed_return_dipole_potential(
                        z_mm, z_snk - sw, z_lo, z_hi, i_amp_pA=50.0, sigma_e_S_per_m=0.3, eps_mm=0.08
                    )
                    v2, _ = distributed_return_dipole_potential(
                        z_mm, z_snk + sw, z_lo, z_hi, i_amp_pA=50.0, sigma_e_S_per_m=0.3, eps_mm=0.08
                    )
                    v_d = v1 + v2
                csd_d = -np.diff(v_d, 2) / (dz * dz)
                unimodal_csd = _has_unimodal_infragranular_sink(csd_d, z_csd)
                morph_ok = (0.20 <= l_ap <= 0.50) and (0.20 <= z_snk <= 0.35)
                for xi in xis:
                    p_lfp = gamma * (v_s**2) + (v_d**2) + 2.0 * xi * math.sqrt(gamma) * v_s * v_d
                    r_lfp = _pearson(p_lfp, proto)
                    records.append({
                        "z_snk_mm": z_snk,
                        "l_ap_mm": l_ap,
                        "split_half_width_mm": sw,
                        "xi": xi,
                        "r_lfp": r_lfp,
                        "p_lfp": p_lfp,
                        "csd_d": csd_d,
                        "unimodal_csd": unimodal_csd,
                        "morph_ok": morph_ok,
                        "phys_xi_ok": abs(xi) <= 0.40 + 1e-9,
                    })

    c0 = records
    c1 = [r for r in c0 if r["r_lfp"] >= 0.60]
    c2 = [r for r in c1 if r["unimodal_csd"]]
    c3 = [r for r in c2 if r["morph_ok"]]
    c4 = [r for r in c3 if r["phys_xi_ok"]]

    # Measure pairwise LFP-mimic pairs (r_LFP >= 0.95) that diverge in CSD (r_CSD < 0.75) inside C1 vs C2
    def _mimic_fraction(subset: list[dict[str, Any]]) -> dict[str, Any]:
        # Deduplicate spatial geometries (z_snk, l_ap, sw) at xi=0 for clean structural comparison
        geom = [r for r in subset if abs(r["xi"]) < 1e-9]
        n_pairs = 0
        n_lfp_mimic = 0
        n_csd_divergent = 0
        for i in range(len(geom)):
            for j in range(i + 1, len(geom)):
                n_pairs += 1
                if _pearson(geom[i]["p_lfp"], geom[j]["p_lfp"]) >= 0.95:
                    n_lfp_mimic += 1
                    if _pearson(geom[i]["csd_d"], geom[j]["csd_d"]) < 0.75:
                        n_csd_divergent += 1
        return {
            "n_geom_xi0": len(geom),
            "n_pairs": n_pairs,
            "n_lfp_mimic_pairs_r95": n_lfp_mimic,
            "n_csd_divergent_mimic_pairs_r75": n_csd_divergent,
        }

    def _stage_summary(name: str, subset: list[dict[str, Any]], total: int) -> dict[str, Any]:
        return {
            "stage": name,
            "count": len(subset),
            "fraction": float(len(subset) / total),
            "r_lfp_range": [min(r["r_lfp"] for r in subset), max(r["r_lfp"] for r in subset)] if subset else None,
            "z_snk_range_mm": [min(r["z_snk_mm"] for r in subset), max(r["z_snk_mm"] for r in subset)] if subset else None,
            "l_ap_range_mm": [min(r["l_ap_mm"] for r in subset), max(r["l_ap_mm"] for r in subset)] if subset else None,
            "split_widths_mm": sorted({r["split_half_width_mm"] for r in subset}),
        }

    # Include unified 11-area attainability vs plausibility summary
    het = analyze_lansa_heterogeneity_and_coherence()
    tiers = het["coherence_attainability_gamma_0p20"]["tier_counts_across_11_areas"]
    n_incoh = tiers["INCOHERENT_PASS"]
    n_phys = n_incoh + tiers["PHYS_COHERENCE_PASS"]
    n_math = n_phys + tiers["EXTREME_COHERENCE_ONLY"]
    n_unatt = tiers["UNATTAINABLE"]

    return {
        "zero_spiking_simulations": True,
        "total_kirchhoff_configs": len(c0),
        "stages": [
            _stage_summary("C0_all_kirchhoff", c0, len(c0)),
            _stage_summary("C1_lfp_match_only", c1, len(c0)),
            _stage_summary("C2_plus_unimodal_csd", c2, len(c0)),
            _stage_summary("C3_plus_morphology_prior", c3, len(c0)),
            _stage_summary("C4_plus_phys_coherence", c4, len(c0)),
        ],
        "mimic_elimination": {
            "in_C1_lfp_only": _mimic_fraction(c1),
            "in_C2_plus_unimodal_csd": _mimic_fraction(c2),
        },
        "eleven_area_math_vs_phys_summary": {
            "incoherent_pass": n_incoh,
            "phys_plausible_pass_xi_le_0p40": n_phys,
            "math_attainable_pass_xi_le_1p0": n_math,
            "unattainable": n_unatt,
            "one_dof_sink_only_pass": het["finite_sweep_1dof_area_adapted_sink"]["n_passing_060_area_adapted"],
            "eight_area_sst_pv_r": het["heterogeneity_regression_8_unambiguous_areas"]["measured_chen2023_SST_over_PV"]["pearson_r"],
            "eight_area_sst_pv_p": het["heterogeneity_regression_8_unambiguous_areas"]["measured_chen2023_SST_over_PV"]["pearson_p"],
        },
    }
