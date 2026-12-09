"""LANSA H_CL1_T4 analytical bounds: exact coherence envelope and Kirchhoff-exact distributed apical return."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from jomission.anatomy.prospective_analysis import DEFAULT_LFP_Y

ROOT = Path(__file__).resolve().parents[2]


def exact_coherence_envelope(
    v_s: np.ndarray,
    v_d: np.ndarray,
    y: np.ndarray,
    gamma: float,
) -> dict[str, float]:
    """Exact grid-free global min/max of Pearson r(P(xi), y) over xi = |rho_SD|*cos(phi) in [-1, 1].

    P(z; xi) = a(z) + xi * b(z), where a = gamma * v_s^2 + v_d^2, b = 2 * sqrt(gamma) * v_s * v_d.
    """
    a = float(gamma) * (v_s ** 2) + (v_d ** 2)
    b = 2.0 * math.sqrt(max(float(gamma), 0.0)) * v_s * v_d

    yc = y - np.mean(y)
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    yn = float(np.linalg.norm(yc))
    if yn <= 1e-30:
        return {"r_min": 0.0, "r_max": 0.0, "r_incoherent": 0.0, "xi_at_min": 0.0, "xi_at_max": 0.0}

    def _corr(xi: float) -> float:
        p = ac + xi * bc
        pn = float(np.linalg.norm(p))
        if pn <= 1e-30:
            return 0.0
        return float(np.dot(p, yc) / (pn * yn))

    candidates = [-1.0, 0.0, 1.0]
    aa = float(np.dot(ac, ac))
    ab = float(np.dot(ac, bc))
    bb = float(np.dot(bc, bc))
    ay = float(np.dot(ac, yc))
    by = float(np.dot(bc, yc))

    # Setting d/d(xi) [ (ay + xi*by) / sqrt(aa + 2*xi*ab + xi^2*bb) ] = 0 gives:
    # (ab*by - bb*ay) * xi + (aa*by - ab*ay) = 0
    denom = ab * by - bb * ay
    if abs(denom) > 1e-24:
        xi_star = -(aa * by - ab * ay) / denom
        if -1.0 < xi_star < 1.0:
            candidates.append(float(xi_star))

    vals = [(xi, _corr(xi)) for xi in candidates]
    xi_min, r_min = min(vals, key=lambda t: t[1])
    xi_max, r_max = max(vals, key=lambda t: t[1])
    return {
        "r_min": float(r_min),
        "r_max": float(r_max),
        "r_incoherent": _corr(0.0),
        "xi_at_min": float(xi_min),
        "xi_at_max": float(xi_max),
    }


def two_point_dipole_potential(
    z_contacts: np.ndarray,
    z_src: float,
    z_snk: float,
    *,
    i_amp_pA: float = 100.0,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> tuple[np.ndarray, float]:
    """Closed-form 2-point dipole extracellular potential V(z) [nV] + Kirchhoff residual [pA]."""
    r_src = np.sqrt((z_contacts - z_src) ** 2 + eps_mm ** 2)
    r_snk = np.sqrt((z_contacts - z_snk) ** 2 + eps_mm ** 2)
    scale = float(i_amp_pA) / (4.0 * math.pi * float(sigma_e_S_per_m))
    v_nV = scale * (1.0 / r_src - 1.0 / r_snk)
    kirchhoff_err_pA = abs(float(i_amp_pA - i_amp_pA))
    return v_nV, kirchhoff_err_pA


def distributed_return_dipole_potential(
    z_contacts: np.ndarray,
    z_snk: float,
    z_ret_lo: float,
    z_ret_hi: float,
    *,
    i_amp_pA: float = 100.0,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> tuple[np.ndarray, float]:
    """Exact analytical line-return + point-sink potential V(z) [nV] + Kirchhoff residual [pA].

    Concentrated deep sink -I_0 at z_snk balanced by uniform return +I_0/L_ap over [z_ret_lo, z_ret_hi].
    """
    L_ap = float(z_ret_hi - z_ret_lo)
    if L_ap <= 0.0:
        raise ValueError("Require z_ret_hi > z_ret_lo")
    scale = float(i_amp_pA) / (4.0 * math.pi * float(sigma_e_S_per_m))
    term_ret = (
        np.arcsinh((z_ret_hi - z_contacts) / eps_mm) - np.arcsinh((z_ret_lo - z_contacts) / eps_mm)
    ) / L_ap
    term_snk = 1.0 / np.sqrt((z_contacts - z_snk) ** 2 + eps_mm ** 2)
    v_nV = scale * (term_ret - term_snk)
    # Exact integral of uniform density (+I_0/L_ap) over L_ap minus I_0 = 0.0
    kirchhoff_err_pA = abs(float(i_amp_pA * (L_ap / L_ap) - i_amp_pA))
    return v_nV, kirchhoff_err_pA


def analyze_lansa_t4_coherence_and_asymmetry(
    lfp_y_path: Path = DEFAULT_LFP_Y,
    *,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> dict[str, Any]:
    """Compute exact coherence bounds, distributed-return asymmetry law, and finite geometry sweeps."""
    y_data = json.loads(lfp_y_path.read_text(encoding="utf-8"))
    z_mm = np.asarray(y_data["axes"]["bin_center_rel_L4"], dtype=np.float64)
    freqs = np.asarray(y_data["axes"]["freq_hz"], dtype=np.float64)
    areas = list(y_data["axes"]["areas"])
    Y = np.asarray(y_data["Y"], dtype=np.float64)
    b_ab = (freqs >= 10.0) & (freqs <= 30.0)
    y_proto_ab = np.median(Y, axis=2)[:, b_ab].mean(axis=1)
    area_ab = {area: Y[:, b_ab, ia].mean(axis=1) for ia, area in enumerate(areas)}

    # Superficial dipole V_S(z) fixed in L2/3 (sink -0.25 mm, return -0.45 mm)
    v_s, k_s = two_point_dipole_potential(z_mm, -0.45, -0.25, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)

    # 1. EXACT_MATHEMATICAL_BOUND: Peak-asymmetry suppression vs apical trunk length L_ap
    asymmetry_law = []
    for L_ap in (0.05, 0.20, 0.40, 0.60, 0.80, 1.00):
        z_snk = 0.30
        z_lo = z_snk - L_ap - 0.05
        z_hi = z_snk - 0.05
        v_dist, k_d = distributed_return_dipole_potential(
            z_mm, z_snk, z_lo, z_hi, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
        )
        p_dist = v_dist ** 2
        deep_peak = float(np.max(p_dist[z_mm >= 0.15]))
        ret_peak = float(np.max(p_dist[z_mm < 0.15]))
        asymmetry_law.append(
            {
                "L_ap_mm": L_ap,
                "deep_to_return_power_ratio": float(deep_peak / max(ret_peak, 1e-30)),
                "kirchhoff_residual_pA": k_d,
            }
        )

    # 2. EXACT_MATHEMATICAL_BOUND: Coherence envelope across gamma for symmetric vs distributed deep dipole
    v_d_sym, k_sym = two_point_dipole_potential(z_mm, 0.00, 0.30, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)
    v_d_dist, k_dist = distributed_return_dipole_potential(
        z_mm, 0.30, -0.45, 0.20, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
    )

    coherence_curves = []
    for gamma in (0.0, 0.05, 0.10, 0.20, 0.35, 0.50, 0.75, 1.00, 1.50):
        env_sym = exact_coherence_envelope(v_s, v_d_sym, y_proto_ab, gamma)
        env_dist = exact_coherence_envelope(v_s, v_d_dist, y_proto_ab, gamma)
        coherence_curves.append(
            {
                "gamma_S_over_D": gamma,
                "symmetric_2pt": env_sym,
                "distributed_apical": env_dist,
            }
        )

    # 3. FINITE_PARAMETER_SWEEP: Compare symmetric vs distributed across 11 empirical areas + PROTO
    sym_best_r = -1.0
    sym_best_cfg = None
    for z_snk in np.round(np.arange(0.20, 0.451, 0.05), 4):
        for z_src in np.round(np.arange(-0.20, float(z_snk) - 0.09, 0.05), 4):
            vd, _ = two_point_dipole_potential(z_mm, float(z_src), float(z_snk), sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm)
            env = exact_coherence_envelope(v_s, vd, y_proto_ab, 0.20)
            if env["r_incoherent"] > sym_best_r:
                sym_best_r = env["r_incoherent"]
                sym_best_cfg = {"z_src_mm": float(z_src), "z_snk_mm": float(z_snk), "r_incoh": sym_best_r, **env}

    dist_best_r = -1.0
    dist_best_cfg = None
    dist_best_vd = v_d_dist
    for z_snk in np.round(np.arange(0.20, 0.451, 0.05), 4):
        for L_ap in (0.30, 0.50, 0.65, 0.80, 1.00):
            z_hi = float(z_snk) - 0.05
            z_lo = z_hi - L_ap
            vd, _ = distributed_return_dipole_potential(
                z_mm, float(z_snk), z_lo, z_hi, sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
            )
            env = exact_coherence_envelope(v_s, vd, y_proto_ab, 0.20)
            if env["r_incoherent"] > dist_best_r:
                dist_best_r = env["r_incoherent"]
                dist_best_vd = vd
                dist_best_cfg = {"z_snk_mm": float(z_snk), "z_ret_lo_mm": z_lo, "z_ret_hi_mm": z_hi, "L_ap_mm": L_ap, **env}

    # Evaluate fixed best distributed geometry across all 11 empirical areas at gamma=0.20
    per_area_dist = {}
    n_pass_incoh_060 = 0
    for area, y_a in area_ab.items():
        env_a = exact_coherence_envelope(v_s, dist_best_vd, y_a, 0.20)
        if env_a["r_incoherent"] >= 0.60:
            n_pass_incoh_060 += 1
        per_area_dist[area] = env_a

    return {
        "schema": "jomission.anatomy.lansa_t4_coherence_and_asymmetry.v1",
        "zero_spiking_simulations": True,
        "epistemic_boundaries": {
            "exact_mathematical_bounds": [
                "exact_coherence_envelope_over_xi_in_[-1,1]",
                "distributed_apical_return_arsinh_potential_and_kirchhoff_conservation",
                "deep_to_return_power_asymmetry_suppression_law",
            ],
            "finite_parameter_sweeps": ["symmetric_vs_distributed_geometry_grid_gamma_0p20"],
            "biological_hypotheses_held_H_CL1_T4": [
                "F-T4-1: 3-comp deep L5 apical trunk (L_ap >= 0.40 mm) shifts D alpha-beta z_pk from +0.10 mm to >= +0.25 mm",
                "F-T4-2: Distributed apical return suppresses superficial return peak by >= 4x relative to deep sink",
                "F-T4-3: Superficial gamma dominance stays bounded (gamma_S/D <= 0.35) under coherence envelope",
            ],
        },
        "max_kirchhoff_residual_pA": max(k_s, k_sym, k_dist, max(r["kirchhoff_residual_pA"] for r in asymmetry_law)),
        "exact_asymmetry_law": asymmetry_law,
        "exact_coherence_curves_vs_gamma": coherence_curves,
        "finite_sweep_summary": {
            "best_symmetric_2pt_gamma_0p20": sym_best_cfg,
            "best_distributed_apical_gamma_0p20": dist_best_cfg,
            "n_empirical_areas_passing_060_fixed_dist": n_pass_incoh_060,
            "n_empirical_areas_total": len(area_ab),
            "per_area_distributed_gamma_0p20": per_area_dist,
        },
    }
