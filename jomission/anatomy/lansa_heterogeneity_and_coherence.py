"""LANSA coherence attainability, cross-area heterogeneity decomposition, and Kirchhoff non-uniqueness."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import pearsonr, spearmanr

from jomission.anatomy.lansa_t4_analytical import (
    distributed_return_dipole_potential,
    exact_coherence_envelope,
    two_point_dipole_potential,
)
from jomission.anatomy.prospective_analysis import DEFAULT_LFP_Y

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TENSOR = ROOT / "results/anatomy/macaque_population_tensor.json"


def _required_coherence_for_target(
    v_s: np.ndarray,
    v_d: np.ndarray,
    y: np.ndarray,
    gamma: float,
    r_target: float = 0.60,
) -> dict[str, Any]:
    """Exact minimum |xi| in [0, 1] required for Pearson r(a + xi*b, y) >= r_target."""
    env = exact_coherence_envelope(v_s, v_d, y, gamma)
    if env["r_incoherent"] >= r_target:
        return {"xi_req_abs": 0.0, "xi_req_signed": 0.0, "tier": "INCOHERENT_PASS", **env}
    if env["r_max"] < r_target:
        return {"xi_req_abs": None, "xi_req_signed": None, "tier": "UNATTAINABLE", **env}

    a = float(gamma) * (v_s ** 2) + (v_d ** 2)
    b = 2.0 * math.sqrt(max(float(gamma), 0.0)) * v_s * v_d
    yc = y - np.mean(y)
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    yn2 = float(np.dot(yc, yc))
    aa = float(np.dot(ac, ac))
    ab = float(np.dot(ac, bc))
    bb = float(np.dot(bc, bc))
    ay = float(np.dot(ac, yc))
    by = float(np.dot(bc, yc))
    t2 = (r_target ** 2) * yn2

    # Solve (ay + xi*by)^2 = t2*(aa + 2*xi*ab + xi^2*bb) with ay + xi*by >= 0
    A = by * by - t2 * bb
    B = 2.0 * (ay * by - t2 * ab)
    C = ay * ay - t2 * aa
    roots: list[float] = []
    if abs(A) < 1e-24:
        if abs(B) > 1e-24:
            roots.append(-C / B)
    else:
        disc = B * B - 4.0 * A * C
        if disc >= 0.0:
            sq = math.sqrt(disc)
            roots.extend([(-B - sq) / (2.0 * A), (-B + sq) / (2.0 * A)])
    # Also check boundary [-1, 1]
    valid = []
    for xr in roots + [-1.0, 1.0]:
        if -1.0 - 1e-12 <= xr <= 1.0 + 1e-12:
            xc = min(1.0, max(-1.0, xr))
            num = ay + xc * by
            den = math.sqrt(max(aa + 2.0 * xc * ab + xc * xc * bb, 1e-30) * max(yn2, 1e-30))
            if num / den >= r_target - 1e-9:
                valid.append(xc)
    if not valid:
        return {"xi_req_abs": None, "xi_req_signed": None, "tier": "UNATTAINABLE", **env}
    best_xi = min(valid, key=abs)
    abs_xi = abs(best_xi)
    tier = "PHYS_COHERENCE_PASS" if abs_xi <= 0.40 else "EXTREME_COHERENCE_ONLY"
    return {"xi_req_abs": float(abs_xi), "xi_req_signed": float(best_xi), "tier": tier, **env}


def prove_kirchhoff_non_uniqueness(
    z_mm: np.ndarray,
    *,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> dict[str, Any]:
    """Construct two Kirchhoff-exact (0 pA) current distributions with matched LFP but divergent CSD."""
    # Profile A: monopolar deep sink at +0.30 mm balanced by distributed return [-0.05, 0.25] mm
    v_a, k_a = distributed_return_dipole_potential(
        z_mm, 0.30, -0.05, 0.25, i_amp_pA=100.0, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
    )
    # Profile B: split deep sink (-50 pA at 0.24, -50 pA at 0.36) balanced by distributed return [-0.05, 0.25] mm
    # Total charge sum = -50 - 50 + 100 = 0.0 pA exactly!
    v1, k1 = distributed_return_dipole_potential(z_mm, 0.24, -0.05, 0.25, i_amp_pA=50.0, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)
    v2, k2 = distributed_return_dipole_potential(z_mm, 0.36, -0.05, 0.25, i_amp_pA=50.0, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)
    v_b = v1 + v2
    k_b = k1 + k2

    # Far-field LFP power correlation vs 1D discrete second-difference CSD correlation
    p_a, p_b = v_a ** 2, v_b ** 2
    r_lfp_pot = float(pearsonr(v_a, v_b)[0])
    r_lfp_pow = float(pearsonr(p_a, p_b)[0])
    csd_a = -np.diff(v_a, n=2)
    csd_b = -np.diff(v_b, n=2)
    r_csd = float(pearsonr(csd_a, csd_b)[0])

    return {
        "kirchhoff_residual_A_pA": k_a,
        "kirchhoff_residual_B_pA": k_b,
        "lfp_potential_corr": r_lfp_pot,
        "lfp_power_corr": r_lfp_pow,
        "csd_second_diff_corr": r_csd,
        "non_uniqueness_gap": float(r_lfp_pow - r_csd),
        "z_mm": [float(x) for x in z_mm],
        "v_A_nV": [float(x) for x in v_a],
        "v_B_nV": [float(x) for x in v_b],
        "csd_A": [float(x) for x in csd_a],
        "csd_B": [float(x) for x in csd_b],
    }


def analyze_lansa_heterogeneity_and_coherence(
    lfp_y_path: Path = DEFAULT_LFP_Y,
    tensor_path: Path = DEFAULT_TENSOR,
    *,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> dict[str, Any]:
    """Quantify physiological coherence attainability, cross-area heterogeneity, and Kirchhoff non-uniqueness."""
    y_data = json.loads(lfp_y_path.read_text(encoding="utf-8"))
    tensor = json.loads(tensor_path.read_text(encoding="utf-8"))

    z_mm = np.asarray(y_data["axes"]["bin_center_rel_L4"], dtype=np.float64)
    freqs = np.asarray(y_data["axes"]["freq_hz"], dtype=np.float64)
    areas = list(y_data["axes"]["areas"])
    Y = np.asarray(y_data["Y"], dtype=np.float64)
    b_ab = (freqs >= 10.0) & (freqs <= 30.0)
    area_ab = {area: Y[:, b_ab, ia].mean(axis=1) for ia, area in enumerate(areas)}
    y_proto = np.median(Y, axis=2)[:, b_ab].mean(axis=1)

    v_s, _ = two_point_dipole_potential(z_mm, -0.45, -0.25, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)
    v_d_fixed, _ = distributed_return_dipole_potential(
        z_mm, 0.30, -0.05, 0.25, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
    )

    # 1. EXACT_MATHEMATICAL_BOUND: Required coherence across all 11 areas + PROTO for gamma_S/D = 0.20
    attainability_gamma_020: dict[str, Any] = {}
    tier_counts = {"INCOHERENT_PASS": 0, "PHYS_COHERENCE_PASS": 0, "EXTREME_COHERENCE_ONLY": 0, "UNATTAINABLE": 0}
    for area in areas:
        rec = _required_coherence_for_target(v_s, v_d_fixed, area_ab[area], 0.20, r_target=0.60)
        tier_counts[rec["tier"]] += 1
        attainability_gamma_020[area] = rec
    proto_att = _required_coherence_for_target(v_s, v_d_fixed, y_proto, 0.20, r_target=0.60)

    # 2. Cross-Area Heterogeneity Decomposition (8 unambiguous Chen 2023 <-> LANSA areas; 7A quarantined per OPEN-84)
    area_map = {
        "V1": "V1",
        "V4": "V4",
        "MT": "MT",
        "MST": "MST",
        "TEO": "TEO",
        "LIP": "LIPd",
        "8A": "8Ad",
        "PFC": "46d",
    }
    r_incoh_8, depth_mismatch_8, e_frac_8, sst_pv_8 = [], [], [], []
    for l_area, c_area in area_map.items():
        y_a = area_ab[l_area]
        z_pk = float(z_mm[int(np.argmax(y_a))])
        r_incoh_8.append(attainability_gamma_020[l_area]["r_incoherent"])
        depth_mismatch_8.append(abs(z_pk - 0.30))
        comp = tensor["areas"][c_area]["mmc5_area_neuronal_composition"]
        e_frac_8.append(float(comp["E"]))
        sst_pv_8.append(float(comp["SST"] / comp["PV"]))

    def _assoc(x: list[float], y: list[float]) -> dict[str, float]:
        pr, pp = pearsonr(x, y)
        sr, sp = spearmanr(x, y)
        return {"pearson_r": float(pr), "pearson_p": float(pp), "r2": float(pr * pr), "spearman_rho": float(sr), "spearman_p": float(sp)}

    # 3. FINITE_PARAMETER_SWEEP: 1-DOF area-adapted infragranular sink depth z_snk in [0.05, 0.45] mm
    adapted_pass = 0
    per_area_adapted = {}
    for area in areas:
        best_r = -1.0
        best_z = 0.30
        for z_snk in np.round(np.arange(0.05, 0.451, 0.05), 4):
            vd, _ = distributed_return_dipole_potential(
                z_mm, float(z_snk), float(z_snk) - 0.35, float(z_snk) - 0.05, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
            )
            env = exact_coherence_envelope(v_s, vd, area_ab[area], 0.20)
            if env["r_incoherent"] > best_r:
                best_r = env["r_incoherent"]
                best_z = float(z_snk)
        if best_r >= 0.60:
            adapted_pass += 1
        per_area_adapted[area] = {"best_z_snk_mm": best_z, "r_incoherent_adapted": best_r, "passes_060": bool(best_r >= 0.60)}

    # 4. Kirchhoff Non-Uniqueness
    non_uniq = prove_kirchhoff_non_uniqueness(z_mm, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)

    return {
        "schema": "jomission.anatomy.lansa_heterogeneity_and_coherence.v1",
        "zero_spiking_simulations": True,
        "quarantined_areas_excluded_from_anatomy_regression": ["7A"],
        "coherence_attainability_gamma_0p20": {
            "proto": proto_att,
            "tier_counts_across_11_areas": tier_counts,
            "per_area": attainability_gamma_020,
        },
        "heterogeneity_regression_8_unambiguous_areas": {
            "areas": list(area_map.keys()),
            "unconstrained_peak_depth_mismatch": _assoc(depth_mismatch_8, r_incoh_8),
            "measured_chen2023_E_fraction": _assoc(e_frac_8, r_incoh_8),
            "measured_chen2023_SST_over_PV": _assoc(sst_pv_8, r_incoh_8),
        },
        "finite_sweep_1dof_area_adapted_sink": {
            "n_passing_060_fixed_z030": tier_counts["INCOHERENT_PASS"],
            "n_passing_060_area_adapted": adapted_pass,
            "n_total": len(areas),
            "per_area": per_area_adapted,
        },
        "kirchhoff_non_uniqueness": non_uniq,
        "minimal_H_CL1_T4_spec": {
            "extension": "3-compartment AdEx (soma + proximal/basal + distal apical trunk, L_ap=0.30 mm, area-adapted z_snk)",
            "execution_hold": "HELD (Paper 2; zero spiking sims executed here)",
            "falsifiers": [
                (
                    "F-T4-1: Given 1-DOF sink-depth adaptation alone leaves incoherent recovery unchanged at 4/11, "
                    "joint 3-compartment apical-trunk return geometry + area-adapted sink/morphology + "
                    "physiological coherence (|xi| <= 0.40) and/or area-specific gamma_S/D adaptation raises "
                    "recovery above 4/11 toward >= 8/11 areas."
                ),
                "F-T4-2: Physiological coherence |xi| <= 0.40 suffices where incoherent profile falls just short of 0.60.",
                "F-T4-3: Measured 1D CSD second derivative separates monopolar distributed return from tripolar LFP mimics.",
            ],
        },
    }
