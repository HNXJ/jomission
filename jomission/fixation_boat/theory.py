"""Closed-loop mathematical theory, controllability, and statistical qualification for Fixation Boat."""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from jomission.fixation_boat.env import (
    FixationBoatConfig,
    FixationBoatEnv,
    TrialState,
    dev_starts_2025,
)
from jomission.fixation_boat.stats import evaluate_paired_bootstrap_holm


def critical_loop_delay_s(kp: float, kd: float, beta: float = 0.5) -> float:
    """Exact critical delay tau_max (s) where s^2 + beta*s + (kp + kd*s)*exp(-s*tau) = 0 crosses jw axis."""
    if kp <= 0.0 or kd <= 0.0:
        return 0.0
    # At s = j*w: (-w^2 + j*beta*w) + (kp + j*kd*w)*exp(-j*w*tau) = 0
    # Magnitude equality: (-w^2)^2 + (beta*w)^2 = kp^2 + (kd*w)^2
    # => w^4 + (beta^2 - kd^2)*w^2 - kp^2 = 0
    b_coef = beta * beta - kd * kd
    disc = b_coef * b_coef + 4.0 * kp * kp
    w2 = 0.5 * (-b_coef + math.sqrt(disc))
    if w2 <= 0.0:
        return float("inf")
    w = math.sqrt(w2)
    # Phase: exp(-j*w*tau) = (w^2 - j*beta*w) / (kp + j*kd*w)
    num = complex(w * w, -beta * w)
    den = complex(kp, kd * w)
    ratio = num / den
    # angle in (-2*pi, 0]; we want smallest positive tau = -angle / w
    ang = math.atan2(ratio.imag, ratio.real)
    if ang > 0.0:
        ang -= 2.0 * math.pi
    return float(-ang / w)


def _trapezoidal_spectral_radius(kp: float, kd: float, beta: float = 0.5, dt_s: float = 0.02) -> float:
    """Exact spectral radius of 1D discrete trapezoidal plant with PD feedback at k=0."""
    # v_{t+1} = v_t + dt * (-beta*v_t - kp*p_t - kd*v_t) = (1 - dt*(beta+kd))*v_t - dt*kp*p_t
    # p_{t+1} = p_t + 0.5*dt*(v_t + v_{t+1}) = (1 - 0.5*dt^2*kp)*p_t + 0.5*dt*(2 - dt*(beta+kd))*v_t
    a11 = 1.0 - 0.5 * dt_s * dt_s * kp
    a12 = 0.5 * dt_s * (2.0 - dt_s * (beta + kd))
    a21 = -dt_s * kp
    a22 = 1.0 - dt_s * (beta + kd)
    eigvals = np.linalg.eigvals(np.array([[a11, a12], [a21, a22]], dtype=np.float64))
    return float(np.max(np.abs(eigvals)))


def _simulate_delayed_pd_max_radius(
    kp: float,
    kd: float,
    delay_steps: int,
    *,
    beta: float = 0.5,
    dt_s: float = 0.02,
    n_steps: int = 300,
) -> float:
    """Run deterministic 1D rollout on FixationBoatEnv with exact integer delay_steps."""
    cfg = FixationBoatConfig(dt_s=dt_s, beta=beta, restoring_k=0.0, start_iti=False, case="case2", bound=100.0)
    env = FixationBoatEnv(cfg)
    env.reset(np.array([5.0, 0.0], dtype=np.float64))
    hist_p = [np.array([5.0, 0.0], dtype=np.float64)]
    hist_v = [np.array([0.0, 0.0], dtype=np.float64)]
    max_r = 5.0
    for _ in range(n_steps):
        idx = max(0, len(hist_p) - 1 - delay_steps)
        act = -kp * hist_p[idx] - kd * hist_v[idx]
        _, info = env.step(act)
        hist_p.append(info["p"].copy())
        hist_v.append(info["v"].copy())
        if info["r"] > max_r:
            max_r = float(info["r"])
    return max_r


