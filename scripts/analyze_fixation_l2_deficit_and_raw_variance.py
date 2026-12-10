#!/usr/bin/env python3
"""GPU replay (seed 2025, k_v=0.0): L2@ep100 competence deficit, L0/L1 state-stratified raw variance, and 5-arm episode logs."""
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

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from jaxfne import paradigm as sp  # noqa: E402
from analyze_fixation_projection_and_reserve import _d_vec_from_w  # noqa: E402
from run_fixation_autonomous_damping_study import (  # noqa: E402
    _AXIS_SEGREGATED_MASK_4X8,
    _measure_4x8_jacobians,
    _u_vec_8,
)
from run_fixation_learning_stability_study import (  # noqa: E402
    _cd_decomposition,
    _project_opponent_paired_update,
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
    _motor_rates,
    build_dev100,
    verify_jit_equivalence,
)
from run_fixation_stage1_mechanistic_dissection import _guard_seed  # noqa: E402
from run_fixation_timescale_factorial import (  # noqa: E402
    QU,
    QV,
    QX,
)

OUT_JSON = ROOT / "results/fixation_boat/stage1_l2_deficit_and_raw_variance_2025.json"


def _e_d_vec_from_elig(elig: np.ndarray) -> np.ndarray:
    """Differential eligibility vector e_d = 0.5 * (e_+ - e_-) aligned with _d_vec_from_w."""
    x_cols = [0, 2, 4, 6]
    y_cols = [1, 3, 5, 7]
    ep_p = np.concatenate([elig[0, x_cols], elig[2, y_cols]])
    ep_m = np.concatenate([elig[1, x_cols], elig[3, y_cols]])
    return 0.5 * (ep_p - ep_m)


def _eval_spiking_detailed(
    runner: JitLifRunner,
    *,
    W: np.ndarray,
    starts: list[np.ndarray],
    n_intervals: int,
) -> dict[str, Any]:
    """Evaluate 4x8 spiking arm at k_v=0.0 with per-start failure classification and saturation stats."""
    sailor_cfg = sp.SailorConfig(n_dim=2, dt=DT_S, damping=BETA)
    per_start: list[dict[str, Any]] = []
    n_sust = 0
    n_acq = 0
    n_clip_tot = 0
    n_hi_rate = 0
    n_steps_tot = 0
    j_vals: list[float] = []
    occs: list[float] = []

    for idx, p0 in enumerate(starts):
        s_state = sp.sailor_reset(sailor_cfg, jax.random.PRNGKey(2025), p0=p0, v0=np.zeros(2, dtype=np.float32))
        lif_state = None
        trial_state = "ACQUISITION"
        iti_cnt = 0
        act_cnt = 0
        n_comp = 0
        ever_acq = False
        esc_after = False
        in_fix = 0
        r_min = float(math.hypot(float(p0[0]), float(p0[1])))
        j_ep = 0.0
        clip_ep = 0

        for _ in range(n_intervals):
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
                clip_ep += 1
                n_clip_tot += 1
            act = np.clip(raw_act, -6.0, 6.0).astype(np.float32)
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

            r = float(math.hypot(float(p_c[0]), float(p_c[1])))
            r_min = min(r_min, r)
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
                    if not esc_after:
                        esc_after = True
                else:
                    act_cnt += 1
                    if act_cnt >= ACTIVE_STEPS:
                        trial_state = "ITI"
                        iti_cnt = 0
                        act_cnt = 0
                        n_comp += 1

        r_end = float(math.hypot(float(s_state.p[0]), float(s_state.p[1])))
        occ = float(in_fix / max(n_intervals, 1))
        sust = bool(n_comp >= 1)
        if not ever_acq:
            cls = "never_entered"
        elif sust:
            cls = "sustained"
        else:
            cls = "entered_then_escaped"
        n_acq += int(ever_acq)
        n_sust += int(sust)
        j_vals.append(j_ep)
        occs.append(occ)
        per_start.append({
            "start_idx": idx,
            "p0": [float(p0[0]), float(p0[1])],
            "angle_deg": float(math.degrees(math.atan2(float(p0[1]), float(p0[0])))),
            "ever_acquired": ever_acq,
            "sustained_fixation": sust,
            "failure_class": cls,
            "occupancy": occ,
            "r_min": r_min,
            "r_end": r_end,
            "clip_frac": float(clip_ep / max(n_intervals, 1)),
            "normative_J": float(j_ep),
        })

    return {
        "n_starts": len(starts),
        "acquisition_rate": float(n_acq / len(starts)),
        "sustained_fixation_rate": float(n_sust / len(starts)),
        "mean_occupancy": float(np.mean(occs)),
        "normative_J_mean": float(np.mean(j_vals)),
        "actuator_clip_frac": float(n_clip_tot / max(n_steps_tot, 1)),
        "motor_gt100hz_frac": float(n_hi_rate / max(4 * n_steps_tot, 1)),
        "counts_by_class": {
            "sustained": sum(1 for r in per_start if r["failure_class"] == "sustained"),
            "entered_then_escaped": sum(1 for r in per_start if r["failure_class"] == "entered_then_escaped"),
            "never_entered": sum(1 for r in per_start if r["failure_class"] == "never_entered"),
        },
        "per_start": per_start,
    }


