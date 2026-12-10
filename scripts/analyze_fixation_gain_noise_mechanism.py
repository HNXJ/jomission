#!/usr/bin/env python3
"""Gain-noise discriminating experiment on frozen L2@ep100 (seed 2025 ONLY; k_v=0.0; seed 2026 locked)."""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import jax
import jax.numpy as jnp
import numpy as np
from scipy.stats import binomtest

from jaxfne import paradigm as sp

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from run_fixation_autonomous_damping_study import (  # noqa: E402
    _AXIS_SEGREGATED_MASK_4X8,
    _measure_4x8_jacobians,
    _u_vec_8,
)
from run_fixation_stage1_dev_qualification import (  # noqa: E402
    ACQ_RADIUS,
    ACTIVE_STEPS,
    BETA,
    CALIBRATED_G_D,
    DT_S,
    F0_DECODER,
    ITI_STEPS,
    MOTOR_POOLS,
    JitLifRunner,
    _build_drive_from_motor,
    _dev_starts_2025,
    build_dev100,
    verify_jit_equivalence,
)
from run_fixation_stage1_mechanistic_dissection import _guard_seed  # noqa: E402
from run_fixation_timescale_factorial import QU, QV, QX  # noqa: E402

IN_JSON = ROOT / "results/fixation_boat/stage1_l2_deficit_and_raw_variance_2025.json"
OUT_JSON = ROOT / "results/fixation_boat/stage1_gain_noise_mechanism_2025.json"


def _wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> list[float]:
    if n <= 0:
        return [0.0, 0.0]
    p = k / n
    den = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / den
    half = (z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n)) / den
    return [float(max(0.0, center - half)), float(min(1.0, center + half))]


def _mcnemar_exact(a_vec: list[bool], b_vec: list[bool]) -> dict[str, Any]:
    """Exact two-sided paired McNemar test comparing b_vec against reference a_vec."""
    n01 = sum(1 for a, b in zip(a_vec, b_vec) if (not a) and b)
    n10 = sum(1 for a, b in zip(a_vec, b_vec) if a and (not b))
    n_disc = n01 + n10
    p_val = float(binomtest(n01, n_disc, 0.5).pvalue) if n_disc > 0 else 1.0
    return {"n01_improved": n01, "n10_worsened": n10, "p_mcnemar_exact": p_val}


def _calibrate_lif_slope(runner: JitLifRunner) -> float:
    amps_grid = np.linspace(0.0, 2.0, 9)
    xs, ys = [], []
    for a in amps_grid:
        drive = _build_drive_from_motor(np.array([a, 0.0, 0.0, 0.0]), np.zeros(2), True)
        spk, _ = runner.step_interval(drive, None)
        r_p = float(spk[:, MOTOR_POOLS[0]].sum() / (5.0 * DT_S))
        r_m = float(spk[:, MOTOR_POOLS[1]].sum() / (5.0 * DT_S))
        xs.append(a)
        ys.append(F0_DECODER * (r_p - r_m) / 60.0)
    return float(np.dot(xs, ys) / max(float(np.dot(xs, xs)), 1e-12))