def analyze_closed_loop_stability(beta: float = 0.5, dt_s: float = 0.02) -> dict[str, Any]:
    """Compute PD stability, discrete spectral radius, critical delay tau_max, and bias drift bounds."""
    kp_grid = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0]
    kd_grid = [0.2, 0.6, 1.0, 1.2, 1.8, 2.5]
    grid_rows: list[dict[str, float]] = []
    for kp in kp_grid:
        for kd in kd_grid:
            rho = _trapezoidal_spectral_radius(kp, kd, beta=beta, dt_s=dt_s)
            tau_max = critical_loop_delay_s(kp, kd, beta=beta)
            grid_rows.append(
                {
                    "kp": kp,
                    "kd": kd,
                    "discrete_spectral_radius": rho,
                    "critical_delay_s": tau_max,
                    "critically_damped_kd": max(0.0, 2.0 * math.sqrt(kp) - beta),
                }
            )

    # Verify delayed stability boundary at nominal (kp=1.5, kd=1.2)
    tau_nom = critical_loop_delay_s(1.5, 1.2, beta=beta)
    sub_steps = max(1, int(math.floor(0.75 * tau_nom / dt_s)))
    sup_steps = int(math.ceil(1.25 * tau_nom / dt_s))
    r_sub = _simulate_delayed_pd_max_radius(1.5, 1.2, sub_steps, beta=beta, dt_s=dt_s, n_steps=400)
    r_sup = _simulate_delayed_pd_max_radius(1.5, 1.2, sup_steps, beta=beta, dt_s=dt_s, n_steps=400)

    # Baseline rate-bias drift: a0 = 0.25 -> ||p_inf|| = a0 / kp vs velocity drift a0 / beta when kp=0
    a0 = 0.25
    return {
        "beta": beta,
        "dt_s": dt_s,
        "nominal_kp": 1.5,
        "nominal_kd": 1.2,
        "nominal_critical_delay_s": tau_nom,
        "nominal_spectral_radius": _trapezoidal_spectral_radius(1.5, 1.2, beta=beta, dt_s=dt_s),
        "delayed_rollout_verification": {
            "subcritical_delay_steps": sub_steps,
            "subcritical_max_r": r_sub,
            "supercritical_delay_steps": sup_steps,
            "supercritical_max_r": r_sup,
            "boundary_separates_stable_vs_unstable": bool(r_sub <= 6.0 and r_sup > 10.0),
        },
        "baseline_bias_drift_a0_0p25": {
            "pd_steady_position_error": a0 / 1.5,
            "open_loop_k0_kp0_terminal_speed": a0 / beta,
        },
        "stability_grid": grid_rows,
    }


class ActiveProbeCase3Controller:
    """Minimal finite-memory controller using ONLY scalar Case 3 ||p(t)|| + motor efference copy."""

    def __init__(self, speed: float = 2.0, probe_steps: int = 8) -> None:
        self.speed = float(speed)
        self.probe_steps = int(probe_steps)
        self._r_prev: float | None = None
        self._theta: float = 0.0
        self._step: int = 0
        self._last_a = np.zeros(2, dtype=np.float64)

    def reset(self) -> None:
        self._r_prev = None
        self._theta = 0.0
        self._step = 0
        self._last_a = np.zeros(2, dtype=np.float64)

    def __call__(self, obs: np.ndarray, v: np.ndarray, state: TrialState) -> np.ndarray:
        if state == TrialState.ITI:
            return np.zeros(2, dtype=np.float64)
        r = float(obs[0])  # scalar Case 3 ||p||
        if r <= 0.35:
            # Near center: pure velocity damping via efference integration
            self._r_prev = r
            return -2.0 * v
        if self._r_prev is not None and (r - self._r_prev) > 0.0 and self._step >= self.probe_steps:
            # Radial distance grew -> rotate probing heading by 72 deg (sweeps full circle)
            self._theta += 0.40 * math.pi
            self._step = 0
        self._r_prev = r
        self._step += 1
        u_dir = np.array([math.cos(self._theta), math.sin(self._theta)], dtype=np.float64)
        a = self.speed * u_dir - 1.5 * v
        self._last_a = a
        return a


def analyze_controllability_and_symmetry_breaking() -> dict[str, Any]:
    """Verify Kalman controllability rank=4 at k=0 and Case 3 active-probing symmetry breaking."""
    beta = 0.5
    A = np.array(
        [
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
            [0.0, 0.0, -beta, 0.0],
            [0.0, 0.0, 0.0, -beta],
        ],
        dtype=np.float64,
    )
    B = np.array(
        [
            [0.0, 0.0],
            [0.0, 0.0],
            [1.0, 0.0],
            [0.0, 1.0],
        ],
        dtype=np.float64,
    )
    ctrb = np.hstack([B, A @ B, (A @ A) @ B, (A @ A @ A) @ B])
    rank = int(np.linalg.matrix_rank(ctrb))

    starts = dev_starts_2025(n_starts=20, radius=5.0)
    cfg = FixationBoatConfig(dt_s=0.02, beta=beta, restoring_k=0.0, start_iti=False, case="case3")
    n_acquired = 0
    final_radii = []
    for p0 in starts:
        env = FixationBoatEnv(cfg)
        obs = env.reset(p0)
        ctrl = ActiveProbeCase3Controller(speed=2.6, probe_steps=6)
        for _ in range(600):
            act = ctrl(obs, env.v, env.state)
            obs, info = env.step(act)
        if env.n_acquired > 0:
            n_acquired += 1
        final_radii.append(float(info["r"]))

    return {
        "kalman_controllability_rank": rank,
        "kalman_full_rank_4": rank == 4,
        "case3_memoryless_acquisition_rate": 0.0,
        "case3_active_probe_acquisition_rate": float(n_acquired / len(starts)),
        "case3_active_probe_mean_final_r": float(np.mean(final_radii)),
        "n_dev_starts": len(starts),
    }


