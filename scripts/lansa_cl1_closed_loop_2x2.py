#!/usr/bin/env python3
"""CL1: Minimal Closed-Loop 2x2 Factorial Harness (Drive Balance x Dendritic Targeting).

Zero spiking simulations executed on import; provides prospectively qualified:
  - Seed-paired 2x2 interaction contrast I_Q = Q_11 - Q_10 - Q_01 + Q_00
  - Realized synaptic charge vs fixed-voltage proxy (detecting driving-force shifts)
  - Population spike spectra (10-30 Hz, 50-150 Hz) per (module, cell type)
  - Disjoint discovery (s1..5) / confirmation (s6..10) seed-split guard
  - Tier 1 (JaxFNE 0.5.8 AdEx) drive-balance layout builder preserving integrated conductance
"""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
if str(JAXFNE_REPO) not in sys.path:
    sys.path.insert(0, str(JAXFNE_REPO))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from jomission.laminar import caminos_stack as cs  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402

DISCOVERY_SEEDS = (1, 2, 3, 4, 5)
CONFIRMATION_SEEDS = (6, 7, 8, 9, 10)

CL1_DRIVE_LAYOUTS = {
    "D0_canonical": "e2_3unit_n4000_dens_k1_kd1_sst15",
    "D1_deep_som_balance": "e2_3unit_n4000_dens_k1_kd1_sst15_isomSm20_isomD20",
}

CL1_FIXED_REFERENCES = ("unipolar_inf", "ref_guide_tube_200um")
CL1_TARGETING_ARMS = ("distal_apical", "basal")


def verify_discovery_confirmation_split(
    discovery_seeds: tuple[int, ...] = DISCOVERY_SEEDS,
    confirmation_seeds: tuple[int, ...] = CONFIRMATION_SEEDS,
) -> None:
    """Fail-closed guard ensuring discovery and confirmation seed sets are non-empty and disjoint."""
    s_disc = set(int(s) for s in discovery_seeds)
    s_conf = set(int(s) for s in confirmation_seeds)
    if not s_disc or not s_conf:
        raise ValueError("Discovery and confirmation seed sets must both be non-empty")
    overlap = s_disc & s_conf
    if overlap:
        raise ValueError(f"Discovery and confirmation seeds overlap: {sorted(overlap)}")


def _paired_contrast_stats(diffs: np.ndarray) -> dict:
    """Return paired mean, SD, 95% t-CI, two-sided p_t, and exact sign-flip p_perm_exact."""
    d = np.asarray(diffs, dtype=np.float64)
    n = int(d.size)
    if n < 2:
        raise ValueError(f"Need n >= 2 paired seeds, got {n}")
    mean = float(np.mean(d))
    sd = float(np.std(d, ddof=1))
    if sd == 0.0:
        ci95 = [mean, mean]
        p_t = 1.0 if mean == 0.0 else 0.0
    else:
        se = sd / np.sqrt(float(n))
        t_crit = float(stats.t.ppf(0.975, df=n - 1))
        ci95 = [mean - t_crit * se, mean + t_crit * se]
        p_t = float(stats.ttest_1samp(d, 0.0).pvalue)

    obs = abs(mean)
    if obs == 0.0:
        p_perm = 1.0
    else:
        signs = np.array(list(itertools.product((-1.0, 1.0), repeat=n)), dtype=np.float64)
        perm_means = np.abs((signs @ d) / float(n))
        p_perm = float(np.mean(perm_means >= obs - 1e-15))
    return {
        "n": n,
        "mean": mean,
        "sd": sd,
        "ci95_t": ci95,
        "p_t": p_t,
        "p_perm_exact": p_perm,
    }