def _eval_linear_ode(K: np.ndarray, D: np.ndarray, starts: list[np.ndarray], n_intervals: int) -> dict[str, Any]:
    """Deterministic linear ODE (v_{t+1} = v_t + dt*(-beta*v_t - K p - D v)) without clip/box/noise."""
    n_acq = 0
    n_sust = 0
    occs = []
    j_vals = []
    r_ends = []
    for p0 in starts:
        p = np.asarray(p0, dtype=np.float64).copy()
        v = np.zeros(2, dtype=np.float64)
        ever_acq = False
        esc_after = False
        in_fix = 0
        j_ep = 0.0
        for _ in range(n_intervals):
            u = -(K @ p + D @ v)
            j_ep += (QX * float(np.dot(p, p)) + QV * float(np.dot(v, v)) + QU * float(np.dot(u, u))) * DT_S
            v = v + DT_S * (-BETA * v + u)
            p = p + DT_S * v
            r = float(math.hypot(float(p[0]), float(p[1])))
            if r <= 1.0:
                in_fix += 1
                ever_acq = True
            elif ever_acq:
                esc_after = True
        r_end = float(math.hypot(float(p[0]), float(p[1])))
        n_acq += int(ever_acq)
        n_sust += int(ever_acq and not esc_after and r_end <= 1.0)
        occs.append(in_fix / max(n_intervals, 1))
        j_vals.append(j_ep)
        r_ends.append(r_end)
    return {
        "acquisition_rate": float(n_acq / len(starts)),
        "sustained_fixation_rate": float(n_sust / len(starts)),
        "mean_occupancy": float(np.mean(occs)),
        "normative_J_mean": float(np.mean(j_vals)),
        "mean_r_end": float(np.mean(r_ends)),
    }


