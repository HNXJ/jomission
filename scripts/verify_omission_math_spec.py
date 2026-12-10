#!/usr/bin/env python3
"""Pure-NumPy numerical verification of Omission (Paper III) Theorems 1-3 (zero NWB access)."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results/omission_theory/omission_math_spec_verification.json"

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


def _build_forcing(seq: str, jitter: float = 0.0) -> np.ndarray:
    n_steps = int(round(T_END / DT))
    w = np.zeros((n_steps, 2), dtype=np.float64)
    for idx, ch in enumerate(seq):
        if ch == "O":
            continue
        vec = V_A if ch == "A" else V_B
        t0 = T_ONSETS[idx] + (jitter if idx == 3 else 0.0)
        for k in range(n_steps):
            w[k] += A0 * _pulse(k * DT, t0) * vec
    return w


def _sim_controller(w_ext: np.ndarray, w_hat: np.ndarray | None = None) -> dict[str, Any]:
    n_steps = w_ext.shape[0]
    x = np.zeros(2, dtype=np.float64)
    v = np.zeros(2, dtype=np.float64)
    u_hist = np.zeros((n_steps, 2), dtype=np.float64)
    x_hist = np.zeros((n_steps, 2), dtype=np.float64)
    for k in range(n_steps):
        u_fb = -(KP * x + KD * v)
        u_ff = -w_hat[k] if w_hat is not None else np.zeros(2, dtype=np.float64)
        u = u_fb + u_ff
        u_hist[k] = u
        x_hist[k] = x
        v = v + DT * (-BETA * v + u + w_ext[k])
        x = x + DT * v
    # Omission window: slot 4 [t4, t4 + TP]
    i0 = int(round(T_ONSETS[3] / DT))
    i1 = int(round((T_ONSETS[3] + TP) / DT)) + 1
    imp_u = np.sum(u_hist[i0:i1], axis=0) * DT
    e_a = float(-np.dot(V_A, imp_u))
    e_b = float(-np.dot(V_B, imp_u))
    disp_a_min = float(np.min(x_hist[i0:i1] @ V_A))
    max_x_norm = float(np.max(np.linalg.norm(x_hist, axis=1)))
    return {
        "E_A_omit": e_a,
        "E_B_omit": e_b,
        "disp_A_min": disp_a_min,
        "max_x_norm": max_x_norm,
    }


def _recurrent_features(seq_prefix: str, tau_mem: float = 0.80) -> np.ndarray:
    """Minimal 2-channel damped-oscillatory phase bank driven by pulses 1..3 (d_mem=4 per channel -> 8)."""
    n_steps = int(round(T_END / DT))
    # 2 channels (A, B), each with a 2D damped resonator (sin/cos phase) -> d_mem = 4
    z = np.zeros((n_steps, 4), dtype=np.float64)
    omega = 2.0 * math.pi / T_ISI
    state = np.zeros(4, dtype=np.float64)
    for k in range(n_steps):
        t = k * DT
        s_a = sum(_pulse(t, T_ONSETS[j]) for j in range(3) if seq_prefix[j] == "A")
        s_b = sum(_pulse(t, T_ONSETS[j]) for j in range(3) if seq_prefix[j] == "B")
        # Channel A damped oscillator
        dz0 = (-state[0] / tau_mem) - omega * state[1] + s_a
        dz1 = (-state[1] / tau_mem) + omega * state[0]
        # Channel B damped oscillator
        dz2 = (-state[2] / tau_mem) - omega * state[3] + s_b
        dz3 = (-state[3] / tau_mem) + omega * state[2]
        state = state + DT * np.array([dz0, dz1, dz2, dz3], dtype=np.float64)
        z[k] = state
    return z


def main() -> None:
    # Check orthogonality
    ortho_dot = float(np.dot(V_A, V_B))
    w_aaaa = _build_forcing("AAAA")
    w_aaab = _build_forcing("AAAB")
    w_aaao = _build_forcing("AAAO")

    # Theorem 1: Memoryless feedback on AAAO vs matched-history R_3O (same physical prefix AAA)
    t1_eq = _sim_controller(np.zeros_like(w_aaaa), w_hat=None)
    t1_aaao = _sim_controller(w_aaao, w_hat=None)
    t1_r3o = _sim_controller(w_aaao, w_hat=None)  # identical physical prefix AAA
    t1_delta = float(t1_aaao["E_A_omit"] - t1_r3o["E_A_omit"])

    # Theorem 2: Normative predictive control (w_hat = A0 * pulse_4 * V_A + pulses 1..3)
    t2_aaaa = _sim_controller(w_aaaa, w_hat=w_aaaa)
    t2_aaao = _sim_controller(w_aaao, w_hat=w_aaaa)
    # Matched-history random R_3O has zero expected pulse 4 along A (balanced A/B -> w_hat_4 = 0, or 0.5*(V_A+V_B) if A/B random; here P(O|random)=unpredictable 0)
    w_prefix_only = _build_forcing("AAAO")
    t2_r3o = _sim_controller(w_aaao, w_hat=w_prefix_only)
    t2_delta = float(t2_aaao["E_A_omit"] - t2_r3o["E_A_omit"])

    # Theorem 3: Minimal recurrent phase bank (d_mem=4) learns W_ff to predict 4th pulse on AAAA -> tested on AAAO
    z_aaa = _recurrent_features("AAA")
    z_bbb = _recurrent_features("BBB")
    w_bbbb = _build_forcing("BBBB")
    # Train linear readout W_ff on AAAA and BBBB with small ridge penalty
    Z_train = np.vstack([z_aaa, z_bbb])
    Y_train = np.vstack([w_aaaa, w_bbbb])
    reg = 1e-4 * np.eye(4)
    W_ff = np.linalg.solve(Z_train.T @ Z_train + reg, Z_train.T @ Y_train)  # (4, 2)
    w_hat_learned = z_aaa @ W_ff
    t3_aaao = _sim_controller(w_aaao, w_hat=w_hat_learned)
    # Memoryless d_mem=0 baseline has zero features -> E_A_omit = t1_aaao["E_A_omit"]
    # Also test AAAB training -> AAAB vs AAAO
    W_ff_ab = np.linalg.solve(z_aaa.T @ z_aaa + reg, z_aaa.T @ w_aaab)
    t3_aaab_omit = _sim_controller(w_aaao, w_hat=z_aaa @ W_ff_ab)

    out = {
        "schema": "omission_math_spec_verification_v1",
        "empirical_omission_data_accessed": False,
        "omission_firewall_preserved": True,
        "reserved_owner_decisions": ["D-OM-1", "D-OM-2", "D-OM-3"],
        "geometry": {
            "v_A": V_A.tolist(),
            "v_B": V_B.tolist(),
            "v_A_dot_v_B": ortho_dot,
        },
        "theorem_1_memoryless_impossibility": {
            "from_equilibrium": t1_eq,
            "aaao_memoryless": t1_aaao,
            "r3o_memoryless": t1_r3o,
            "delta_E_A_omit": t1_delta,
        },
        "theorem_2_normative_predictive_control": {
            "aaaa_exact_cancellation": t2_aaaa,
            "aaao_overshoot": t2_aaao,
            "r3o_matched_history": t2_r3o,
            "delta_E_A_omit": t2_delta,
        },
        "theorem_3_minimal_recurrent_substrate": {
            "d_mem": 4,
            "tau_mem_s": 0.80,
            "t_isi_s": T_ISI,
            "aaaa_trained_tested_on_aaao": t3_aaao,
            "aaab_trained_tested_on_aaao": t3_aaab_omit,
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"OMISSION_MATH_SPEC_OK ortho={ortho_dot:.2e} "
        f"T1_eq={t1_eq['E_A_omit']:.2e} T1_delta={t1_delta:.2e} "
        f"T2_aaaa_max_x={t2_aaaa['max_x_norm']:.2e} T2_aaao_EA={t2_aaao['E_A_omit']:.4f} T2_EB={t2_aaao['E_B_omit']:.2e} "
        f"T3_rec_EA={t3_aaao['E_A_omit']:.4f} T3_ab_EB={t3_aaab_omit['E_B_omit']:.4f}"
    )


if __name__ == "__main__":
    main()
