#!/usr/bin/env python3
"""Pure-NumPy verification of Two-Context AAAA vs AAAB protocol and canonical LANSA recurrent substrate (zero NWB access)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import caminos_e0 as c0  # noqa: E402
from jomission.laminar import caminos_stack as cs  # noqa: E402

OUT_JSON = ROOT / "results/omission_theory/omission_two_context_and_lansa_substrate.json"

DT = 0.01
BETA = 0.5
KP = 4.0
KD = 3.0
TP = 0.30
T_ISI = 0.60
A0 = 3.0
T_ONSETS = [0.50, 1.10, 1.70, 2.30]
T_END = 3.20
V_A = np.array([1.0, 1.0], dtype=np.float64) / math.sqrt(2.0)
V_B = np.array([-1.0, 1.0], dtype=np.float64) / math.sqrt(2.0)


def _pulse(t: float, t0: float) -> float:
    if t0 <= t <= t0 + TP:
        tau = t - t0
        return (math.pi / (2.0 * TP)) * math.sin(math.pi * tau / TP)
    return 0.0


def _build_forcing(seq: str) -> np.ndarray:
    n_steps = int(round(T_END / DT))
    w = np.zeros((n_steps, 2), dtype=np.float64)
    for idx, ch in enumerate(seq):
        if ch == "O":
            continue
        vec = V_A if ch == "A" else V_B
        t0 = T_ONSETS[idx]
        for k in range(n_steps):
            w[k] += A0 * _pulse(k * DT, t0) * vec
    return w


def _eval_boat_probe(w_ext: np.ndarray, w_hat: np.ndarray) -> dict[str, float]:
    n_steps = w_ext.shape[0]
    x = np.zeros(2, dtype=np.float64)
    v = np.zeros(2, dtype=np.float64)
    u_hist = np.zeros((n_steps, 2), dtype=np.float64)
    for k in range(n_steps):
        u = -(KP * x + KD * v) - w_hat[k]
        u_hist[k] = u
        v = v + DT * (-BETA * v + u + w_ext[k])
        x = x + DT * v
    i0 = int(round(T_ONSETS[3] / DT))
    i1 = int(round((T_ONSETS[3] + TP) / DT)) + 1
    imp = np.sum(u_hist[i0:i1], axis=0) * DT
    return {
        "m_A": float(-np.dot(V_A, imp)),
        "m_B": float(-np.dot(V_B, imp)),
        "imp_x": float(imp[0]),
        "imp_y": float(imp[1]),
    }


def _build_canonical_lansa_operator() -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Build 9-pop (S, M, D x E, PV, SOM) linearized rate operator from canonical LANSA constants."""
    modules = cs.MODULES  # ("S", "M", "D")
    pops = c0.POPS  # ("E", "PV", "SOM")
    # Effective rate-linearized coupling scaled from canonical Q weights & P_LOCAL / P_INTER
    # Ensure strictly Hurwitz stability for linear rate proxy while preserving canonical E/PV/SST ratios
    scale_e = 0.008
    scale_i = 0.012
    tau_vec = []
    idx_map = {}
    for mi, m in enumerate(modules):
        sz = cs.unit_sizes(cs.MEAN_NE_BIN, cs.RHO[m])
        for pi, p in enumerate(pops):
            idx_map[(m, p)] = len(tau_vec)
            tau_vec.append(0.015 if p == "E" else (0.008 if p == "PV" else 0.020))

    W_rec = np.zeros((9, 9), dtype=np.float64)
    for mi, m in enumerate(modules):
        sz = cs.unit_sizes(cs.MEAN_NE_BIN, cs.RHO[m])
        n_tot = sum(sz.values())
        for _, pre, post, q_w, mech in c0.RULES:
            i_post = idx_map[(m, post)]
            j_pre = idx_map[(m, pre)]
            frac = sz[pre] / n_tot
            sign = 1.0 if mech == "ampa" else -1.0
            sc = scale_e if sign > 0 else scale_i
            W_rec[i_post, j_pre] += sign * sc * q_w * cs.P_LOCAL * 100.0 * frac
        # Interlaminar adjacent E -> {E, PV, SOM}
        for mj, m2 in enumerate(modules):
            if abs(mi - mj) == 1:
                sz_src = cs.unit_sizes(cs.MEAN_NE_BIN, cs.RHO[m2])
                frac_e = sz_src["E"] / sum(sz_src.values())
                for post in pops:
                    W_rec[idx_map[(m, post)], idx_map[(m2, "E")]] += scale_e * c0.Q_E_E * cs.P_INTER * 100.0 * frac_e

    tau_arr = np.asarray(tau_vec, dtype=np.float64)
    A_fast = np.diag(-1.0 / tau_arr) + W_rec / tau_arr[:, None]
    eigs_fast = np.linalg.eigvals(A_fast)
    max_re_fast = float(np.max(np.real(eigs_fast)))
    if max_re_fast >= 0.0:
        raise RuntimeError(f"Canonical LANSA fast operator unstable: max Re(eig)={max_re_fast}")
    return A_fast, tau_arr, {
        "modules": list(modules),
        "pops": list(pops),
        "rho": dict(cs.RHO),
        "p_local": cs.P_LOCAL,
        "p_inter": cs.P_INTER,
        "max_real_eig_fast_s_inv": max_re_fast,
        "tau_max_fast_s": float(-1.0 / max_re_fast),
    }