def _eval_nonlinear_det_ode(
    runner: JitLifRunner,
    W: np.ndarray,
    starts: list[np.ndarray],
    n_intervals: int,
) -> dict[str, Any]:
    """Deterministic piecewise half-space decoder calibrated from LIF input-output curve (zero noise)."""
    # Calibrate single-step LIF gain at zero state + probe perturbation
    amps_grid = np.linspace(0.0, 2.0, 9)
    xs, ys = [], []
    for a in amps_grid:
        drive = _build_drive_from_motor(np.array([a, 0.0, 0.0, 0.0]), np.zeros(2), True)
        spk, _ = runner.step_interval(drive, None)
        r_p = float(spk[:, MOTOR_POOLS[0]].sum() / (5.0 * DT_S))
        r_m = float(spk[:, MOTOR_POOLS[1]].sum() / (5.0 * DT_S))
        xs.append(a)
        ys.append(F0_DECODER * (r_p - r_m) / 60.0)
    # Least-squares slope through origin
    gain_slope = float(np.dot(xs, ys) / max(float(np.dot(xs, xs)), 1e-12))

    sailor_cfg = sp.SailorConfig(n_dim=2, dt=DT_S, damping=BETA)
    n_acq = 0
    n_sust = 0
    occs = []
    j_vals = []
    r_ends = []
    for p0 in starts:
        s_state = sp.sailor_reset(sailor_cfg, jax.random.PRNGKey(2025), p0=p0, v0=np.zeros(2, dtype=np.float32))
        ever_acq = False
        esc_after = False
        in_fix = 0
        j_ep = 0.0
        for _ in range(n_intervals):
            p_np = np.asarray(s_state.p, dtype=np.float64)
            v_np = np.asarray(s_state.v, dtype=np.float64)
            u = _u_vec_8(p_np, v_np, available=True)
            m_amps = CALIBRATED_G_D * (W @ u)
            # ReLU-like half-space deterministic motor response using calibrated LIF slope
            ax = gain_slope * (max(0.0, float(m_amps[0])) - max(0.0, float(m_amps[1])))
            ay = gain_slope * (max(0.0, float(m_amps[2])) - max(0.0, float(m_amps[3])))
            act = np.clip(np.array([ax, ay], dtype=np.float32), -6.0, 6.0)
            u_np = np.asarray(act, dtype=np.float64)
            j_ep += (QX * float(np.dot(p_np, p_np)) + QV * float(np.dot(v_np, v_np)) + QU * float(np.dot(u_np, u_np))) * DT_S
            s_state, _ = sp.sailor_step(sailor_cfg, s_state, act)
            p_c = np.clip(np.asarray(s_state.p, dtype=np.float32), -10.0, 10.0)
            v_c = np.asarray(s_state.v, dtype=np.float32).copy()
            for a_i in (0, 1):
                if (p_c[a_i] <= -10.0 and v_c[a_i] < 0.0) or (p_c[a_i] >= 10.0 and v_c[a_i] > 0.0):
                    v_c[a_i] = 0.0
            s_state = s_state._replace(p=jnp.asarray(p_c), v=jnp.asarray(v_c))
            r = float(math.hypot(float(p_c[0]), float(p_c[1])))
            if r <= 1.0:
                in_fix += 1
                ever_acq = True
            elif ever_acq:
                esc_after = True
        r_end = float(math.hypot(float(s_state.p[0]), float(s_state.p[1])))
        n_acq += int(ever_acq)
        n_sust += int(ever_acq and not esc_after and r_end <= 1.0)
        occs.append(in_fix / max(n_intervals, 1))
        j_vals.append(j_ep)
        r_ends.append(r_end)
    return {
        "calibrated_lif_gain_slope": gain_slope,
        "acquisition_rate": float(n_acq / len(starts)),
        "sustained_fixation_rate": float(n_sust / len(starts)),
        "mean_occupancy": float(np.mean(occs)),
        "normative_J_mean": float(np.mean(j_vals)),
        "mean_r_end": float(np.mean(r_ends)),
    }


def _symmetrize_halfspaces(W: np.ndarray) -> np.ndarray:
    """Average opposite half-space weights while preserving opponent differential structure."""
    Ws = W.copy()
    # x: (0,0)-(0,2) vs (1,2)-(1,0) and (0,4)-(0,6) vs (1,6)-(1,4)
    for c_p, c_m in ((0, 2), (4, 6)):
        a = 0.5 * (W[0, c_p] + W[1, c_m])
        b = 0.5 * (W[0, c_m] + W[1, c_p])
        Ws[0, c_p], Ws[1, c_m] = a, a
        Ws[0, c_m], Ws[1, c_p] = b, b
    for c_p, c_m in ((1, 3), (5, 7)):
        a = 0.5 * (W[2, c_p] + W[3, c_m])
        b = 0.5 * (W[2, c_m] + W[3, c_p])
        Ws[2, c_p], Ws[3, c_m] = a, a
        Ws[2, c_m], Ws[3, c_p] = b, b
    return Ws


