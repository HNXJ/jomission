#!/usr/bin/env python3
"""Zero-GPU lagged boundary-reserve audit (B_pred) with within-arm circular block permutations."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[1]
INPUT_JSON = ROOT / "results/fixation_boat/stage1_l2_deficit_and_raw_variance_2025.json"
OUT_JSON = ROOT / "results/fixation_boat/stage1_lagged_reserve_audit_2025.json"

BLOCK_LEN = 10
N_PERM = 2000
PERM_SEED = 202501


def _circular_block_permute(arr: np.ndarray, block_len: int, rng: np.random.Generator) -> np.ndarray:
    """Permute a 1D time series by circularly shifting blocks of length block_len."""
    n = len(arr)
    if n <= block_len:
        return rng.permutation(arr)
    shift = int(rng.integers(0, n))
    shifted = np.roll(arr, shift)
    n_blocks = math.ceil(n / block_len)
    blocks = [shifted[i * block_len : min((i + 1) * block_len, n)] for i in range(n_blocks)]
    order = rng.permutation(n_blocks)
    return np.concatenate([blocks[i] for i in order])


def _spearman_fast(x: np.ndarray, y: np.ndarray) -> float:
    """Fast Spearman rank correlation for constant-length permutation loops."""
    if len(x) < 3 or np.std(x) < 1e-15 or np.std(y) < 1e-15:
        return 0.0
    rx = rankdata(x)
    ry = rankdata(y)
    rx = rx - rx.mean()
    ry = ry - ry.mean()
    den = math.sqrt(float(np.sum(rx * rx) * np.sum(ry * ry)))
    return float(np.sum(rx * ry) / den) if den > 1e-15 else 0.0


def _arm_block_perm_p(
    x_by_arm: list[np.ndarray],
    y_by_arm: list[np.ndarray],
    block_len: int,
    n_perm: int,
    rng: np.random.Generator,
) -> dict[str, float]:
    """Compute observed Spearman rho, parametric p, and within-arm circular block-perm two-sided p."""
    x_all = np.concatenate(x_by_arm)
    y_all = np.concatenate(y_by_arm)
    res = spearmanr(x_all, y_all)
    rho_obs = float(res.statistic) if np.isfinite(res.statistic) else 0.0
    p_param = float(res.pvalue) if np.isfinite(res.pvalue) else 1.0

    # Pre-rank y globally? No, block permutation permutes y within each arm then concatenates.
    rx_all = rankdata(x_all)
    rx_centered = rx_all - rx_all.mean()
    rx_ss = float(np.sum(rx_centered * rx_centered))

    exceed = 0
    for _ in range(n_perm):
        y_perm = np.concatenate([_circular_block_permute(y_a, block_len, rng) for y_a in y_by_arm])
        ry = rankdata(y_perm)
        ry_c = ry - ry.mean()
        den = math.sqrt(rx_ss * float(np.sum(ry_c * ry_c)))
        rho_p = float(np.sum(rx_centered * ry_c) / den) if den > 1e-15 else 0.0
        if abs(rho_p) >= abs(rho_obs) - 1e-12:
            exceed += 1

    p_block = float((exceed + 1) / (n_perm + 1))
    return {
        "n": int(len(x_all)),
        "spearman_rho": rho_obs,
        "p_parametric": p_param,
        "p_block_perm": p_block,
    }


def _evaluate_predictor_suite(
    records_by_arm: dict[str, list[dict[str, Any]]],
    pred_key: str,
    rng: np.random.Generator,
) -> dict[str, Any]:
    """Evaluate a predictor against clip0, next-probe instability, and probe degradation."""
    arms = sorted(records_by_arm.keys())
    x_clip, y_clip = [], []
    x_inst, y_inst = [], []
    x_deg, y_deg = [], []
    per_arm: dict[str, Any] = {}

    for a in arms:
        recs = records_by_arm[a]
        xa = np.array([r[pred_key] for r in recs], dtype=np.float64)
        yc = np.array([r["clip0_frac_ep"] for r in recs], dtype=np.float64)
        yi = np.array([1.0 if r["alpha_next_probe"] >= -1e-6 else 0.0 for r in recs], dtype=np.float64)
        yd = np.array(
            [1.0 if (r["alpha_next_probe"] - r["alpha_pre_probe"]) > 1e-6 else 0.0 for r in recs],
            dtype=np.float64,
        )
        x_clip.append(xa)
        y_clip.append(yc)
        x_inst.append(xa)
        y_inst.append(yi)
        x_deg.append(xa)
        y_deg.append(yd)
        per_arm[a] = {
            "clip0": _arm_block_perm_p([xa], [yc], BLOCK_LEN, N_PERM, rng),
            "next_instability": _arm_block_perm_p([xa], [yi], BLOCK_LEN, N_PERM, rng),
            "probe_degradation": _arm_block_perm_p([xa], [yd], BLOCK_LEN, N_PERM, rng),
        }

    return {
        "pooled": {
            "clip0": _arm_block_perm_p(x_clip, y_clip, BLOCK_LEN, N_PERM, rng),
            "next_instability": _arm_block_perm_p(x_inst, y_inst, BLOCK_LEN, N_PERM, rng),
            "probe_degradation": _arm_block_perm_p(x_deg, y_deg, BLOCK_LEN, N_PERM, rng),
        },
        "per_arm": per_arm,
    }


def main() -> None:
    src = json.loads(INPUT_JSON.read_text(encoding="utf-8"))
    if src.get("seed_used") != 2025 or src.get("held_out_seed_2026_touched") is not False:
        raise RuntimeError("Source JSON provenance mismatch or seed 2026 touched.")

    arm_audits = src["episode_logs_by_arm"]
    records_by_arm: dict[str, list[dict[str, Any]]] = {}
    pooled_records: list[dict[str, Any]] = []

    for arm_name, raw_logs in arm_audits.items():
        ep_logs = sorted(raw_logs, key=lambda r: int(r["episode"]))
        arm_recs: list[dict[str, Any]] = []
        for idx in range(1, len(ep_logs)):
            cur = ep_logs[idx]
            prev = ep_logs[idx - 1]
            # 3-episode trailing RMS of sigma_d_raw_rms strictly before current episode
            trail_start = max(0, idx - 3)
            trail_sigmas = [float(ep_logs[k]["sigma_d_raw_rms"]) for k in range(trail_start, idx)]
            sigma_trail3 = float(math.sqrt(float(np.mean(np.square(trail_sigmas)))))
            sigma_lag1 = float(prev["sigma_d_raw_rms"])
            h_min = float(cur["h_min"])
            h_mean = float(cur["h_mean"])
            rec = {
                "arm": arm_name,
                "episode": int(cur["episode"]),
                "h_min": h_min,
                "h_mean": h_mean,
                "B_contemp_min": float(cur["B_min"]),
                "B_pred_min": float(h_min / (sigma_lag1 + 1e-6)),
                "B_pred_mean": float(h_mean / (sigma_lag1 + 1e-6)),
                "B_pred3_min": float(h_min / (sigma_trail3 + 1e-6)),
                "clip0_frac_ep": float(cur["clip0_frac_ep"]),
                "alpha_pre_probe": float(cur["alpha_pre_probe"]),
                "alpha_next_probe": float(cur["alpha_next_probe"]),
            }
            arm_recs.append(rec)
            pooled_records.append(rec)
        records_by_arm[arm_name] = arm_recs

    rng = np.random.default_rng(PERM_SEED)
    predictors = ["B_contemp_min", "B_pred_min", "B_pred3_min", "B_pred_mean", "h_min"]
    predictor_results = {p: _evaluate_predictor_suite(records_by_arm, p, rng) for p in predictors}

    # Threshold splits at B < 1.0 vs >= 1.0 for B_contemp_min and B_pred_min
    splits: dict[str, Any] = {}
    for pkey in ("B_contemp_min", "B_pred_min", "B_pred3_min"):
        low = [r for r in pooled_records if r[pkey] < 1.0]
        high = [r for r in pooled_records if r[pkey] >= 1.0]
        c_low = float(np.mean([r["clip0_frac_ep"] for r in low])) if low else 0.0
        c_high = float(np.mean([r["clip0_frac_ep"] for r in high])) if high else 0.0
        i_low = float(np.mean([1.0 if r["alpha_next_probe"] >= -1e-6 else 0.0 for r in low])) if low else 0.0
        i_high = float(np.mean([1.0 if r["alpha_next_probe"] >= -1e-6 else 0.0 for r in high])) if high else 0.0
        splits[pkey] = {
            "n_low_lt_1": len(low),
            "n_high_ge_1": len(high),
            "clip0_mean_low": c_low,
            "clip0_mean_high": c_high,
            "clip0_ratio_low_over_high": float(c_low / max(c_high, 1e-12)),
            "next_instability_low": i_low,
            "next_instability_high": i_high,
            "next_instability_ratio_low_over_high": float(i_low / max(i_high, 1e-12)),
        }

    out = {
        "protocol": "Zero-GPU Lagged Boundary Reserve Audit (B_pred, block-permutation)",
        "source_receipt": "results/fixation_boat/stage1_l2_deficit_and_raw_variance_2025.json",
        "seed_used": 2025,
        "held_out_seed_2026_touched": False,
        "k_v_autonomous_learning_and_eval": 0.0,
        "n_pooled_episodes_lagged": len(pooled_records),
        "block_perm_config": {"block_len": BLOCK_LEN, "n_perm": N_PERM, "seed": PERM_SEED},
        "predictor_comparisons": predictor_results,
        "threshold_splits_lt_1": splits,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    p_bpred = predictor_results["B_pred_min"]["pooled"]
    p_hmin = predictor_results["h_min"]["pooled"]
    print(
        f"LAGGED_RESERVE_AUDIT_OK n={len(pooled_records)} "
        f"B_pred_min clip0 rho={p_bpred['clip0']['spearman_rho']:.4f} (p_block={p_bpred['clip0']['p_block_perm']:.4f}) "
        f"next_instab rho={p_bpred['next_instability']['spearman_rho']:.4f} (p_block={p_bpred['next_instability']['p_block_perm']:.4f}) "
        f"h_min clip0 rho={p_hmin['clip0']['spearman_rho']:.4f} (p_block={p_hmin['clip0']['p_block_perm']:.4f})"
    )


if __name__ == "__main__":
    main()
