"""Paired-bootstrap + Holm step-down statistical engine per STAT_RULE_SPEC.md.

Explicitly parameterizes undecided owner escalations U4, U5, U7 rather than hardcoding rulings.
"""
from __future__ import annotations

import itertools
import numpy as np
from scipy import stats as sp_stats


def holm_step_down(p_values: list[float], *, tie_order: str = "stable") -> list[float]:
    """Holm step-down adjusted p-values (U7 parameterizes tie handling)."""
    m = len(p_values)
    if m == 0:
        return []
    kind = "mergesort" if tie_order == "stable" else "quicksort"
    order = np.argsort(np.asarray(p_values, dtype=np.float64), kind=kind)
    adj = np.empty(m, dtype=np.float64)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = float(p_values[idx]) * float(m - rank)
        running_max = max(running_max, val)
        adj[idx] = min(1.0, running_max)
    return adj.tolist()


def paired_bootstrap_contrast(
    x_strategy: np.ndarray,
    x_ref: np.ndarray,
    *,
    n_resamples: int = 10_000,
    rng: np.random.Generator | None = None,
    distinct_mode: str = "exact_counts",
    k_steps: int = 120,
) -> dict:
    """Compute paired mean diff, 95% percentile CI, two-sided bootstrap p, and variation gate."""
    xs = np.asarray(x_strategy, dtype=np.float64)
    xr = np.asarray(x_ref, dtype=np.float64)
    if xs.shape != xr.shape or xs.ndim != 1:
        raise ValueError("Expected matching 1D arrays")
    n = xs.size
    d = xs - xr
    if distinct_mode == "exact_counts":
        n_distinct = int(np.unique(np.round(d * k_steps)).size)
    else:
        n_distinct = int(np.unique(d).size)
    gate_passed = bool(n_distinct >= math_ceil_09(n))

    if rng is None:
        rng = np.random.default_rng(0)
    idx = rng.integers(0, n, size=(n_resamples, n))
    boot_means = d[idx].mean(axis=1)
    ci_lo, ci_hi = np.percentile(boot_means, [2.5, 97.5])
    p_le = float(np.mean(boot_means <= 0.0))
    p_ge = float(np.mean(boot_means >= 0.0))
    p_two = float(min(1.0, 2.0 * min(p_le, p_ge)))
    return {
        "n": int(n),
        "mean_diff": float(np.mean(d)),
        "ci95_percentile": [float(ci_lo), float(ci_hi)],
        "p_boot_two_sided": p_two,
        "n_distinct_diffs": n_distinct,
        "gate_passed": gate_passed,
    }


def math_ceil_09(n: int) -> int:
    return int(np.ceil(0.9 * float(n)))


def evaluate_paired_bootstrap_holm(
    contrasts: dict[str, tuple[np.ndarray, np.ndarray]],
    *,
    n_resamples: int = 10_000,
    stream_mode: str = "fresh_per_contrast",
    distinct_mode: str = "exact_counts",
    tie_order: str = "stable",
    alpha: float = 0.05,
) -> dict:
    """Evaluate S2-S8 vs S1 paired contrasts with U4 (distinct_mode), U5 (stream_mode), U7 (tie_order)."""
    shared_rng = np.random.default_rng(0) if stream_mode == "shared" else None
    names = list(contrasts)
    raw = {}
    for name in names:
        rng = shared_rng if shared_rng is not None else np.random.default_rng(0)
        xs, xr = contrasts[name]
        raw[name] = paired_bootstrap_contrast(xs, xr, n_resamples=n_resamples, rng=rng, distinct_mode=distinct_mode)
    holm_p = holm_step_down([raw[name]["p_boot_two_sided"] for name in names], tie_order=tie_order)
    for name, hp in zip(names, holm_p):
        raw[name]["p_holm"] = float(hp)
        raw[name]["changes_occupancy"] = bool(raw[name]["gate_passed"] and hp < alpha)
    return raw


def paired_sign_flip_contrast(
    x_strategy: np.ndarray,
    x_ref: np.ndarray,
    *,
    n_resamples: int = 10_000,
    rng: np.random.Generator | None = None,
    distinct_mode: str = "exact_counts",
    k_steps: int = 120,
) -> dict:
    """Exact (n<=12) or Monte Carlo paired sign-flip permutation test + Wilcoxon signed-rank."""
    xs = np.asarray(x_strategy, dtype=np.float64)
    xr = np.asarray(x_ref, dtype=np.float64)
    if xs.shape != xr.shape or xs.ndim != 1:
        raise ValueError("Expected matching 1D arrays")
    n = xs.size
    d = xs - xr
    n_distinct = int(np.unique(np.round(d * k_steps)).size) if distinct_mode == "exact_counts" else int(np.unique(d).size)
    gate_passed = bool(n_distinct >= math_ceil_09(n))

    obs_mean = float(np.mean(d))
    abs_obs = abs(obs_mean)
    if n <= 12:
        signs = np.asarray(list(itertools.product((-1.0, 1.0), repeat=n)), dtype=np.float64)
        perm_means = (signs @ d) / float(n)
        n_perms = int(perm_means.size)
        p_perm = float(np.mean(np.abs(perm_means) >= abs_obs - 1e-15))
        method = "exact_sign_flip"
    else:
        if rng is None:
            rng = np.random.default_rng(0)
        signs = rng.choice((-1.0, 1.0), size=(n_resamples, n))
        perm_means = (signs @ d) / float(n)
        n_perms = int(n_resamples)
        # Phipson-Smyth (2010) +1 guard guarantees valid finite-sample p-value.
        p_perm = float((1 + int(np.sum(np.abs(perm_means) >= abs_obs - 1e-15))) / (1 + n_perms))
        method = "mc_sign_flip"

    if np.any(d != 0.0):
        w_res = sp_stats.wilcoxon(d, zero_method="wilcox", alternative="two-sided", method="auto")
        p_wilcoxon = float(w_res.pvalue)
    else:
        p_wilcoxon = 1.0

    return {
        "n": int(n),
        "mean_diff": obs_mean,
        "p_perm_two_sided": p_perm,
        "p_wilcoxon_two_sided": p_wilcoxon,
        "n_perms": n_perms,
        "method": method,
        "n_distinct_diffs": n_distinct,
        "gate_passed": gate_passed,
    }


def evaluate_paired_sign_flip_holm(
    contrasts: dict[str, tuple[np.ndarray, np.ndarray]],
    *,
    n_resamples: int = 10_000,
    stream_mode: str = "fresh_per_contrast",
    distinct_mode: str = "exact_counts",
    tie_order: str = "stable",
    alpha: float = 0.05,
) -> dict:
    """Evaluate S2-S8 vs S1 paired contrasts using sign-flip permutation + Holm step-down."""
    shared_rng = np.random.default_rng(0) if stream_mode == "shared" else None
    names = list(contrasts)
    raw = {}
    for name in names:
        rng = shared_rng if shared_rng is not None else np.random.default_rng(0)
        xs, xr = contrasts[name]
        raw[name] = paired_sign_flip_contrast(xs, xr, n_resamples=n_resamples, rng=rng, distinct_mode=distinct_mode)
    holm_p = holm_step_down([raw[name]["p_perm_two_sided"] for name in names], tie_order=tie_order)
    for name, hp in zip(names, holm_p):
        raw[name]["p_holm"] = float(hp)
        raw[name]["changes_occupancy"] = bool(raw[name]["gate_passed"] and hp < alpha)
    return raw