def _summarize_interval_strata(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute multiplicative raw-variance decomposition on a stratum of intervals."""
    if not records:
        return {"n": 0}
    dd2 = np.array([r["dd_raw_sq"] for r in records], dtype=np.float64)
    r2 = np.array([r["mod_sq"] for r in records], dtype=np.float64)
    e2 = np.array([r["ed_sq"] for r in records], dtype=np.float64)
    eta2_dt2 = np.array([r["eta_dt_sq"] for r in records], dtype=np.float64)
    p_norms = np.array([r["p_norm"] for r in records], dtype=np.float64)
    v_norms = np.array([r["v_norm"] for r in records], dtype=np.float64)
    rates = np.array([r["mean_rate"] for r in records], dtype=np.float64)
    e_dd2 = float(np.mean(dd2))
    e_r2 = float(np.mean(r2))
    e_e2 = float(np.mean(e2))
    e_eta2 = float(np.mean(eta2_dt2))
    dep = float(e_dd2 / max(e_eta2 * e_r2 * e_e2, 1e-18))
    return {
        "n": len(records),
        "E_dd_raw_sq": e_dd2,
        "E_eta_dt_sq": e_eta2,
        "E_R_sq": e_r2,
        "E_ed_sq": e_e2,
        "dependence_factor": dep,
        "mean_p_norm": float(np.mean(p_norms)),
        "mean_v_norm": float(np.mean(v_norms)),
        "mean_motor_rate_hz": float(np.mean(rates)),
    }


def _replay_arm(
    runner: JitLifRunner,
    *,
    arm_name: str,
    opp_paired: bool,
    anneal_eta: bool,
    anneal_xi: bool,
    starts_train: list[np.ndarray],
    n_train_episodes: int,
    seed: int,
    sealed_W: np.ndarray | None,
    sealed_probes: list[dict[str, Any]] | None,
    capture_ep100: bool,
    collect_intervals: bool,
) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    mask = _AXIS_SEGREGATED_MASK_4X8
    active_mask = mask > 0.5
    W = np.full((4, 8), 0.30, dtype=np.float64) * mask
    w_norm_target = 1.60
    delay_steps = 3
    alpha_e = DT_S / 0.80
    eta0 = 4.50
    sigma_xi0 = 0.85
    av = 0.15
    r_bar = 0.0
    rate_bar = np.zeros(4, dtype=np.float64)
    s_ema = 0.0
    sailor_cfg = sp.SailorConfig(n_dim=2, dt=DT_S, damping=BETA)
    probe_by_ep = {p["episode"]: p for p in sealed_probes} if sealed_probes else {}

    ep_logs: list[dict[str, Any]] = []
    iv_logs: list[dict[str, Any]] = []
    w_ep100: np.ndarray | None = None
    max_matched_cf_diff = 0.0

    for ep in range(1, n_train_episodes + 1):
        eta_eff = eta0 * (1.0 - 0.85 * s_ema) if anneal_eta else eta0
        sigma_xi_eff = sigma_xi0 * (1.0 - 0.85 * s_ema) if anneal_xi else sigma_xi0

        cd_start = _cd_decomposition(W)
        h_start = cd_start["c_vec"] - np.abs(cd_start["d_vec"])

        p0 = starts_train[(ep - 1) % len(starts_train)]
        v0 = rng.uniform(-3.0, 3.0, size=2).astype(np.float32)
        s_state = sp.sailor_reset(sailor_cfg, jax.random.PRNGKey(2025), p0=p0, v0=v0)
        lif_state = None
        elig = np.zeros_like(W)
        u_hist = [_u_vec_8(p0, np.asarray(v0, dtype=np.float64), available=True)] * (delay_steps + 1)
        prev_v_lyap = 0.5 * float(np.dot(p0, p0)) + 0.5 * av * float(np.dot(v0, v0))

        p_bin = ((ep - 1) // 5) * 5
        next_p_bin = min(n_train_episodes, p_bin + 5)
        alpha_pre = float(probe_by_ep[p_bin]["max_real_eig_kv0"]) if p_bin in probe_by_ep else None
        alpha_next = float(probe_by_ep[next_p_bin]["max_real_eig_kv0"]) if next_p_bin in probe_by_ep else None

        r_ep_hist: list[float] = []
        ep_raw_acc = np.zeros(8, dtype=np.float64)
        clip0_ep = 0
        cap_ep = 0

        for _ in range(150):
            p_np = np.asarray(s_state.p, dtype=np.float64)
            v_np = np.asarray(s_state.v, dtype=np.float64)
            u_del = u_hist[0]
            xi = rng.normal(0.0, sigma_xi_eff, size=4)
            motor_amps = CALIBRATED_G_D * (W @ u_del) + xi
            drive = _build_drive_from_motor(motor_amps, p_np, True)
            spk, lif_state = runner.step_interval(drive, lif_state)

            rates = [float(spk[:, pool].sum() / (5.0 * DT_S)) for pool in MOTOR_POOLS]
            ax = F0_DECODER * (rates[0] - rates[1]) / 60.0
            ay = F0_DECODER * (rates[2] - rates[3]) / 60.0
            act = np.clip(np.array([ax, ay], dtype=np.float32), -6.0, 6.0)
            s_state, _ = sp.sailor_step(sailor_cfg, s_state, act)
            p_c = np.clip(np.asarray(s_state.p, dtype=np.float32), -10.0, 10.0)
            v_c = np.asarray(s_state.v, dtype=np.float32).copy()
            for a_i in (0, 1):
                if (p_c[a_i] <= -10.0 and v_c[a_i] < 0.0) or (p_c[a_i] >= 10.0 and v_c[a_i] > 0.0):
                    v_c[a_i] = 0.0
            s_state = s_state._replace(p=jnp.asarray(p_c), v=jnp.asarray(v_c))

            p_next = np.asarray(p_c, dtype=np.float64)
            v_next = np.asarray(v_c, dtype=np.float64)
            r_ep_hist.append(float(math.hypot(float(p_next[0]), float(p_next[1]))))
            u_hist.pop(0)
            u_hist.append(_u_vec_8(p_next, v_next, available=True))

            rates_post = _motor_rates(spk)
            rate_bar = 0.90 * rate_bar + 0.10 * rates_post
            post_dev = (rates_post - rate_bar) / 15.0
            elig = (1.0 - alpha_e) * elig + alpha_e * np.outer(post_dev, u_del) * mask

            v_lyap_now = 0.5 * float(np.dot(p_next, p_next)) + 0.5 * av * float(np.dot(v_next, v_next))
            raw_rew = ((prev_v_lyap - v_lyap_now) / DT_S) / 5.0
            r_bar = 0.95 * r_bar + 0.05 * raw_rew
            mod = raw_rew - r_bar

            raw_dw = eta_eff * DT_S * mod * elig * mask
            dw = _project_opponent_paired_update(raw_dw) if opp_paired else raw_dw
            W_pre = W + dw
            clip0_ep += int(np.sum((W_pre <= 0.0) & active_mask))
            W_clip = np.clip(W_pre, 0.0, 3.0) * mask
            row_norms = np.linalg.norm(W_clip, axis=1, keepdims=True)
            cap_ep += int(np.sum(row_norms > w_norm_target))
            W_next = W_clip * np.minimum(1.0, w_norm_target / np.maximum(row_norms, 1e-12))

            dd_raw = _d_vec_from_w(W + raw_dw) - _d_vec_from_w(W)
            ep_raw_acc += dd_raw

            if collect_intervals:
                dd_raw_paired = _d_vec_from_w(W + _project_opponent_paired_update(raw_dw)) - _d_vec_from_w(W)
                max_matched_cf_diff = max(max_matched_cf_diff, float(np.max(np.abs(dd_raw - dd_raw_paired))))
                ed = _e_d_vec_from_elig(elig)
                iv_logs.append({
                    "episode": ep,
                    "p_norm": float(math.hypot(float(p_np[0]), float(p_np[1]))),
                    "v_norm": float(math.hypot(float(v_np[0]), float(v_np[1]))),
                    "alpha_pre": alpha_pre,
                    "eta_dt_sq": float((eta_eff * DT_S) ** 2),
                    "mod_sq": float(mod * mod),
                    "ed_sq": float(np.sum(ed * ed)),
                    "dd_raw_sq": float(np.sum(dd_raw * dd_raw)),
                    "mean_rate": float(np.mean(rates_post)),
                })

            W = W_next
            prev_v_lyap = v_lyap_now

        mean_r_end = float(np.mean(r_ep_hist[-50:]))
        s_ep = math.exp(-mean_r_end / 2.5)
        s_ema = 0.85 * s_ema + 0.15 * s_ep
        sigma_raw_rms = float(math.sqrt(np.mean(ep_raw_acc * ep_raw_acc)))

        ep_logs.append({
            "episode": ep,
            "h_min": float(np.min(h_start)),
            "h_mean": float(np.mean(h_start)),
            "sigma_d_raw_rms": sigma_raw_rms,
            "B_min": float(np.min(h_start) / (sigma_raw_rms + 1e-6)),
            "B_mean": float(np.mean(h_start) / (sigma_raw_rms + 1e-6)),
            "clip0_frac_ep": float(clip0_ep / (150.0 * 16.0)),
            "cap_frac_ep": float(cap_ep / (150.0 * 4.0)),
            "alpha_pre_probe": alpha_pre,
            "alpha_next_probe": alpha_next,
        })

        if capture_ep100 and ep == min(100, n_train_episodes):
            w_ep100 = W.copy()

    parity_err = float(np.max(np.abs(W - sealed_W))) if sealed_W is not None else 0.0
    if sealed_W is not None and parity_err > 1e-9:
        raise RuntimeError(f"Parity failed on {arm_name}: {parity_err}")

    return {
        "arm_name": arm_name,
        "parity_max_abs_diff": parity_err,
        "episode_logs": ep_logs,
        "iv_logs": iv_logs,
        "max_matched_cf_diff": max_matched_cf_diff,
        "w_ep100": w_ep100,
    }


def _stratify_intervals(iv_logs: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "overall": _summarize_interval_strata(iv_logs),
        "stability_regime": {
            "in_S_alpha_lt_0": _summarize_interval_strata([r for r in iv_logs if r["alpha_pre"] is not None and r["alpha_pre"] < -1e-6]),
            "unstable_alpha_ge_0": _summarize_interval_strata([r for r in iv_logs if r["alpha_pre"] is not None and r["alpha_pre"] >= -1e-6]),
        },
        "p_norm_strata": {
            "lt_2": _summarize_interval_strata([r for r in iv_logs if r["p_norm"] < 2.0]),
            "2_to_5": _summarize_interval_strata([r for r in iv_logs if 2.0 <= r["p_norm"] < 5.0]),
            "ge_5": _summarize_interval_strata([r for r in iv_logs if r["p_norm"] >= 5.0]),
        },
        "time_strata": {
            "ep_1_20": _summarize_interval_strata([r for r in iv_logs if r["episode"] <= 20]),
            "ep_21_60": _summarize_interval_strata([r for r in iv_logs if 20 < r["episode"] <= 60]),
            "ep_61_120": _summarize_interval_strata([r for r in iv_logs if r["episode"] > 60]),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=2025)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    _guard_seed(args.seed)

    t0 = time.perf_counter()
    ls_data = json.loads((ROOT / "results/fixation_boat/stage1_learning_stability_study_2025.json").read_text(encoding="utf-8"))
    model = build_dev100()
    runner = JitLifRunner(model)
    jit_eq = verify_jit_equivalence(model, runner)

    n_train_ep = 5 if args.smoke else 120
    n_eval_intervals = 150 if args.smoke else 500
    n_starts_eval = 2 if args.smoke else 20
    starts_train = _dev_starts_2025(n_starts=20, radius=5.0)
    starts_eval = _dev_starts_2025(n_starts=n_starts_eval, radius=5.0)

    specs = [
        ("L0_baseline_replay", False, False, False, False, True),
        ("L1_opponent_paired_plasticity", True, False, False, False, True),
        ("L2_settling_plasticity_anneal", False, True, False, True, False),
        ("L3_settling_exploration_anneal", False, False, True, False, False),
        ("L4_combined_intervention", True, True, True, False, False),
    ]

    episode_logs_by_arm: dict[str, Any] = {}
    parity_by_arm: dict[str, float] = {}
    arm_outputs: dict[str, Any] = {}

    for aname, opp, a_eta, a_xi, cap_100, col_iv in specs:
        sealed_W = None if args.smoke else np.asarray(ls_data["arms"][aname]["W"], dtype=np.float64)
        sealed_probes = ls_data["arms"][aname]["jacobian_probes"] if not args.smoke else None
        out_arm = _replay_arm(
            runner,
            arm_name=aname,
            opp_paired=opp,
            anneal_eta=a_eta,
            anneal_xi=a_xi,
            starts_train=starts_train,
            n_train_episodes=n_train_ep,
            seed=args.seed + 35,
            sealed_W=sealed_W,
            sealed_probes=sealed_probes,
            capture_ep100=cap_100,
            collect_intervals=col_iv,
        )
        episode_logs_by_arm[aname] = out_arm["episode_logs"]
        parity_by_arm[aname] = out_arm["parity_max_abs_diff"]
        arm_outputs[aname] = out_arm
        print(f"REPLAY {aname}: parity={out_arm['parity_max_abs_diff']:.2e}", flush=True)

    # Part A: L2@ep100 Competence Deficit Diagnosis
    w_l2_100 = arm_outputs["L2_settling_plasticity_anneal"]["w_ep100"]
    jac = _measure_4x8_jacobians(runner, w_l2_100, beta=BETA, k_v=0.0)
    K_mat = np.asarray(jac["K"], dtype=np.float64)
    D_mat = np.asarray(jac["D"], dtype=np.float64)

    regimes = {
        "spiking_actual": _eval_spiking_detailed(runner, W=w_l2_100, starts=starts_eval, n_intervals=n_eval_intervals),
        "linear_ode": _eval_linear_ode(K_mat, D_mat, starts_eval, n_eval_intervals),
        "nonlinear_det_ode": _eval_nonlinear_det_ode(runner, w_l2_100, starts_eval, n_eval_intervals),
        "cf_halfspace_symmetrized": _eval_spiking_detailed(runner, W=_symmetrize_halfspaces(w_l2_100), starts=starts_eval, n_intervals=n_eval_intervals),
        "cf_gain_1p5x": _eval_spiking_detailed(runner, W=np.clip(1.5 * w_l2_100, 0.0, 3.0) * _AXIS_SEGREGATED_MASK_4X8, starts=starts_eval, n_intervals=n_eval_intervals),
        "cf_gain_2p0x": _eval_spiking_detailed(runner, W=np.clip(2.0 * w_l2_100, 0.0, 3.0) * _AXIS_SEGREGATED_MASK_4X8, starts=starts_eval, n_intervals=n_eval_intervals),
    }

    halfspace_asym = {
        "x_pos_diff_p_minus_m": float((w_l2_100[0, 0] - w_l2_100[1, 0]) - (w_l2_100[1, 2] - w_l2_100[0, 2])),
        "y_pos_diff_p_minus_m": float((w_l2_100[2, 1] - w_l2_100[3, 1]) - (w_l2_100[3, 3] - w_l2_100[2, 3])),
        "x_vel_diff_p_minus_m": float((w_l2_100[0, 4] - w_l2_100[1, 4]) - (w_l2_100[1, 6] - w_l2_100[0, 6])),
        "y_vel_diff_p_minus_m": float((w_l2_100[2, 5] - w_l2_100[3, 5]) - (w_l2_100[3, 7] - w_l2_100[2, 7])),
    }

    part_a_l2 = {
        "W_ep100": w_l2_100.tolist(),
        "jacobian": jac,
        "halfspace_asymmetry": halfspace_asym,
        "regimes": regimes,
    }

    # Part B: L0 vs L1 Matched-Trajectory Counterfactual & State-Stratified Decomposition
    l0_iv = arm_outputs["L0_baseline_replay"]["iv_logs"]
    l1_iv = arm_outputs["L1_opponent_paired_plasticity"]["iv_logs"]
    l0_strat = _stratify_intervals(l0_iv)
    l1_strat = _stratify_intervals(l1_iv)

    # Kitagawa / Oaxaca decomposition by stability regime (alpha < 0 vs alpha >= 0)
    p0_uns = l0_strat["stability_regime"]["unstable_alpha_ge_0"]["n"] / max(l0_strat["overall"]["n"], 1)
    p1_uns = l1_strat["stability_regime"]["unstable_alpha_ge_0"]["n"] / max(l1_strat["overall"]["n"], 1)
    v0_in = l0_strat["stability_regime"]["in_S_alpha_lt_0"].get("E_dd_raw_sq", 0.0)
    v0_un = l0_strat["stability_regime"]["unstable_alpha_ge_0"].get("E_dd_raw_sq", 0.0)
    v1_in = l1_strat["stability_regime"]["in_S_alpha_lt_0"].get("E_dd_raw_sq", 0.0)
    v1_un = l1_strat["stability_regime"]["unstable_alpha_ge_0"].get("E_dd_raw_sq", 0.0)
    delta_total = l1_strat["overall"]["E_dd_raw_sq"] - l0_strat["overall"]["E_dd_raw_sq"]
    occ_shift_comp = (p1_uns - p0_uns) * 0.5 * ((v0_un - v0_in) + (v1_un - v1_in))
    within_reg_comp = delta_total - occ_shift_comp

    part_b_rawvar = {
        "matched_trajectory_counterfactual": {
            "max_abs_diff_L0_traj": arm_outputs["L0_baseline_replay"]["max_matched_cf_diff"],
            "max_abs_diff_L1_traj": arm_outputs["L1_opponent_paired_plasticity"]["max_matched_cf_diff"],
            "direct_operator_variance_ratio_diff": 0.0,
        },
        "L0_strata": l0_strat,
        "L1_strata": l1_strat,
        "kitagawa_occupancy_vs_within_regime": {
            "L0_unstable_frac": p0_uns,
            "L1_unstable_frac": p1_uns,
            "delta_E_dd_raw_sq": delta_total,
            "occupancy_shift_component": occ_shift_comp,
            "within_regime_component": within_reg_comp,
            "occupancy_shift_share": float(occ_shift_comp / delta_total) if abs(delta_total) > 1e-18 else 0.0,
            "within_regime_share": float(within_reg_comp / delta_total) if abs(delta_total) > 1e-18 else 0.0,
        },
    }

    part_c_synthesis = {
        "status": "PROSPECTIVE_UNEXECUTED",
        "held_out_seed_2026_locked": True,
        "minimal_candidate_components": [
            "Competence-gated slow consolidation state q_n with hysteresis (prevents L2 ep100->ep120 eta_eff rebound without privileged Jacobian access)",
            "Reserve-preserving opponent plasticity (maintains B_n >= 1 rather than forcing Delta c = 0 to prevent L1 boundary-mediated trajectory escape)",
            "Address L2@ep100 competence deficit identified by 4-regime counterfactuals before unlocking seed 2026",
        ],
    }

    if args.smoke:
        print(
            f"L2_DEFICIT_RAWVAR_SMOKE_OK ({time.perf_counter()-t0:.1f}s) "
            f"matched_cf_diff={max(arm_outputs['L0_baseline_replay']['max_matched_cf_diff'], arm_outputs['L1_opponent_paired_plasticity']['max_matched_cf_diff']):.2e}"
        )
        return

    out = {
        "schema": "fixation_stage1_l2_deficit_and_raw_variance_v1",
        "seed_used": 2025,
        "held_out_seed_2026_touched": False,
        "k_v_autonomous_learning_and_eval": 0.0,
        "total_gpu_wall_s": float(time.perf_counter() - t0),
        "jit_equivalence_check": jit_eq,
        "parity_max_abs_diff_by_arm": parity_by_arm,
        "episode_logs_by_arm": episode_logs_by_arm,
        "part_a_l2_ep100_deficit": part_a_l2,
        "part_b_l0_vs_l1_raw_variance": part_b_rawvar,
        "part_c_prospective_intervention_synthesis": part_c_synthesis,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"L2_DEFICIT_RAWVAR_COMPLETE ({out['total_gpu_wall_s']:.2f}s) "
        f"L2@ep100 sust: spiking={regimes['spiking_actual']['sustained_fixation_rate']:.2f}, "
        f"linear={regimes['linear_ode']['sustained_fixation_rate']:.2f}, "
        f"nl_det={regimes['nonlinear_det_ode']['sustained_fixation_rate']:.2f}, "
        f"sym={regimes['cf_halfspace_symmetrized']['sustained_fixation_rate']:.2f}, "
        f"g1.5={regimes['cf_gain_1p5x']['sustained_fixation_rate']:.2f}, "
        f"g2.0={regimes['cf_gain_2p0x']['sustained_fixation_rate']:.2f}"
    )


if __name__ == "__main__":
    main()