def _eval_spiking_and_measure_noise(
    runner: JitLifRunner,
    *,
    W: np.ndarray,
    starts: list[np.ndarray],
    n_intervals: int,
) -> dict[str, Any]:
    """Run native LIF controller, record behavioral metrics + residual motor-noise statistics."""
    sailor_cfg = sp.SailorConfig(n_dim=2, dt=DT_S, damping=BETA)
    n_sust = 0
    n_acq = 0
    n_clip_tot = 0
    n_hi_rate = 0
    n_steps_tot = 0
    j_vals: list[float] = []
    occs: list[float] = []
    sust_flags: list[bool] = []
    late_x_list: list[np.ndarray] = []

    raw_u_list: list[np.ndarray] = []
    halfdiff_amps_list: list[np.ndarray] = []
    ep_residuals_for_acf: list[np.ndarray] = []

    for p0 in starts:
        s_state = sp.sailor_reset(sailor_cfg, jax.random.PRNGKey(2025), p0=p0, v0=np.zeros(2, dtype=np.float32))
        lif_state = None
        trial_state = "ACQUISITION"
        iti_cnt = 0
        act_cnt = 0
        n_comp = 0
        ever_acq = False
        in_fix = 0
        j_ep = 0.0
        ep_u: list[np.ndarray] = []
        ep_hd: list[np.ndarray] = []

        for step_idx in range(n_intervals):
            p_np = np.asarray(s_state.p, dtype=np.float64)
            v_np = np.asarray(s_state.v, dtype=np.float64)
            avail = trial_state != "ITI"
            u = _u_vec_8(p_np, v_np, available=avail)
            motor_amps = CALIBRATED_G_D * (W @ u)
            drive = _build_drive_from_motor(motor_amps, p_np, avail)
            spk, lif_state = runner.step_interval(drive, lif_state)

            rates = [float(spk[:, pool].sum() / (5.0 * DT_S)) for pool in MOTOR_POOLS]
            n_hi_rate += sum(1 for r in rates if r > 100.0)
            ax = F0_DECODER * (rates[0] - rates[1]) / 60.0
            ay = F0_DECODER * (rates[2] - rates[3]) / 60.0
            raw_act = np.array([ax, ay], dtype=np.float64)
            if abs(ax) > 6.0 or abs(ay) > 6.0:
                n_clip_tot += 1
            act = np.clip(raw_act, -6.0, 6.0).astype(np.float32)
            u_np = np.asarray(act, dtype=np.float64)
            j_ep += (QX * float(np.dot(p_np, p_np)) + QV * float(np.dot(v_np, v_np)) + QU * float(np.dot(u_np, u_np))) * DT_S

            if avail:
                hd = np.array(
                    [
                        max(0.0, float(motor_amps[0])) - max(0.0, float(motor_amps[1])),
                        max(0.0, float(motor_amps[2])) - max(0.0, float(motor_amps[3])),
                    ],
                    dtype=np.float64,
                )
                raw_u_list.append(raw_act)
                halfdiff_amps_list.append(hd)
                ep_u.append(raw_act)
                ep_hd.append(hd)

            s_state, _ = sp.sailor_step(sailor_cfg, s_state, act)
            p_c = np.clip(np.asarray(s_state.p, dtype=np.float32), -10.0, 10.0)
            v_c = np.asarray(s_state.v, dtype=np.float32).copy()
            for a_i in (0, 1):
                if (p_c[a_i] <= -10.0 and v_c[a_i] < 0.0) or (p_c[a_i] >= 10.0 and v_c[a_i] > 0.0):
                    v_c[a_i] = 0.0
            s_state = s_state._replace(p=jnp.asarray(p_c), v=jnp.asarray(v_c))
            n_steps_tot += 1

            if step_idx >= n_intervals // 2:
                late_x_list.append(np.asarray(p_c, dtype=np.float64))

            r = float(math.hypot(float(p_c[0]), float(p_c[1])))
            if avail and r <= ACQ_RADIUS:
                in_fix += 1
            if trial_state == "ITI":
                iti_cnt += 1
                if iti_cnt >= ITI_STEPS:
                    trial_state = "ACQUISITION"
                    iti_cnt = 0
            elif trial_state == "ACQUISITION":
                if r <= ACQ_RADIUS:
                    trial_state = "ACTIVE"
                    act_cnt = 0
                    ever_acq = True
            elif trial_state == "ACTIVE":
                if r > ACQ_RADIUS:
                    trial_state = "ITI"
                    iti_cnt = 0
                    act_cnt = 0
                else:
                    act_cnt += 1
                    if act_cnt >= ACTIVE_STEPS:
                        trial_state = "ITI"
                        iti_cnt = 0
                        act_cnt = 0
                        n_comp += 1

        sust = bool(n_comp >= 1)
        n_acq += int(ever_acq)
        n_sust += int(sust)
        sust_flags.append(sust)
        j_vals.append(j_ep)
        occs.append(float(in_fix / max(n_intervals, 1)))
        if len(ep_u) > 2:
            ep_residuals_for_acf.append(np.asarray(ep_u) - np.asarray(ep_hd))

    # Empirical least-squares realized gain slope on active intervals -> zero-mean residual eta_u
    U_mat = np.asarray(raw_u_list, dtype=np.float64)
    H_mat = np.asarray(halfdiff_amps_list, dtype=np.float64)
    slope_emp = float(np.sum(U_mat * H_mat) / max(float(np.sum(H_mat * H_mat)), 1e-12))
    eta = U_mat - slope_emp * H_mat
    sigma_u = np.cov(eta, rowvar=False)
    var_eta_axis = float(0.5 * np.trace(sigma_u))
    sigma_u_rms = float(math.sqrt(var_eta_axis))

    # Lag-1 autocorrelation of eta across active intervals
    num_acf = 0.0
    den_acf = 0.0
    for r_ep in ep_residuals_for_acf:
        e_ep = r_ep - np.mean(r_ep, axis=0, keepdims=True)
        if len(e_ep) > 2:
            num_acf += float(np.sum(e_ep[1:] * e_ep[:-1]))
            den_acf += float(np.sum(e_ep[:-1] * e_ep[:-1]))
    rho_1 = float(num_acf / max(den_acf, 1e-12))
    rho_1_clipped = float(np.clip(rho_1, -0.95, 0.95))
    sigma_eff = float(math.sqrt(max(var_eta_axis * DT_S * (1.0 + rho_1_clipped) / max(1.0 - rho_1_clipped, 0.05), 1e-18)))

    late_x = np.asarray(late_x_list, dtype=np.float64)
    late_var_x = float(0.5 * (np.var(late_x[:, 0]) + np.var(late_x[:, 1])))
    n_s = len(starts)

    return {
        "n_starts": n_s,
        "acquisition_rate": float(n_acq / n_s),
        "sustained_fixation_rate": float(n_sust / n_s),
        "sustained_count": n_sust,
        "sustained_wilson_95ci": _wilson_ci(n_sust, n_s),
        "sustained_flags": sust_flags,
        "mean_occupancy": float(np.mean(occs)),
        "normative_J_mean": float(np.mean(j_vals)),
        "actuator_clip_frac": float(n_clip_tot / max(n_steps_tot, 1)),
        "motor_gt100hz_frac": float(n_hi_rate / max(4 * n_steps_tot, 1)),
        "late_var_x": late_var_x,
        "noise_stats": {
            "empirical_halfdiff_slope": slope_emp,
            "Sigma_u": sigma_u.tolist(),
            "sigma_u_rms": sigma_u_rms,
            "lag1_autocorr_rho1": rho_1,
            "sigma_eff_white_equiv": sigma_eff,
        },
    }