def compute_interaction_contrast(
    q00: np.ndarray,
    q10: np.ndarray,
    q01: np.ndarray,
    q11: np.ndarray,
) -> dict:
    """Compute seed-paired 2x2 interaction I_Q = Q_11 - Q_10 - Q_01 + Q_00 and main effects."""
    a00 = np.asarray(q00, dtype=np.float64)
    a10 = np.asarray(q10, dtype=np.float64)
    a01 = np.asarray(q01, dtype=np.float64)
    a11 = np.asarray(q11, dtype=np.float64)
    if not (a00.shape == a10.shape == a01.shape == a11.shape) or a00.ndim != 1:
        raise ValueError("All 2x2 arm arrays must be 1D with identical seed length")

    inter = a11 - a10 - a01 + a00
    drive_main = 0.5 * ((a10 - a00) + (a11 - a01))
    target_main = 0.5 * ((a01 - a00) + (a11 - a10))
    return {
        "interaction_I": _paired_contrast_stats(inter),
        "drive_main": _paired_contrast_stats(drive_main),
        "target_main": _paired_contrast_stats(target_main),
        "cell_means": {
            "Q00": float(np.mean(a00)),
            "Q10": float(np.mean(a10)),
            "Q01": float(np.mean(a01)),
            "Q11": float(np.mean(a11)),
        },
    }


def compute_realized_synaptic_charge(
    g_nS: np.ndarray,
    v_e_mean_mV: np.ndarray,
    rev_mV: np.ndarray,
    dt_ms: float,
    v_ref_mV: float = -65.0,
) -> dict:
    """Compare realized synaptic charge Q_real = sum g*(E_r - V(t))*dt vs fixed-V_ref proxy."""
    g = np.asarray(g_nS, dtype=np.float64)
    v = np.asarray(v_e_mean_mV, dtype=np.float64)
    rev = np.asarray(rev_mV, dtype=np.float64)
    if g.ndim != 2 or v.ndim != 2 or g.shape[0] != v.shape[0] or g.shape[1] != rev.size:
        raise ValueError(f"Shape mismatch: g={g.shape}, v={v.shape}, rev={rev.shape}")
    if v.shape[1] == 1:
        v = np.broadcast_to(v, g.shape)
    elif v.shape[1] != g.shape[1]:
        raise ValueError(f"v_e_mean_mV columns ({v.shape[1]}) must be 1 or match g ({g.shape[1]})")

    # 1 nS * 1 mV * 1 ms = 1e-15 C = 1e-3 pC
    q_real = np.sum(g * (rev[None, :] - v), axis=0) * float(dt_ms) * 1e-3
    q_ref = np.sum(g * (rev[None, :] - float(v_ref_mV)), axis=0) * float(dt_ms) * 1e-3
    rel_diff = np.where(np.abs(q_ref) > 0.0, (q_real - q_ref) / q_ref, 0.0)
    return {
        "q_real_pC": q_real.tolist(),
        "q_ref_pC": q_ref.tolist(),
        "rel_discrepancy": rel_diff.tolist(),
        "mean_v_mV": np.mean(v, axis=0).tolist(),
    }


def compute_population_spike_spectra(counts_1ms: np.ndarray) -> dict:
    """Compute DPSS multitaper 10-30 Hz and 50-150 Hz band power per population column."""
    arr = np.asarray(counts_1ms, dtype=np.float64)
    if arr.ndim != 2:
        raise ValueError(f"Expected 2D [T_ms, n_pops] array, got {arr.shape}")
    freqs, F = rws.dpss_rfft(arr)
    f_150 = freqs[1:151]
    P_150 = (np.abs(F[:, :, 1:151]) ** 2).mean(axis=0).mean(axis=0)  # [150, n_pops]
    b_ab = (f_150 >= 10.0) & (f_150 <= 30.0)
    b_gm = (f_150 >= 50.0) & (f_150 <= 150.0)
    return {
        "ab_power": P_150[b_ab].mean(axis=0).tolist(),
        "gm_power": P_150[b_gm].mean(axis=0).tolist(),
    }


def build_cl1_tier1_drive_layout(arm: str) -> str:
    """Return canonical D0 or physiologically balanced D1 Caminos stack layout name."""
    if arm not in CL1_DRIVE_LAYOUTS:
        raise ValueError(f"Unknown CL1 drive arm {arm!r}; expected one of {tuple(CL1_DRIVE_LAYOUTS)}")
    return CL1_DRIVE_LAYOUTS[arm]