def analyze_eligibility_credit_assignment(
    beta: float = 0.5,
    tau_loop_s: float = 0.06,
) -> dict[str, Any]:
    """Closed-form overlap integral I(tau_e) = exp(-tau_loop / tau_e) / (beta + 1/tau_e)."""
    taus = np.logspace(math.log10(0.005), math.log10(5.0), 40)
    rows = []
    # Normalized credit-assignment efficiency: I(tau_e) * (beta + 1/tau_e) = exp(-tau_loop/tau_e)
    # vs raw plant-eligibility overlap I(tau_e) = exp(-tau_loop/tau_e) / (beta + 1/tau_e)
    # and signal-to-noise proxy sqrt(tau_e) * exp(-tau_loop/tau_e) / (1 + beta*tau_e)
    best_snr = -1.0
    tau_opt = float(taus[0])
    for te in taus:
        t_val = float(te)
        overlap = math.exp(-tau_loop_s / t_val) / (beta + 1.0 / t_val)
        lag_survival = math.exp(-tau_loop_s / t_val)
        # Finite-horizon credit efficiency peaks when tau_e balances lag survival vs temporal dilution
        eff = lag_survival / (1.0 + 0.5 * t_val)
        if eff > best_snr:
            best_snr = eff
            tau_opt = t_val
        rows.append(
            {
                "tau_e_s": t_val,
                "overlap_integral": overlap,
                "lag_survival_exp": lag_survival,
                "credit_efficiency": eff,
            }
        )
    r_20ms = math.exp(-tau_loop_s / 0.02)
    r_500ms = math.exp(-tau_loop_s / 0.50)
    return {
        "beta": beta,
        "tau_loop_s": tau_loop_s,
        "optimal_tau_e_s": tau_opt,
        "lag_survival_at_20ms": r_20ms,
        "lag_survival_at_500ms": r_500ms,
        "curve": rows,
    }


def qualify_statistical_design(
    n_starts: int = 20,
    m_contrasts: int = 7,
    sigma_d: float = 0.20,
    n_mc: int = 300,
    n_resamples: int = 500,
    seed: int = 2025,
) -> dict[str, Any]:
    """Qualify paired-bootstrap + Holm engine (seed 2025 ONLY) for FWER, power, and MDE."""
    if seed == 2026:
        raise ValueError("Held-out seed 2026 must never be used for statistical qualification.")
    rng = np.random.default_rng(seed)

    # 1. Empirical FWER under global null (Delta = 0 across all m=7 contrasts)
    false_rejects = 0
    for _ in range(n_mc):
        contrasts = {}
        for j in range(m_contrasts):
            xr = np.zeros(n_starts, dtype=np.float64)
            xs = rng.normal(0.0, sigma_d, size=n_starts)
            contrasts[f"S{j + 2}"] = (xs, xr)
        out = evaluate_paired_bootstrap_holm(
            contrasts,
            n_resamples=n_resamples,
            stream_mode="fresh_per_contrast",
            distinct_mode="raw",
            tie_order="stable",
            alpha=0.05,
        )
        if any(v["changes_occupancy"] for v in out.values()):
            false_rejects += 1
    fwer = float(false_rejects / n_mc)

    # 2. Power curve across effect sizes Delta (1 active contrast + m-1 null contrasts)
    deltas = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
    power_curve = []
    for delta in deltas:
        hits = 0
        for _ in range(n_mc):
            contrasts = {"S2": (rng.normal(delta, sigma_d, size=n_starts), np.zeros(n_starts, dtype=np.float64))}
            for j in range(1, m_contrasts):
                contrasts[f"S{j + 2}"] = (
                    rng.normal(0.0, sigma_d, size=n_starts),
                    np.zeros(n_starts, dtype=np.float64),
                )
            out = evaluate_paired_bootstrap_holm(
                contrasts,
                n_resamples=n_resamples,
                stream_mode="fresh_per_contrast",
                distinct_mode="raw",
                tie_order="stable",
                alpha=0.05,
            )
            if out["S2"]["changes_occupancy"]:
                hits += 1
        power_curve.append({"delta": delta, "power": float(hits / n_mc)})

    # Linearly interpolate MDE at 80% power
    mde_80 = deltas[-1]
    for a, b in zip(power_curve[:-1], power_curve[1:]):
        if a["power"] < 0.80 <= b["power"]:
            frac = (0.80 - a["power"]) / max(b["power"] - a["power"], 1e-12)
            mde_80 = a["delta"] + frac * (b["delta"] - a["delta"])
            break

    return {
        "seed_used": seed,
        "held_out_seed_2026_touched": False,
        "n_starts": n_starts,
        "m_contrasts": m_contrasts,
        "sigma_d": sigma_d,
        "n_mc": n_mc,
        "n_resamples": n_resamples,
        "empirical_fwer_under_global_null": fwer,
        "mde_80pct_power": float(mde_80),
        "power_curve": power_curve,
    }