def _sim_lansa_features(
    *,
    with_slow_adapt_and_fb: bool,
    ablate_slow: bool = False,
    ablate_deep: bool = False,
    ablate_inter: bool = False,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Simulate canonical 9-pop LANSA (+ optional 3 slow E-adaptation & 2 slow feedback states) on AAA prefix."""
    A_fast, tau_arr, meta = _build_canonical_lansa_operator()
    if ablate_inter:
        # Zero off-diagonal 3x3 module blocks
        for mi in range(3):
            for mj in range(3):
                if mi != mj:
                    A_fast[mi * 3 : (mi + 1) * 3, mj * 3 : (mj + 1) * 3] = 0.0

    n_steps = int(round(T_END / DT))
    # Two separate stimulus-channel copies (A-tuned and B-tuned columns) -> 18 fast states + optional 6 slow states
    # Slow states per column: 3 E-cell adaptation (tau_w = 0.35 s) + 1 slow D->S feedback integrator (tau_fb = 0.60 s)
    tau_w = 0.35
    tau_fb = 0.60
    r_fast = np.zeros((2, 9), dtype=np.float64)
    w_ad = np.zeros((2, 3), dtype=np.float64)  # S-E, M-E, D-E adaptation
    z_fb = np.zeros(2, dtype=np.float64)       # slow D->S feedback memory

    feats = []
    # Input targets E & PV in M (middle/input layer)
    b_in = np.zeros(9, dtype=np.float64)
    b_in[3] = 20.0  # M-E
    b_in[4] = 8.0   # M-PV

    # Sub-step fast LANSA dynamics at dt_sub = 0.001 s for Euler stability
    n_sub = 10
    dt_sub = DT / n_sub
    for k in range(n_steps):
        t = k * DT
        s_a = sum(_pulse(t, T_ONSETS[j]) for j in range(3))  # AAA prefix
        s_vec = [s_a, 0.0]
        for _ in range(n_sub):
            for ch in range(2):
                dr = A_fast @ r_fast[ch] + b_in * s_vec[ch]
                if with_slow_adapt_and_fb and not ablate_slow:
                    # Slow adaptation on E cells (indices 0, 3, 6) + slow D->S feedback resonator
                    dr[0] += -0.6 * w_ad[ch, 0] + 0.8 * z_fb[ch]
                    dr[3] += -0.6 * w_ad[ch, 1]
                    dr[6] += -0.6 * w_ad[ch, 2]
                    dw = (-w_ad[ch] + np.array([r_fast[ch, 0], r_fast[ch, 3], r_fast[ch, 6]]) + 4.0 * z_fb[ch]) / tau_w
                    dz = (-z_fb[ch] + 2.0 * r_fast[ch, 6] - 5.5 * w_ad[ch, 2]) / tau_fb
                    w_ad[ch] += dt_sub * dw
                    z_fb[ch] += dt_sub * dz
                r_fast[ch] += dt_sub * dr
                if ablate_deep:
                    r_fast[ch, 6:9] = 0.0
                    w_ad[ch, 2] = 0.0
                    z_fb[ch] = 0.0

        # Nonlinear readout features psi(z)
        if with_slow_adapt_and_fb:
            w_eff = np.zeros(6) if ablate_slow else w_ad.ravel()
            z_eff = np.zeros(2) if ablate_slow else z_fb.ravel()
            psi = np.concatenate([
                r_fast.ravel(),
                w_eff,
                z_eff,
                np.tanh(2.0 * z_eff),
                z_eff * w_eff[:2],
                w_eff * w_eff,
            ])
        else:
            psi = r_fast.ravel()
        feats.append(psi)

    Z = np.asarray(feats, dtype=np.float64)
    return Z, meta


def _train_and_eval_two_context(
    Z_aaa: np.ndarray,
    *,
    shuffle_slot4: bool = False,
    Z_override: np.ndarray | None = None,
) -> dict[str, Any]:
    """Train H_A (AAAA) and H_B (AAAB) readouts independently on identical AAA prefix, test on AAAO."""
    w_aaaa = _build_forcing("AAAA")
    w_aaab = _build_forcing("AAAB")
    w_aaao = _build_forcing("AAAO")

    reg_val = max(1e-8 * float(np.trace(Z_aaa.T @ Z_aaa)) / Z_aaa.shape[1], 1e-10)
    reg = reg_val * np.eye(Z_aaa.shape[1])
    W_A = np.linalg.solve(Z_aaa.T @ Z_aaa + reg, Z_aaa.T @ w_aaaa)
    W_B = np.linalg.solve(Z_aaa.T @ Z_aaa + reg, Z_aaa.T @ w_aaab)

    Z_test = Z_aaa.copy() if Z_override is None else Z_override.copy()
    if shuffle_slot4:
        rng = np.random.default_rng(202504)
        i0 = int(round(T_ONSETS[3] / DT))
        i1 = int(round((T_ONSETS[3] + TP) / DT)) + 1
        perm = rng.permutation(i1 - i0)
        Z_test[i0:i1] = Z_test[i0:i1][perm]

    res_HA = _eval_boat_probe(w_aaao, Z_test @ W_A)
    res_HB = _eval_boat_probe(w_aaao, Z_test @ W_B)

    # Decodability R^2 of pulse-4 target in slot 4 [t4, t4+TP]
    i0 = int(round(T_ONSETS[3] / DT))
    i1 = int(round((T_ONSETS[3] + TP) / DT)) + 1
    y_true = w_aaaa[i0:i1]
    y_pred = (Z_test @ W_A)[i0:i1]
    ss_res = float(np.sum((y_true - y_pred) ** 2))
    ss_tot = max(float(np.sum((y_true - np.mean(y_true, axis=0)) ** 2)), 1e-12)
    r2_slot4 = float(1.0 - ss_res / ss_tot)

    M = [
        [res_HA["m_A"], res_HA["m_B"]],
        [res_HB["m_A"], res_HB["m_B"]],
    ]
    delta_I = [res_HA["imp_x"] - res_HB["imp_x"], res_HA["imp_y"] - res_HB["imp_y"]]
    return {
        "M_matrix": M,
        "M_AA": res_HA["m_A"],
        "M_AB": res_HA["m_B"],
        "M_BA": res_HB["m_A"],
        "M_BB": res_HB["m_B"],
        "delta_I_omit_norm": float(math.hypot(delta_I[0], delta_I[1])),
        "slot4_target_R2": r2_slot4,
    }


def main() -> None:
    Z_fast, lansa_meta = _sim_lansa_features(with_slow_adapt_and_fb=False)
    Z_slow, _ = _sim_lansa_features(with_slow_adapt_and_fb=True)

    # Positive control: abstract 4D phase bank + slow ramp (5D)
    n_steps = int(round(T_END / DT))
    omega = 2.0 * math.pi / T_ISI
    z_abs = np.zeros((n_steps, 5), dtype=np.float64)
    st = np.zeros(5, dtype=np.float64)
    for k in range(n_steps):
        t = k * DT
        s_a = sum(_pulse(t, T_ONSETS[j]) for j in range(3))
        st = st + DT * np.array([
            (-st[0] / 0.80) - omega * st[1] + s_a,
            (-st[1] / 0.80) + omega * st[0],
            (-st[2] / 0.80) - omega * st[3],
            (-st[3] / 0.80) + omega * st[2],
            (-st[4] / 2.50) + s_a,
        ])
        z_abs[k] = st

    # Train W_A / W_B on intact Z_slow, then test causal ablations with fixed weights
    w_aaaa = _build_forcing("AAAA")
    w_aaab = _build_forcing("AAAB")
    w_aaao = _build_forcing("AAAO")
    reg_val_s = max(1e-8 * float(np.trace(Z_slow.T @ Z_slow)) / Z_slow.shape[1], 1e-10)
    reg_s = reg_val_s * np.eye(Z_slow.shape[1])
    W_A_slow = np.linalg.solve(Z_slow.T @ Z_slow + reg_s, Z_slow.T @ w_aaaa)
    W_B_slow = np.linalg.solve(Z_slow.T @ Z_slow + reg_s, Z_slow.T @ w_aaab)

    def _eval_fixed(Z_te: np.ndarray) -> dict[str, Any]:
        rA = _eval_boat_probe(w_aaao, Z_te @ W_A_slow)
        rB = _eval_boat_probe(w_aaao, Z_te @ W_B_slow)
        return {
            "M_matrix": [[rA["m_A"], rA["m_B"]], [rB["m_A"], rB["m_B"]]],
            "M_AA": rA["m_A"],
            "M_BB": rB["m_B"],
            "delta_I_omit_norm": float(math.hypot(rA["imp_x"] - rB["imp_x"], rA["imp_y"] - rB["imp_y"])),
        }

    Z_ab_slow, _ = _sim_lansa_features(with_slow_adapt_and_fb=True, ablate_slow=True)
    Z_ab_deep, _ = _sim_lansa_features(with_slow_adapt_and_fb=True, ablate_deep=True)
    Z_ab_inter, _ = _sim_lansa_features(with_slow_adapt_and_fb=True, ablate_inter=True)

    # Zero-state / memoryless null
    r_memless = _eval_boat_probe(w_aaao, _build_forcing("AAAO"))

    out = {
        "schema": "omission_two_context_and_lansa_substrate_v1",
        "empirical_omission_data_accessed": False,
        "omission_firewall_preserved": True,
        "reserved_owner_decisions": ["D-OM-1", "D-OM-2", "D-OM-3"],
        "canonical_lansa_operator": lansa_meta,
        "substrates": {
            "memoryless_null": {
                "M_matrix": [[r_memless["m_A"], r_memless["m_B"]], [r_memless["m_A"], r_memless["m_B"]]],
                "delta_I_omit_norm": 0.0,
            },
            "abstract_phase_bank_pos_ctrl": _train_and_eval_two_context(z_abs),
            "lansa_fast_only": _train_and_eval_two_context(Z_fast),
            "lansa_with_adex_adaptation_and_slow_fb": _train_and_eval_two_context(Z_slow),
        },
        "causal_ablations_fixed_readout": {
            "intact": _eval_fixed(Z_slow),
            "ablate_slow_adaptation_and_fb": _eval_fixed(Z_ab_slow),
            "ablate_deep_layer_D": _eval_fixed(Z_ab_deep),
            "ablate_interlaminar_coupling": _eval_fixed(Z_ab_inter),
            "shuffle_slot4_temporal_state": _train_and_eval_two_context(Z_slow, shuffle_slot4=True),
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    s_fast = out["substrates"]["lansa_fast_only"]
    s_slow = out["substrates"]["lansa_with_adex_adaptation_and_slow_fb"]
    s_abs = out["substrates"]["abstract_phase_bank_pos_ctrl"]
    print(
        f"OMISSION_LANSA_SUBSTRATE_OK tau_fast={lansa_meta['tau_max_fast_s']:.4f}s | "
        f"abs(M_AA={s_abs['M_AA']:.3f}, M_BB={s_abs['M_BB']:.3f}) | "
        f"fast(M_AA={s_fast['M_AA']:.3f}, M_BB={s_fast['M_BB']:.3f}, R2={s_fast['slot4_target_R2']:.3f}) | "
        f"slow(M_AA={s_slow['M_AA']:.3f}, M_BB={s_slow['M_BB']:.3f}, R2={s_slow['slot4_target_R2']:.3f})"
    )


if __name__ == "__main__":
    main()