def inspect_cl1_tier1_config(arm: str, seed: int = 1) -> dict:
    """Construct configuration metadata only (no simulation) to verify conserved weights/taus."""
    lay = build_cl1_tier1_drive_layout(arm)
    sizes, rho, p_inter, depth = cs.layout(lay)
    mods = cs.variant(lay)[1]
    tau_sst = cs.sst_taus(lay, sizes)
    p_local = cs.local_p(lay, sizes)
    tdrive = cs.drive_entries(lay, sizes)
    cfg = cs.build_config(
        seed,
        sizes,
        p_inter=p_inter,
        p_local=p_local,
        tau_sst_e_ms=tau_sst,
        k_scale=mods.get("k", 1.0),
        triple_drive=tdrive,
    )
    return {
        "layout": lay,
        "sizes": sizes,
        "tau_sst": tau_sst,
        "triple_drive": tdrive,
        "n_rules": len(cfg.connections_list) if hasattr(cfg, "connections_list") else None,
        "cfg": cfg,
    }


def classify_cl1_tier1_outcome(
    split_results: dict[str, dict],
    *,
    stop_triggered: bool = False,
    r_thresh: float = 0.60,
    p_thresh: float = 0.0625,
) -> dict:
    """Deterministic classification per SEAL_CL1_CLOSED_LOOP_2X2_2026-12-07.md Section 3."""
    if stop_triggered:
        return {"classification": "CL1_STOP_STATE_TRIGGERED", "recovery_cells": [], "replicated_interactions": []}

    disc = split_results["discovery"]
    conf = split_results["confirmation"]

    recovery_cells = []
    replicated_interactions = []
    for cur_mode in ("I_real", "I_ref"):
        for ref_name in CL1_FIXED_REFERENCES:
            dc = disc["field_primary_D_SST"][cur_mode][ref_name]
            cc = conf["field_primary_D_SST"][cur_mode][ref_name]
            for cell_key in ("Q00", "Q10", "Q01", "Q11"):
                d_rab = dc["r_ab"]["cell_means"][cell_key]
                d_rgm = dc["r_gm"]["cell_means"][cell_key]
                c_rab = cc["r_ab"]["cell_means"][cell_key]
                c_rgm = cc["r_gm"]["cell_means"][cell_key]
                if d_rab >= r_thresh and d_rgm >= r_thresh and c_rab >= r_thresh and c_rgm >= r_thresh:
                    recovery_cells.append(f"{cur_mode}:{ref_name}:{cell_key}")

            for obs in ("r_ab", "r_gm", "mid_gamma"):
                di = dc[obs]["interaction_I"]
                ci = cc[obs]["interaction_I"]
                same_sign = (di["mean"] * ci["mean"]) > 0.0
                if same_sign and di["p_perm_exact"] <= p_thresh and ci["p_perm_exact"] <= p_thresh:
                    replicated_interactions.append(
                        {
                            "current_mode": cur_mode,
                            "reference": ref_name,
                            "observable": obs,
                            "discovery_I": di["mean"],
                            "confirmation_I": ci["mean"],
                            "discovery_p_perm": di["p_perm_exact"],
                            "confirmation_p_perm": ci["p_perm_exact"],
                        }
                    )

            d_pdps = disc["currents_primary_D_SST"][cur_mode][ref_name]["P_D_over_P_S"]["interaction_I"]
            c_pdps = conf["currents_primary_D_SST"][cur_mode][ref_name]["P_D_over_P_S"]["interaction_I"]
            if (d_pdps["mean"] * c_pdps["mean"]) > 0.0 and d_pdps["p_perm_exact"] <= p_thresh and c_pdps["p_perm_exact"] <= p_thresh:
                replicated_interactions.append(
                    {
                        "current_mode": cur_mode,
                        "reference": ref_name,
                        "observable": "P_D_over_P_S",
                        "discovery_I": d_pdps["mean"],
                        "confirmation_I": c_pdps["mean"],
                        "discovery_p_perm": d_pdps["p_perm_exact"],
                        "confirmation_p_perm": c_pdps["p_perm_exact"],
                    }
                )

    has_field_rep = any(x["observable"] in ("r_ab", "r_gm") for x in replicated_interactions)
    if recovery_cells and has_field_rep:
        label = "CL1_TIER1_RECOVERY_AND_INTERACTION"
    elif replicated_interactions:
        label = "CL1_TIER1_NONZERO_INTERACTION_NO_RECOVERY"
    else:
        label = "CL1_TIER1_NULL_OR_UNREPLICATED"

    return {
        "classification": label,
        "recovery_cells": recovery_cells,
        "replicated_interactions": replicated_interactions,
    }
