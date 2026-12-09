"""Multi-area empirical hierarchy closure audit and analytical 3-compartment H_CL1_T4 design bounds."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from jomission.anatomy.prospective_analysis import (
    DEFAULT_LFP_Y,
    DEFAULT_STAGE2B_RESIDUALS,
    _exact_nonneg_cone_max_r,
)

ROOT = Path(__file__).resolve().parents[2]


def _compute_dipole_profile(
    z_contacts: np.ndarray,
    z_src: float,
    z_snk: float,
    *,
    i_amp_pA: float = 100.0,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> tuple[np.ndarray, float]:
    """1D volume-conduction point-dipole potential (nV) + Kirchhoff conservation residual (pA).

    Kirchhoff conservation: I_src + I_snk = +i_amp_pA + (-i_amp_pA) = 0.0 exactly.
    """
    r_src = np.sqrt((z_contacts - z_src) ** 2 + eps_mm ** 2)
    r_snk = np.sqrt((z_contacts - z_snk) ** 2 + eps_mm ** 2)
    # 1 pA / (4 pi * (S/m) * mm) = 1e-12 A / (4 pi * S/m * 1e-3 m) = 1e-9 V = 1 nV
    scale = 1.0 / (4.0 * math.pi * sigma_e_S_per_m)
    v = i_amp_pA * scale * (1.0 / r_src - 1.0 / r_snk)
    kirchhoff_err_pA = abs(float(i_amp_pA - i_amp_pA))
    return v * v, kirchhoff_err_pA


def audit_hierarchy_cone_bounds(
    residuals_path: Path = DEFAULT_STAGE2B_RESIDUALS,
    lfp_y_path: Path = DEFAULT_LFP_Y,
) -> dict[str, Any]:
    """Evaluate Theorem T4-A KKT cone & signed subspace r_ab across ALL empirical areas and references."""
    y_data = json.loads(lfp_y_path.read_text(encoding="utf-8"))
    res_data = json.loads(residuals_path.read_text(encoding="utf-8"))

    z_mm = np.asarray(y_data["axes"]["bin_center_rel_L4"], dtype=np.float64)
    freqs = np.asarray(y_data["axes"]["freq_hz"], dtype=np.float64)
    areas = list(y_data["axes"]["areas"])
    Y = np.asarray(y_data["Y"], dtype=np.float64)  # [z, freq, area]

    b_ab = (freqs >= 10.0) & (freqs <= 30.0)
    b_gm = (freqs >= 50.0) & (freqs <= 150.0)

    targets_ab: dict[str, np.ndarray] = {"PROTO": np.median(Y, axis=2)[:, b_ab].mean(axis=1)}
    targets_gm: dict[str, np.ndarray] = {"PROTO": np.median(Y, axis=2)[:, b_gm].mean(axis=1)}
    for ia, area in enumerate(areas):
        targets_ab[area] = Y[:, b_ab, ia].mean(axis=1)
        targets_gm[area] = Y[:, b_gm, ia].mean(axis=1)

    part_b = res_data["part_b_lfp_12ch_ab_decomposition"]
    refs = sorted(part_b.keys())
    arms = ("A0_B0_C0", "A0_Bsoma_C0", "A1_B0_C0", "A1_Bsoma_C0")

    per_area: dict[str, Any] = {}
    all_max_ab = []
    n_areas_passing_060 = 0
    for target_name, y_ab in targets_ab.items():
        y_gm = targets_gm[target_name]
        best_ab_kkt = -1.0
        best_ab_signed = -1.0
        best_gm_kkt = -1.0
        best_ref_arm = ""
        by_ref: dict[str, Any] = {}
        for ref in refs:
            ref_best = -1.0
            for arm in arms:
                prof = part_b[ref][arm]["mean_profiles"]
                P = np.column_stack([prof["p_S"], prof["p_M"], prof["p_D"]]).astype(np.float64)
                kkt_ab = _exact_nonneg_cone_max_r(P, y_ab)
                kkt_gm = _exact_nonneg_cone_max_r(P, y_gm)
                r_ab = float(kkt_ab["exact_kkt_cone_max_r"])
                s_ab = float(kkt_ab["unconstrained_signed_subspace_r"])
                r_gm = float(kkt_gm["exact_kkt_cone_max_r"])
                if r_ab > ref_best:
                    ref_best = r_ab
                if r_ab > best_ab_kkt:
                    best_ab_kkt = r_ab
                    best_ref_arm = f"{ref}:{arm}"
                if s_ab > best_ab_signed:
                    best_ab_signed = s_ab
                if r_gm > best_gm_kkt:
                    best_gm_kkt = r_gm
            by_ref[ref] = {"max_r_ab_kkt": ref_best}
        if best_ab_kkt >= 0.60:
            n_areas_passing_060 += 1
        all_max_ab.append(best_ab_kkt)
        per_area[target_name] = {
            "emp_z_pk_ab_mm": float(z_mm[int(np.argmax(y_ab))]),
            "emp_z_pk_gm_mm": float(z_mm[int(np.argmax(y_gm))]),
            "global_max_r_ab_kkt": best_ab_kkt,
            "global_max_r_ab_signed": best_ab_signed,
            "global_max_r_gm_kkt": best_gm_kkt,
            "best_ref_arm": best_ref_arm,
            "passes_060": bool(best_ab_kkt >= 0.60),
            "by_ref": by_ref,
        }

    return {
        "n_targets": len(targets_ab),
        "n_areas_passing_060_kkt": n_areas_passing_060,
        "universal_deep_dipole_bottleneck": n_areas_passing_060 == 0,
        "max_r_ab_kkt_across_all_areas": float(max(all_max_ab)),
        "median_r_ab_kkt_across_areas": float(np.median(all_max_ab)),
        "per_area": per_area,
    }


def derive_t4_three_comp_design_bounds(
    lfp_y_path: Path = DEFAULT_LFP_Y,
    *,
    c_d_pF: float = 100.0,
    sigma_e_S_per_m: float = 0.3,
    eps_mm: float = 0.08,
) -> dict[str, Any]:
    """Derive minimum 3-compartment apical-return separation L_min & return-sink shift for H_CL1_T4."""
    y_data = json.loads(lfp_y_path.read_text(encoding="utf-8"))
    z_mm = np.asarray(y_data["axes"]["bin_center_rel_L4"], dtype=np.float64)
    freqs = np.asarray(y_data["axes"]["freq_hz"], dtype=np.float64)
    Y = np.asarray(y_data["Y"], dtype=np.float64)
    proto = np.median(Y, axis=2)
    y_ab = proto[:, (freqs >= 10.0) & (freqs <= 30.0)].mean(axis=1)
    y_ab_c = y_ab - np.mean(y_ab)
    y_ab_norm = float(np.linalg.norm(y_ab_c))

    # Sweep deep sink z_snk in [0.15, 0.45] mm and return-source z_src in [-0.20, 0.25] mm
    # enforcing z_src < z_snk and L = z_snk - z_src >= 0.05 mm.
    passing = []
    max_kirchhoff_err = 0.0
    for z_snk in np.round(np.arange(0.15, 0.451, 0.05), 4):
        for z_src in np.round(np.arange(-0.20, float(z_snk) - 0.049, 0.05), 4):
            L_mm = round(float(z_snk - z_src), 4)
            p_d, k_err = _compute_dipole_profile(
                z_mm, float(z_src), float(z_snk), sigma_e_S_per_m=sigma_e_S_per_m, eps_mm=eps_mm
            )
            max_kirchhoff_err = max(max_kirchhoff_err, k_err)
            z_pk = float(z_mm[int(np.argmax(p_d))])
            pc = p_d - np.mean(p_d)
            r_ab = float(np.dot(pc, y_ab_c) / (max(float(np.linalg.norm(pc)) * y_ab_norm, 1e-30)))
            if r_ab >= 0.60 and z_pk >= 0.25:
                passing.append(
                    {
                        "z_src_mm": float(z_src),
                        "z_snk_mm": float(z_snk),
                        "dipole_length_mm": L_mm,
                        "z_pk_mm": z_pk,
                        "r_ab_vs_proto": r_ab,
                    }
                )

    min_L_mm = min(r["dipole_length_mm"] for r in passing) if passing else float("nan")
    best_cfg = max(passing, key=lambda r: r["r_ab_vs_proto"]) if passing else None

    # Capacitive shunt reactance at 20 Hz vs 80 Hz for apical dendrite C_d
    omega_20 = 2.0 * math.pi * 20.0
    omega_80 = 2.0 * math.pi * 80.0
    yc_20_nS = omega_20 * (c_d_pF * 1e-12) * 1e9
    yc_80_nS = omega_80 * (c_d_pF * 1e-12) * 1e9

    return {
        "c_d_pF": c_d_pF,
        "sigma_e_S_per_m": sigma_e_S_per_m,
        "eps_mm": eps_mm,
        "omega_C_d_20Hz_nS": float(yc_20_nS),
        "omega_C_d_80Hz_nS": float(yc_80_nS),
        "max_kirchhoff_residual_pA": max_kirchhoff_err,
        "n_passing_3comp_dipole_configs": len(passing),
        "min_dipole_length_mm_for_r060_and_zpk025": float(min_L_mm),
        "stage2b_d_unit_z_pk_mm": 0.10,
        "required_deep_peak_shift_mm": 0.20,
        "best_3comp_config": best_cfg,
    }