def _eval_det_with_noise(
    *,
    W: np.ndarray,
    gain_slope: float,
    starts: list[np.ndarray],
    n_intervals: int,
    noise_cov: np.ndarray | None,
    rho_1: float,
    noise_scale: float,
    seed: int,
) -> dict[str, Any]:
    """Deterministic half-space nonlinear ODE with optional AR(1) colored or white motor noise."""
    sailor_cfg = sp.SailorConfig(n_dim=2, dt=DT_S, damping=BETA)
    rng = np.random.default_rng(seed)
    chol = None
    if noise_cov is not None and noise_scale > 0.0:
        chol = np.linalg.cholesky(noise_cov + 1e-12 * np.eye(2)) * noise_scale
    innov_scale = math.sqrt(max(1.0 - rho_1 * rho_1, 0.0))

    n_sust = 0
    n_acq = 0
    n_clip_tot = 0
    n_steps_tot = 0
    j_vals: list[float] = []
    occs: list[float] = []
    sust_flags: list[bool] = []
    late_x_list: list[np.ndarray] = []

    for p0 in starts:
        s_state = sp.sailor_reset(sailor_cfg, jax.random.PRNGKey(2025), p0=p0, v0=np.zeros(2, dtype=np.float32))
        trial_state = "ACQUISITION"
        iti_cnt = 0
        act_cnt = 0
        n_comp = 0
        ever_acq = False
        in_fix = 0
        j_ep = 0.0
        xi_prev = (chol @ rng.normal(size=2)) if chol is not None else np.zeros(2, dtype=np.float64)

        for step_idx in range(n_intervals):
            p_np = np.asarray(s_state.p, dtype=np.float64)
            v_np = np.asarray(s_state.v, dtype=np.float64)
            avail = trial_state != "ITI"
            u = _u_vec_8(p_np, v_np, available=avail)
            m_amps = CALIBRATED_G_D * (W @ u)
            ax = gain_slope * (max(0.0, float(m_amps[0])) - max(0.0, float(m_amps[1])))
            ay = gain_slope * (max(0.0, float(m_amps[2])) - max(0.0, float(m_amps[3])))
            if chol is not None and avail:
                xi_prev = rho_1 * xi_prev + innov_scale * (chol @ rng.normal(size=2))
                ax += float(xi_prev[0])
                ay += float(xi_prev[1])
            elif chol is not None:
                xi_prev = rho_1 * xi_prev + innov_scale * (chol @ rng.normal(size=2))

            if abs(ax) > 6.0 or abs(ay) > 6.0:
                n_clip_tot += 1
            act = np.clip(np.array([ax, ay], dtype=np.float64), -6.0, 6.0).astype(np.float32)
            u_np = np.asarray(act, dtype=np.float64)
            j_ep += (QX * float(np.dot(p_np, p_np)) + QV * float(np.dot(v_np, v_np)) + QU * float(np.dot(u_np, u_np))) * DT_S

            s_state, _ = sp.sailor_step(sailor_cfg, s_state, act)
            p_c = np.clip(np.asarray(s_state.p, dtype=np.float32), -10.0, 10.0)
            v_c = np.asarray(s_state.v, dtype=np.float32).copy()
            for a_i in (0, 1):
                if (p_c[a_i] <= -10.0 and v_c[a_i] < 0.0) or (p_c[a_i] >= 10.0 and v_c[a_i] > 0.0):
                    v_c[a_i] = 0.0
            s_state = s_state._replace(p=jnp.asarray(p_c), v=jnp.asarray(v_c))
            n_steps_tot += 1

            if step_idx >= n_intervals // 2:
                late_x_list.append(np.asarray(p_c, dtype=np.float64))

            r = float(math.hypot(float(p_c[0]), float(p_c[1])))
            if avail and r <= ACQ_RADIUS:
                in_fix += 1
            if trial_state == "ITI":
                iti_cnt += 1
                if iti_cnt >= ITI_STEPS:
                    trial_state = "ACQUISITION"
                    iti_cnt = 0
            elif trial_state == "ACQUISITION":
                if r <= ACQ_RADIUS:
                    trial_state = "ACTIVE"
                    act_cnt = 0
                    ever_acq = True
            elif trial_state == "ACTIVE":
                if r > ACQ_RADIUS:
                    trial_state = "ITI"
                    iti_cnt = 0
                    act_cnt = 0
                else:
                    act_cnt += 1
                    if act_cnt >= ACTIVE_STEPS:
                        trial_state = "ITI"
                        iti_cnt = 0
                        act_cnt = 0
                        n_comp += 1

        sust = bool(n_comp >= 1)
        n_acq += int(ever_acq)
        n_sust += int(sust)
        sust_flags.append(sust)
        j_vals.append(j_ep)
        occs.append(float(in_fix / max(n_intervals, 1)))

    late_x = np.asarray(late_x_list, dtype=np.float64)
    late_var_x = float(0.5 * (np.var(late_x[:, 0]) + np.var(late_x[:, 1])))
    n_s = len(starts)
    return {
        "n_starts": n_s,
        "acquisition_rate": float(n_acq / n_s),
        "sustained_fixation_rate": float(n_sust / n_s),
        "sustained_count": n_sust,
        "sustained_wilson_95ci": _wilson_ci(n_sust, n_s),
        "sustained_flags": sust_flags,
        "mean_occupancy": float(np.mean(occs)),
        "normative_J_mean": float(np.mean(j_vals)),
        "actuator_clip_frac": float(n_clip_tot / max(n_steps_tot, 1)),
        "motor_gt100hz_frac": 0.0,
        "late_var_x": late_var_x,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=2025)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    _guard_seed(args.seed)

    t0 = time.perf_counter()
    src = json.loads(IN_JSON.read_text(encoding="utf-8"))
    if src.get("seed_used") != 2025 or src.get("held_out_seed_2026_touched") is not False:
        raise RuntimeError("Source JSON provenance mismatch or seed 2026 touched.")

    w_ep100 = np.asarray(src["part_a_l2_ep100_deficit"]["W_ep100"], dtype=np.float64)
    row_norms_1x = np.linalg.norm(w_ep100, axis=1)
    row_norms_1p5x = np.linalg.norm(1.5 * w_ep100, axis=1)
    row_norms_2p0x = np.linalg.norm(2.0 * w_ep100, axis=1)

    model = build_dev100()
    runner = JitLifRunner(model)
    jit_eq = verify_jit_equivalence(model, runner)
    lif_slope = _calibrate_lif_slope(runner)

    n_starts = 2 if args.smoke else 20
    n_intervals = 150 if args.smoke else 500
    starts = _dev_starts_2025(n_starts=n_starts, radius=5.0)

    # Measure native spiking controllers at 1.0x, 1.5x, 2.0x
    w_1p5 = np.clip(1.5 * w_ep100, 0.0, 3.0) * _AXIS_SEGREGATED_MASK_4X8
    w_2p0 = np.clip(2.0 * w_ep100, 0.0, 3.0) * _AXIS_SEGREGATED_MASK_4X8
    c1_native = _eval_spiking_and_measure_noise(runner, W=w_ep100, starts=starts, n_intervals=n_intervals)
    s1p5_native = _eval_spiking_and_measure_noise(runner, W=w_1p5, starts=starts, n_intervals=n_intervals)
    c5_native_2x = _eval_spiking_and_measure_noise(runner, W=w_2p0, starts=starts, n_intervals=n_intervals)

    jac_1x = _measure_4x8_jacobians(runner, w_ep100, beta=BETA, k_v=0.0)
    jac_1p5 = _measure_4x8_jacobians(runner, w_1p5, beta=BETA, k_v=0.0)
    jac_2x = _measure_4x8_jacobians(runner, w_2p0, beta=BETA, k_v=0.0)

    gain_scaling = []
    for label, g_mult, res, jac in (
        ("1.0x", 1.0, c1_native, jac_1x),
        ("1.5x", 1.5, s1p5_native, jac_1p5),
        ("2.0x", 2.0, c5_native_2x, jac_2x),
    ):
        kp = float(jac["kp_iso"])
        kd = float(jac["kd_iso"])
        seff = float(res["noise_stats"]["sigma_eff_white_equiv"])
        var_lyap = float((seff * seff) / max(2.0 * kp * (BETA + kd), 1e-12))
        gain_scaling.append({
            "label": label,
            "gain_mult": g_mult,
            "kp_iso": kp,
            "kd_iso": kd,
            "sigma_u_rms": float(res["noise_stats"]["sigma_u_rms"]),
            "lag1_rho1": float(res["noise_stats"]["lag1_autocorr_rho1"]),
            "sigma_eff": seff,
            "lyapunov_var_x_pred": var_lyap,
            "empirical_late_var_x": float(res["late_var_x"]),
        })

    # Fit log(sigma_eff) = a + gamma * log(g)
    g_arr = np.array([1.0, 1.5, 2.0])
    s_arr = np.array([x["sigma_eff"] for x in gain_scaling])
    gamma_fit = float(np.polyfit(np.log(g_arr), np.log(np.maximum(s_arr, 1e-12)), 1)[0])

    sigma_cov_1x = np.asarray(c1_native["noise_stats"]["Sigma_u"], dtype=np.float64)
    rho1_1x = float(c1_native["noise_stats"]["lag1_autocorr_rho1"])

    c2_det_2x = _eval_det_with_noise(
        W=w_2p0, gain_slope=lif_slope, starts=starts, n_intervals=n_intervals,
        noise_cov=None, rho_1=0.0, noise_scale=0.0, seed=202502,
    )
    c3_red_noise = _eval_det_with_noise(
        W=w_ep100, gain_slope=lif_slope, starts=starts, n_intervals=n_intervals,
        noise_cov=sigma_cov_1x, rho_1=rho1_1x, noise_scale=0.5, seed=202502,
    )
    c4_gain2x_matched1x = _eval_det_with_noise(
        W=w_2p0, gain_slope=lif_slope, starts=starts, n_intervals=n_intervals,
        noise_cov=sigma_cov_1x, rho_1=rho1_1x, noise_scale=1.0, seed=202502,
    )
    c6_det1x_colored = _eval_det_with_noise(
        W=w_ep100, gain_slope=lif_slope, starts=starts, n_intervals=n_intervals,
        noise_cov=sigma_cov_1x, rho_1=rho1_1x, noise_scale=1.0, seed=202502,
    )
    c6b_det1x_white = _eval_det_with_noise(
        W=w_ep100, gain_slope=lif_slope, starts=starts, n_intervals=n_intervals,
        noise_cov=sigma_cov_1x, rho_1=0.0, noise_scale=1.0, seed=202502,
    )

    ref_flags = c1_native["sustained_flags"]
    conditions = {
        "C1_frozen_L2_1p0x_native": {**c1_native, "tag": "REFERENCE"},
        "C2_det_gain_2p0x": {**c2_det_2x, "vs_C1": _mcnemar_exact(ref_flags, c2_det_2x["sustained_flags"])},
        "C3_reduced_noise_1p0x_0p5x_sigma": {**c3_red_noise, "vs_C1": _mcnemar_exact(ref_flags, c3_red_noise["sustained_flags"])},
        "C4_gain_2p0x_matched_1x_noise": {**c4_gain2x_matched1x, "vs_C1": _mcnemar_exact(ref_flags, c4_gain2x_matched1x["sustained_flags"])},
        "C5_native_spiking_gain_2p0x": {**c5_native_2x, "tag": "POSITIVE_CONTROL_NOT_AUTONOMOUS_LEARNING", "vs_C1": _mcnemar_exact(ref_flags, c5_native_2x["sustained_flags"])},
        "C6_det_1p0x_reconstructed_colored_noise": {**c6_det1x_colored, "vs_C1": _mcnemar_exact(ref_flags, c6_det1x_colored["sustained_flags"])},
        "C6b_det_1p0x_matched_white_noise": {**c6b_det1x_white, "vs_C1": _mcnemar_exact(ref_flags, c6b_det1x_white["sustained_flags"])},
    }

    if args.smoke:
        print(
            f"GAIN_NOISE_SMOKE_OK ({time.perf_counter()-t0:.1f}s) "
            f"sigma_u_rms_1x={c1_native['noise_stats']['sigma_u_rms']:.4f} rho1={rho1_1x:.3f} gamma={gamma_fit:.3f}"
        )
        return

    out = {
        "schema": "fixation_stage1_gain_noise_mechanism_v1",
        "seed_used": 2025,
        "held_out_seed_2026_touched": False,
        "k_v_autonomous_learning_and_eval": 0.0,
        "total_gpu_wall_s": float(time.perf_counter() - t0),
        "jit_equivalence_check": jit_eq,
        "calibrated_lif_slope": lif_slope,
        "w_norm_headroom_audit": {
            "w_norm_target": 1.60,
            "row_norms_1x": row_norms_1x.tolist(),
            "max_row_norm_1x": float(np.max(row_norms_1x)),
            "row_norms_1p5x_unclipped": row_norms_1p5x.tolist(),
            "row_norms_2p0x_unclipped": row_norms_2p0x.tolist(),
            "all_rows_exceed_cap_at_2p0x": bool(np.all(row_norms_2p0x > 1.60)),
        },
        "gain_noise_scaling_law": {
            "points": gain_scaling,
            "fitted_exponent_gamma": gamma_fit,
        },
        "conditions": conditions,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"GAIN_NOISE_COMPLETE ({out['total_gpu_wall_s']:.2f}s) "
        f"C1={c1_native['sustained_fixation_rate']:.2f} C2={c2_det_2x['sustained_fixation_rate']:.2f} "
        f"C3={c3_red_noise['sustained_fixation_rate']:.2f} C4={c4_gain2x_matched1x['sustained_fixation_rate']:.2f} "
        f"C5={c5_native_2x['sustained_fixation_rate']:.2f} C6={c6_det1x_colored['sustained_fixation_rate']:.2f} "
        f"C6b={c6b_det1x_white['sustained_fixation_rate']:.2f} gamma={gamma_fit:.3f}"
    )


if __name__ == "__main__":
    main()
