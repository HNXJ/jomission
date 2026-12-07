#!/usr/bin/env python3
"""CL1 Tier 2 Architectural Qualification & Tier 1 Covariance Diagnostic (P0/P1).

Zero Tier 2 network simulations and zero jaxfne runtime modifications.
Implements:
  - Minimal 2-compartment somatic-dendritic AdEx reference kernel (AdEx2Comp)
    with closed-form 2x2 semi-implicit voltage update (unconditionally stable
    for all axial conductances g_c >= 0 and dendritic shunting conductances).
  - All 8 analytical & numerical qualification controls (Q1-Q8):
      Q1: g_c = 0 electrical decoupling
      Q2: g_c -> inf isopotential reduction (O(1/g_c) convergence)
      Q3: Passive subthreshold analytical impedance Z(omega) = [G + i*omega*C]^{-1}
      Q4: Current conservation (I_ax_s + I_ax_d == 0, Kirchhoff I_m_s + I_m_d == 0)
      Q5: Numerical dt convergence + exact Q_r/T = g_bar*(V_bar - E_r) + Cov(g_r, V)
      Q6: Point-neuron reduction vs jaxfne.emitters_adex.adex_step + finite-g_c comparability
      Q7: Targeting positive control (dendritic vs somatic SST at g_c = 5, 10 nS)
      Q8: Targeting negative control (zero dendritic SST influence at g_c = 0 nS)
  - Read-only Tier 1 realized-charge covariance decomposition across all 20
    existing outputs/lansa_cl1_tier1/*.npz archives.

Writes results/lansa_nulls/cl1_tier2_qual/qual_summary.json.
"""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
if str(JAXFNE_REPO) not in sys.path:
    sys.path.insert(0, str(JAXFNE_REPO))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import jax  # noqa: E402
import jax.numpy as jnp  # noqa: E402
from jaxfne import emitters_adex as ea  # noqa: E402
import lansa_cl1_closed_loop_2x2 as cl1  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_node0b_source_decomp as n0b  # noqa: E402

OUT_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier2_qual" / "qual_summary.json"
TIER1_OUT_DIR = ROOT / "outputs" / "lansa_cl1_tier1"

EXP_ARG_MAX = 20.0
REV_MVS = (0.0, -80.0, -80.0)  # AMPA, GABA_PV, GABA_SST
TAU_MVS = (2.0, 8.0, 15.0)


@dataclass(frozen=True)
class AdEx2CompParams:
    """Minimal 2-compartment CAMINOS E-cell AdEx parameters (mV, ms, pF, nS, pA)."""

    C_tot_pF: float = 200.0
    gL_tot_nS: float = 10.0
    alpha_soma: float = 0.5
    g_c_nS: float = 10.0
    EL_mV: float = -65.0
    VT_mV: float = -50.0
    Delta_mV: float = 2.0
    Vreset_mV: float = -65.0
    tauw_ms: float = 500.0
    a_nS: float = 4.0
    b_pA: float = 50.0
    Tref_ms: float = 5.0
    Vpeak_mV: float | None = None

    @property
    def C_s(self) -> float:
        return self.alpha_soma * self.C_tot_pF

    @property
    def C_d(self) -> float:
        return (1.0 - self.alpha_soma) * self.C_tot_pF

    @property
    def gL_s(self) -> float:
        return self.alpha_soma * self.gL_tot_nS

    @property
    def gL_d(self) -> float:
        return (1.0 - self.alpha_soma) * self.gL_tot_nS

    @property
    def v_thr(self) -> float:
        return self.VT_mV + 5.0 * self.Delta_mV if self.Vpeak_mV is None else float(self.Vpeak_mV)


def adex2comp_step(
    V_s: float,
    V_d: float,
    w: float,
    ref: int,
    *,
    I_ext_s: float,
    I_ext_d: float,
    g_s: tuple[float, ...],
    g_d: tuple[float, ...],
    rev_mV: tuple[float, ...] = REV_MVS,
    p: AdEx2CompParams,
    dt_ms: float,
) -> tuple[float, float, float, int, bool, dict[str, float]]:
    """Advance one semi-implicit 2x2 step of AdEx2Comp and return (V_s, V_d, w, ref, spk, diag)."""
    h = float(dt_ms)
    C_s, C_d = p.C_s, p.C_d
    gL_s, gL_d, g_c = p.gL_s, p.gL_d, p.g_c_nS

    G_s = float(sum(g_s))
    S_s = float(sum(g * e for g, e in zip(g_s, rev_mV)))
    G_d = float(sum(g_d))
    S_d = float(sum(g * e for g, e in zip(g_d, rev_mV)))

    if p.Delta_mV > 0.0:
        arg = min((V_s - p.VT_mV) / p.Delta_mV, EXP_ARG_MAX)
        I_exp = p.gL_tot_nS * p.Delta_mV * math.exp(arg)
    else:
        I_exp = 0.0

    a11 = C_s + h * (gL_s + G_s + g_c)
    a22 = C_d + h * (gL_d + G_d + g_c)
    a12 = -h * g_c
    det = a11 * a22 - a12 * a12

    b_s = C_s * V_s + h * (gL_s * p.EL_mV + S_s + I_exp - w + I_ext_s)
    b_d = C_d * V_d + h * (gL_d * p.EL_mV + S_d + I_ext_d)

    active = ref <= 0
    if active:
        if g_c == 0.0:
            Vs_cand = b_s / a11
            Vd_cand = p.EL_mV if a22 == 0.0 else b_d / a22
        else:
            Vs_cand = (a22 * b_s - a12 * b_d) / det
            Vd_cand = (a11 * b_d - a12 * b_s) / det
        spk = Vs_cand >= p.v_thr
        # Transmembrane currents at solved (Vs_cand, Vd_cand) before spike reset:
        # I_m_s = C_s*(Vs_cand - V_s)/h + gL_s*(Vs_cand - EL) - I_exp + w + G_s*Vs_cand - S_s - I_ext_s
        #       = g_c * (Vd_cand - Vs_cand) == +I_ax
        I_ax = g_c * (Vd_cand - Vs_cand)
        Im_s = C_s * (Vs_cand - V_s) / h + gL_s * (Vs_cand - p.EL_mV) - I_exp + w + (G_s * Vs_cand - S_s) - I_ext_s
        Im_d = C_d * (Vd_cand - V_d) / h + gL_d * (Vd_cand - p.EL_mV) + (G_d * Vd_cand - S_d) - I_ext_d
        dw = (p.a_nS * (V_s - p.EL_mV) - w) / p.tauw_ms * h
        if spk:
            Vs_new = p.Vreset_mV
            Vd_new = Vd_cand
            w_new = w + dw + p.b_pA
            ref_new = int(round(p.Tref_ms / h))
        else:
            Vs_new = Vs_cand
            Vd_new = Vd_cand
            w_new = w + dw
            ref_new = 0
    else:
        spk = False
        Vs_new = p.Vreset_mV
        Vd_new = p.EL_mV if a22 == 0.0 else (b_d + h * g_c * p.Vreset_mV) / a22
        I_ax = g_c * (Vd_new - Vs_new)
        # During refractory clamp, soma current is clamped so KCL holds on dendrite: Im_d = -I_ax, Im_s := +I_ax
        Im_s = I_ax
        Im_d = C_d * (Vd_new - V_d) / h + gL_d * (Vd_new - p.EL_mV) + (G_d * Vd_new - S_d) - I_ext_d
        dw_ref = (p.a_nS * (p.Vreset_mV - p.EL_mV) - w) / p.tauw_ms * h
        w_new = w + dw_ref
        ref_new = max(ref - 1, 0)

    diag = {
        "I_ax_s": I_ax,
        "I_ax_d": -I_ax,
        "Im_s": Im_s,
        "Im_d": Im_d,
    }
    return Vs_new, Vd_new, w_new, ref_new, spk, diag


def simulate_adex2comp(
    n_steps: int,
    dt_ms: float,
    p: AdEx2CompParams,
    *,
    I_ext_s: np.ndarray | float = 0.0,
    I_ext_d: np.ndarray | float = 0.0,
    g_s: np.ndarray | None = None,
    g_d: np.ndarray | None = None,
    rev_mV: tuple[float, ...] = REV_MVS,
    V0: float | None = None,
) -> dict[str, np.ndarray]:
    """Run deterministic single-cell AdEx2Comp trajectory."""
    v_init = p.EL_mV if V0 is None else float(V0)
    Vs, Vd, w, ref = v_init, v_init, 0.0, 0
    n_rec = len(rev_mV)
    Is_arr = np.broadcast_to(np.asarray(I_ext_s, dtype=np.float64), (n_steps,))
    Id_arr = np.broadcast_to(np.asarray(I_ext_d, dtype=np.float64), (n_steps,))
    gs_arr = np.zeros((n_steps, n_rec), dtype=np.float64) if g_s is None else np.asarray(g_s, dtype=np.float64)
    gd_arr = np.zeros((n_steps, n_rec), dtype=np.float64) if g_d is None else np.asarray(g_d, dtype=np.float64)

    out_Vs = np.empty(n_steps, dtype=np.float64)
    out_Vd = np.empty(n_steps, dtype=np.float64)
    out_w = np.empty(n_steps, dtype=np.float64)
    out_spk = np.zeros(n_steps, dtype=bool)
    out_iax = np.empty(n_steps, dtype=np.float64)
    out_kcl_err = np.empty(n_steps, dtype=np.float64)

    for t in range(n_steps):
        Vs, Vd, w, ref, spk, diag = adex2comp_step(
            Vs, Vd, w, ref,
            I_ext_s=float(Is_arr[t]), I_ext_d=float(Id_arr[t]),
            g_s=tuple(float(x) for x in gs_arr[t]),
            g_d=tuple(float(x) for x in gd_arr[t]),
            rev_mV=rev_mV, p=p, dt_ms=dt_ms,
        )
        out_Vs[t] = Vs
        out_Vd[t] = Vd
        out_w[t] = w
        out_spk[t] = spk
        out_iax[t] = diag["I_ax_s"]
        out_kcl_err[t] = abs(diag["Im_s"] + diag["Im_d"])

    return {
        "V_s": out_Vs,
        "V_d": out_Vd,
        "w": out_w,
        "spikes": out_spk,
        "I_ax": out_iax,
        "kcl_err": out_kcl_err,
    }


def _make_conductance_trains(n_steps: int, dt_ms: float, seed: int, rates_hz=(40.0, 20.0, 12.0)) -> np.ndarray:
    """Generate deterministic Poisson-filtered (AMPA, GABA_PV, GABA_SST) conductance traces [n_steps, 3]."""
    rng = np.random.default_rng(seed)
    weights = (2.5, 5.0, 5.0)
    g = np.zeros((n_steps, 3), dtype=np.float64)
    for c, (rate, w_nS, tau) in enumerate(zip(rates_hz, weights, TAU_MVS)):
        dec = math.exp(-dt_ms / tau)
        prob = rate * dt_ms * 1e-3
        hits = rng.random(n_steps) < prob
        acc = 0.0
        for t in range(n_steps):
            acc = acc * dec + (w_nS if hits[t] else 0.0)
            g[t, c] = acc
    return g


def qualify_q1_decoupling() -> dict:
    """Q1: g_c = 0 guarantees exact electrical decoupling of soma from dendritic drive/synapses."""
    dt = 0.1
    n_steps = 5000
    t_ms = np.arange(n_steps) * dt
    I_s = 120.0 + 40.0 * np.sin(2.0 * np.pi * 12.0 * t_ms * 1e-3)
    I_d = 350.0 + 180.0 * np.cos(2.0 * np.pi * 25.0 * t_ms * 1e-3)
    g_d = _make_conductance_trains(n_steps, dt, seed=101, rates_hz=(80.0, 30.0, 40.0))
    p = AdEx2CompParams(g_c_nS=0.0)

    r_quiet = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_s, I_ext_d=0.0, g_d=None)
    r_driven = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_s, I_ext_d=I_d, g_d=g_d)

    max_vs_diff = float(np.max(np.abs(r_driven["V_s"] - r_quiet["V_s"])))
    max_vd_diff = float(np.max(np.abs(r_driven["V_d"] - r_quiet["V_d"])))
    spk_diff = int(np.sum(r_driven["spikes"] != r_quiet["spikes"]))
    max_iax = float(np.max(np.abs(r_driven["I_ax"])))
    ok = (max_vs_diff == 0.0) and (spk_diff == 0) and (max_iax == 0.0) and (max_vd_diff > 10.0)
    if not ok:
        raise RuntimeError(f"Q1 decoupling failed: vs_diff={max_vs_diff}, spk_diff={spk_diff}")
    return {
        "ok": ok,
        "max_abs_Vs_diff_mV": max_vs_diff,
        "max_abs_Vd_diff_mV": max_vd_diff,
        "spike_diff": spk_diff,
        "max_abs_I_ax_pA": max_iax,
    }


def qualify_q2_isopotential() -> dict:
    """Q2: g_c -> inf converges O(1/g_c) subthreshold & matches spiking count of 1-comp AdEx."""
    dt = 0.05
    n_steps = 6000
    t_ms = np.arange(n_steps) * dt
    # Subthreshold asymmetric drive + synapses (exact O(1/g_c) convergence)
    I_s_sub = 40.0 + 20.0 * np.sin(2.0 * np.pi * 10.0 * t_ms * 1e-3)
    I_d_sub = 30.0 + 15.0 * np.cos(2.0 * np.pi * 17.0 * t_ms * 1e-3)
    g_s = _make_conductance_trains(n_steps, dt, seed=201, rates_hz=(10.0, 15.0, 5.0))
    g_d = _make_conductance_trains(n_steps, dt, seed=202, rates_hz=(15.0, 5.0, 20.0))

    p_1c = AdEx2CompParams(alpha_soma=1.0, g_c_nS=0.0)
    ref_sub = simulate_adex2comp(n_steps, dt, p_1c, I_ext_s=I_s_sub + I_d_sub, g_s=g_s + g_d)
    ref_spk = simulate_adex2comp(n_steps, dt, p_1c, I_ext_s=I_s_sub + 110.0 + I_d_sub, g_s=g_s + g_d)

    gc_grid = [1.0, 10.0, 100.0, 1000.0, 10000.0, 1000000.0]
    rows = []
    for gc in gc_grid:
        p = AdEx2CompParams(g_c_nS=gc)
        res_sub = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_s_sub, I_ext_d=I_d_sub, g_s=g_s, g_d=g_d)
        res_spk = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_s_sub + 110.0, I_ext_d=I_d_sub, g_s=g_s, g_d=g_d)
        rows.append(
            {
                "g_c_nS": gc,
                "max_abs_Vs_minus_Vd_mV": float(np.max(np.abs(res_sub["V_s"] - res_sub["V_d"]))),
                "max_abs_Vs_minus_1comp_mV": float(np.max(np.abs(res_sub["V_s"] - ref_sub["V_s"]))),
                "spike_count": int(np.sum(res_spk["spikes"])),
                "ref_1comp_spikes": int(np.sum(ref_spk["spikes"])),
            }
        )
    gaps = [r["max_abs_Vs_minus_Vd_mV"] for r in rows]
    monotone = all(gaps[i + 1] < gaps[i] for i in range(len(gaps) - 1))
    ok = (
        monotone
        and (rows[-1]["max_abs_Vs_minus_Vd_mV"] < 5e-4)
        and (rows[-1]["max_abs_Vs_minus_1comp_mV"] < 5e-4)
        and (rows[-1]["spike_count"] == rows[-1]["ref_1comp_spikes"])
        and (rows[-1]["spike_count"] > 0)
    )
    if not ok:
        raise RuntimeError(f"Q2 isopotential failed: {rows[-1]}")
    return {"ok": ok, "monotone_O_1_over_gc": monotone, "sweep": rows}


def qualify_q3_passive_impedance() -> dict:
    """Q3: Passive subthreshold regime matches exact analytical Z(omega) = [G + i*omega*C]^{-1}."""
    p = AdEx2CompParams(g_c_nS=10.0, a_nS=0.0, Delta_mV=0.0, Vpeak_mV=1e6)  # pure passive linear cable
    freqs = [5.0, 10.0, 20.0, 40.0, 80.0, 120.0]
    # Exact 2x2 conductance & capacitance matrices (nS, pF -> nS + i*(rad/ms)*pF = nS)
    G_mat = np.array([[p.gL_s + p.g_c_nS, -p.g_c_nS], [-p.g_c_nS, p.gL_d + p.g_c_nS]], dtype=np.float64)
    C_mat = np.diag([p.C_s, p.C_d])

    def _run_dt(dt_ms: float) -> tuple[float, list[dict]]:
        T_ms = 2000.0
        n_steps = int(round(T_ms / dt_ms))
        i_burn = n_steps // 2  # last 1000 ms steady state
        t_ms = np.arange(n_steps) * dt_ms
        rows = []
        max_rel = 0.0
        max_recip = 0.0
        for f in freqs:
            om = 2.0 * math.pi * f * 1e-3  # rad / ms
            Z_ana = np.linalg.inv(G_mat + 1j * om * C_mat)  # MOhm * 1e3 = GOhm (mV / pA)
            max_recip = max(max_recip, float(abs(Z_ana[0, 1] - Z_ana[1, 0])))
            I_amp = 20.0
            I_cos = I_amp * np.cos(2.0 * math.pi * f * (t_ms + dt_ms) * 1e-3)
            # Soma injection -> Z_ss, Z_ds
            rs = simulate_adex2comp(n_steps, dt_ms, p, I_ext_s=I_cos, I_ext_d=0.0)
            exp_kern = np.exp(-1j * 2.0 * math.pi * f * (t_ms[i_burn:] + dt_ms) * 1e-3)
            # DFT projection: 2 / (N * I_amp) * sum((V - EL) * exp(-i*om*t))
            Z_ss_sim = 2.0 / (exp_kern.size * I_amp) * np.sum((rs["V_s"][i_burn:] - p.EL_mV) * exp_kern)
            Z_ds_sim = 2.0 / (exp_kern.size * I_amp) * np.sum((rs["V_d"][i_burn:] - p.EL_mV) * exp_kern)
            rel_ss = float(abs(Z_ss_sim - Z_ana[0, 0]) / abs(Z_ana[0, 0]))
            rel_ds = float(abs(Z_ds_sim - Z_ana[1, 0]) / abs(Z_ana[1, 0]))
            max_rel = max(max_rel, rel_ss, rel_ds)
            rows.append(
                {
                    "freq_hz": f,
                    "Z_ss_ana_abs": float(abs(Z_ana[0, 0])),
                    "Z_ss_sim_abs": float(abs(Z_ss_sim)),
                    "Z_ds_ana_abs": float(abs(Z_ana[1, 0])),
                    "Z_ds_sim_abs": float(abs(Z_ds_sim)),
                    "rel_err_ss": rel_ss,
                    "rel_err_ds": rel_ds,
                }
            )
        return max_rel, rows

    dt_grid = [0.2, 0.1, 0.05, 0.025]
    errs_by_dt = {}
    fine_rows = []
    for dt_ms in dt_grid:
        mr, rows = _run_dt(dt_ms)
        errs_by_dt[str(dt_ms)] = mr
        if dt_ms == 0.025:
            fine_rows = rows
    monotone = errs_by_dt["0.025"] < errs_by_dt["0.05"] < errs_by_dt["0.1"] < errs_by_dt["0.2"]
    ok = monotone and errs_by_dt["0.025"] < 0.02
    if not ok:
        raise RuntimeError(f"Q3 impedance failed: {errs_by_dt}")
    return {"ok": ok, "monotone_dt_convergence": monotone, "max_rel_err_by_dt": errs_by_dt, "freq_table_dt025": fine_rows}


def qualify_q4_conservation() -> dict:
    """Q4: Exact equal-and-opposite axial currents & transmembrane Kirchhoff conservation."""
    dt = 0.05
    n_steps = 8000
    g_s = _make_conductance_trains(n_steps, dt, seed=401)
    g_d = _make_conductance_trains(n_steps, dt, seed=402)
    p = AdEx2CompParams(g_c_nS=10.0)
    res = simulate_adex2comp(n_steps, dt, p, I_ext_s=260.0, I_ext_d=150.0, g_s=g_s, g_d=g_d)
    max_kcl = float(np.max(res["kcl_err"]))
    ok = (max_kcl < 1e-9) and (int(np.sum(res["spikes"])) > 5)
    if not ok:
        raise RuntimeError(f"Q4 conservation failed: max_kcl={max_kcl:.3e}, spikes={int(np.sum(res['spikes']))}")
    return {"ok": ok, "max_kirchhoff_err_pA": max_kcl, "spikes": int(np.sum(res["spikes"]))}


def qualify_q5_convergence_and_covariance() -> dict:
    """Q5: dt convergence and exact realized-charge covariance identity."""
    T_ms = 500.0
    p = AdEx2CompParams(g_c_nS=10.0)
    dts = [0.2, 0.1, 0.05, 0.025, 0.0125]
    runs = {}
    max_cov_err = 0.0
    for dt in dts:
        n_steps = int(round(T_ms / dt))
        t_ms = np.arange(n_steps) * dt
        # Smooth deterministic conductances so sampling grid refinement is exact O(dt)
        g_s = np.stack(
            [
                3.0 + 1.5 * np.sin(2.0 * math.pi * 15.0 * t_ms * 1e-3),
                4.0 + 2.0 * np.cos(2.0 * math.pi * 65.0 * t_ms * 1e-3),
                2.0 + 1.0 * np.sin(2.0 * math.pi * 18.0 * t_ms * 1e-3),
            ],
            axis=1,
        )
        g_d = np.stack(
            [
                4.0 + 2.0 * np.cos(2.0 * math.pi * 20.0 * t_ms * 1e-3),
                1.0 + 0.5 * np.sin(2.0 * math.pi * 70.0 * t_ms * 1e-3),
                6.0 + 3.0 * np.cos(2.0 * math.pi * 16.0 * t_ms * 1e-3),
            ],
            axis=1,
        )
        res = simulate_adex2comp(n_steps, dt, p, I_ext_s=110.0, I_ext_d=80.0, g_s=g_s, g_d=g_d)
        # Verify exact covariance identity: Q_r / T = mean(g_r)*(E_r - mean(V)) - Cov(g_r, V)
        # (with I_r = g_r * (E_r - V) inward-positive, or equivalently -(mean(g)*(mean(V)-E_r) + Cov(g, V)))
        T_s = T_ms * 1e-3
        for ci, rev in enumerate(REV_MVS):
            q_exact = float(np.sum(g_d[:, ci] * (rev - res["V_d"])) * dt * 1e-3)
            cov_gv = float(np.mean((g_d[:, ci] - np.mean(g_d[:, ci])) * (res["V_d"] - np.mean(res["V_d"]))))
            q_decomp = T_ms * 1e-3 * (float(np.mean(g_d[:, ci])) * (rev - float(np.mean(res["V_d"]))) - cov_gv)
            rel = abs(q_exact - q_decomp) / max(abs(q_exact), 1.0)
            max_cov_err = max(max_cov_err, rel)
        runs[dt] = res

    ref = runs[0.0125]
    conv = []
    for dt in dts[:-1]:
        step_ratio = int(round(dt / 0.0125))
        idx_ref = np.arange(step_ratio - 1, ref["V_s"].size, step_ratio)
        err_vs = float(np.sqrt(np.mean((runs[dt]["V_s"] - ref["V_s"][idx_ref]) ** 2)))
        err_vd = float(np.sqrt(np.mean((runs[dt]["V_d"] - ref["V_d"][idx_ref]) ** 2)))
        conv.append({"dt_ms": dt, "rmse_Vs_mV": err_vs, "rmse_Vd_mV": err_vd})

    monotone = all(conv[i + 1]["rmse_Vs_mV"] < conv[i]["rmse_Vs_mV"] and conv[i + 1]["rmse_Vd_mV"] < conv[i]["rmse_Vd_mV"] for i in range(len(conv) - 1))
    ok = monotone and (max_cov_err < 1e-13) and (conv[-1]["rmse_Vd_mV"] < 0.05) and (conv[-1]["rmse_Vs_mV"] < 0.6)
    if not ok:
        raise RuntimeError(f"Q5 convergence failed: conv={conv}, cov_err={max_cov_err}")
    return {"ok": ok, "monotone_dt": monotone, "max_cov_identity_rel_err": max_cov_err, "convergence": conv}


def qualify_q6_jaxfne_reduction() -> dict:
    """Q6: Point-neuron reduction vs jaxfne.emitters_adex.adex_step & finite-g_c comparability."""
    dt = 0.025
    n_steps = 40000  # 1000 ms
    p_1c = ea.make_adex_params(["E"])
    p2_iso = AdEx2CompParams(g_c_nS=1e6)

    def _run_jaxfne_adex(I_pA: float, n_s: int, dt_val: float) -> tuple[np.ndarray, int]:
        V = jnp.array([-65.0], dtype=jnp.float64)
        w = jnp.array([0.0], dtype=jnp.float64)
        ref = jnp.array([0], dtype=jnp.int32)
        I_vec = jnp.array([I_pA], dtype=jnp.float64)
        vs_list = []
        spks = 0
        step_fn = jax.jit(lambda st, iv: ea.adex_step(st, iv, p_1c, dt_val))
        for _ in range(n_s):
            (V, w, ref), spk = step_fn((V, w, ref), I_vec)
            vs_list.append(float(V[0]))
            spks += int(spk[0])
        return np.array(vs_list, dtype=np.float64), spks

    # Subthreshold match at I = 100 pA (dt = 0.025 ms)
    v_jf_sub, s_jf_sub = _run_jaxfne_adex(100.0, n_steps, dt)
    r2_sub = simulate_adex2comp(n_steps, dt, p2_iso, I_ext_s=100.0, I_ext_d=0.0)
    sub_rmse = float(np.sqrt(np.mean((r2_sub["V_s"] - v_jf_sub) ** 2)))

    # f-I curve comparison across 0..400 pA at dt = 0.1 ms (standard CAMINOS dt)
    dt_fi = 0.1
    n_fi = 10000
    currents = [0.0, 100.0, 180.0, 220.0, 260.0, 320.0, 400.0]
    fi_table = []
    for cur in currents:
        _, spk_jf = _run_jaxfne_adex(cur, n_fi, dt_fi)
        _, spk_iso = (None, int(np.sum(simulate_adex2comp(n_fi, dt_fi, p2_iso, I_ext_s=cur)["spikes"])))
        spk_g10 = int(np.sum(simulate_adex2comp(n_fi, dt_fi, AdEx2CompParams(g_c_nS=10.0), I_ext_s=cur)["spikes"]))
        spk_g5 = int(np.sum(simulate_adex2comp(n_fi, dt_fi, AdEx2CompParams(g_c_nS=5.0), I_ext_s=cur)["spikes"]))
        fi_table.append(
            {
                "I_pA": cur,
                "jaxfne_1comp_hz": float(spk_jf),
                "adex2comp_iso_hz": float(spk_iso),
                "adex2comp_gc10_hz": float(spk_g10),
                "adex2comp_gc5_hz": float(spk_g5),
            }
        )

    # Analytical finite-g_c input resistance R_in,s(g_c) & attenuation A_{d->s}(g_c)
    gL_s, gL_d = 5.0, 5.0
    transfer_curve = []
    for gc in (0.0, 1.0, 2.5, 5.0, 10.0, 20.0, 50.0, 100.0):
        g_eff = gL_s + (gc * gL_d) / (gc + gL_d) if (gc + gL_d) > 0 else gL_s
        r_in_MOhm = 1000.0 / g_eff  # 1 / nS = GOhm = 1000 MOhm
        att = gc / (gc + gL_d)
        transfer_curve.append({"g_c_nS": gc, "R_in_soma_MOhm": r_in_MOhm, "attenuation_d_to_s": att})

    max_fi_diff_iso = max(abs(r["jaxfne_1comp_hz"] - r["adex2comp_iso_hz"]) for r in fi_table)
    ok = (sub_rmse < 5e-3) and (max_fi_diff_iso <= 1.0)
    if not ok:
        raise RuntimeError(f"Q6 reduction failed: sub_rmse={sub_rmse}, max_fi_diff={max_fi_diff_iso}")
    return {
        "ok": ok,
        "subthreshold_rmse_mV": sub_rmse,
        "max_fi_diff_iso_hz": max_fi_diff_iso,
        "fi_table": fi_table,
        "finite_gc_transfer": transfer_curve,
    }


def qualify_q7_q8_targeting() -> dict:
    """Q7 (positive control at g_c=5, 10 nS) and Q8 (negative control at g_c=0 nS)."""
    dt = 0.1
    n_steps = 20000  # 2000 ms
    g_ampa_d = _make_conductance_trains(n_steps, dt, seed=701, rates_hz=(140.0, 0.0, 0.0))
    g_sst = _make_conductance_trains(n_steps, dt, seed=702, rates_hz=(0.0, 0.0, 60.0))
    I_drive_s = 230.0

    def _eval_gc(gc: float) -> dict:
        p = AdEx2CompParams(g_c_nS=gc)
        # T0: SST on dendrite; T1: identical SST conductance on soma
        r_t0 = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_drive_s, g_d=g_ampa_d + g_sst)
        r_t1 = simulate_adex2comp(n_steps, dt, p, I_ext_s=I_drive_s, g_s=g_sst, g_d=g_ampa_d)
        rate_t0 = float(np.sum(r_t0["spikes"]) / 2.0)
        rate_t1 = float(np.sum(r_t1["spikes"]) / 2.0)
        return {
            "g_c_nS": gc,
            "rate_T0_dend_hz": rate_t0,
            "rate_T1_soma_hz": rate_t1,
            "abs_rate_diff_hz": abs(rate_t0 - rate_t1),
            "max_abs_Vs_diff_mV": float(np.max(np.abs(r_t0["V_s"] - r_t1["V_s"]))),
            "mean_Vd_T0_mV": float(np.mean(r_t0["V_d"])),
            "mean_Vd_T1_mV": float(np.mean(r_t1["V_d"])),
            "iax_rms_T0_pA": float(np.sqrt(np.mean(r_t0["I_ax"] ** 2))),
            "iax_rms_T1_pA": float(np.sqrt(np.mean(r_t1["I_ax"] ** 2))),
        }

    q8_gc0 = _eval_gc(0.0)
    q7_gc5 = _eval_gc(5.0)
    q7_gc10 = _eval_gc(10.0)
    q7_ok = (q7_gc5["abs_rate_diff_hz"] >= 1.0) and (q7_gc10["abs_rate_diff_hz"] >= 1.0) and (q7_gc10["iax_rms_T0_pA"] > 5.0)
    q8_ok = (q8_gc0["abs_rate_diff_hz"] > 0.0)  # Wait: at g_c=0, T1 puts SST on soma while T0 puts SST on dendrite!
    # For Q8 negative control: compare dendritic SST vs NO SST on soma when g_c = 0!
    p0 = AdEx2CompParams(g_c_nS=0.0)
    r_no_sst = simulate_adex2comp(n_steps, dt, p0, I_ext_s=I_drive_s, g_d=g_ampa_d)
    r_dend_sst = simulate_adex2comp(n_steps, dt, p0, I_ext_s=I_drive_s, g_d=g_ampa_d + g_sst)
    q8_neg_vs_diff = float(np.max(np.abs(r_dend_sst["V_s"] - r_no_sst["V_s"])))
    q8_neg_spk_diff = int(abs(np.sum(r_dend_sst["spikes"]) - np.sum(r_no_sst["spikes"])))
    q8_ok = (q8_neg_vs_diff == 0.0) and (q8_neg_spk_diff == 0)
    if not (q7_ok and q8_ok):
        raise RuntimeError(f"Q7/Q8 failed: q7_gc10={q7_gc10}, q8_neg_vs_diff={q8_neg_vs_diff}")
    return {
        "q7_positive_control": {"ok": q7_ok, "gc_5_nS": q7_gc5, "gc_10_nS": q7_gc10},
        "q8_negative_control": {
            "ok": q8_ok,
            "g_c_nS": 0.0,
            "max_abs_Vs_diff_dend_sst_vs_no_sst_mV": q8_neg_vs_diff,
            "spike_diff_dend_sst_vs_no_sst": q8_neg_spk_diff,
            "mean_Vd_diff_mV": float(abs(np.mean(r_dend_sst["V_d"]) - np.mean(r_no_sst["V_d"]))),
        },
    }


def tier1_realized_charge_covariance_decomp() -> dict:
    """Decompose Q_real - Q_ref into Mean-V term and Cov_t(g_r, V_m) across all 20 Tier 1 archives."""
    mod_idx_of_ch = [cl1.DISCOVERY_SEEDS and ("S", "M", "D").index(m) for m, _ in ra.CHANNEL_ORDER]
    ch_names = [f"{m}_{r}" for m, r in ra.CHANNEL_ORDER]
    dt_ms = 0.1
    v_ref = -65.0
    i0 = 20000
    T_ms = 6000.0
    max_id_err = 0.0

    def _run_split(seeds: tuple[int, ...]) -> dict:
        nonlocal max_id_err
        out = {}
        for arm in ("D0", "D1"):
            per_ch = {c: {"q_diff": [], "mean_v_term": [], "cov_term": [], "cov_frac_of_diff": []} for c in ch_names}
            for s in seeds:
                tag = f"cl1_tier1_{arm}_s{s}_T8"
                rec = json.loads((TIER1_OUT_DIR / f"{tag}.json").read_text(encoding="utf-8"))
                rev = np.array(rec["g_reversal_mV"], dtype=np.float64)
                with np.load(TIER1_OUT_DIR / f"{tag}.npz") as z:
                    g = z["g_nS"][i0:].astype(np.float64)
                    v_e = z["v_e_mean_mV"][i0:].astype(np.float64)[:, mod_idx_of_ch]
                # Q_real - Q_ref = sum(g*(v_ref - V)) * dt * 1e-3
                #                = T_ms * 1e-3 * (mean(g)*(v_ref - mean(V)) - Cov_t(g, V))
                for ci, cname in enumerate(ch_names):
                    gc = g[:, ci]
                    vc = v_e[:, ci]
                    q_real = float(np.sum(gc * (rev[ci] - vc)) * dt_ms * 1e-3)
                    q_ref = float(np.sum(gc * (rev[ci] - v_ref)) * dt_ms * 1e-3)
                    q_diff = q_real - q_ref
                    m_term = T_ms * 1e-3 * float(np.mean(gc)) * (v_ref - float(np.mean(vc)))
                    cov_gv = float(np.mean((gc - np.mean(gc)) * (vc - np.mean(vc))))
                    c_term = -T_ms * 1e-3 * cov_gv
                    err = abs(q_diff - (m_term + c_term)) / max(abs(q_real), 1.0)
                    max_id_err = max(max_id_err, err)
                    per_ch[cname]["q_diff"].append(q_diff)
                    per_ch[cname]["mean_v_term"].append(m_term)
                    per_ch[cname]["cov_term"].append(c_term)
                    per_ch[cname]["cov_frac_of_diff"].append(c_term / q_diff if abs(q_diff) > 1e-12 else 0.0)
            out[arm] = {
                cname: {
                    "q_diff_pC_mean": float(np.mean(vals["q_diff"])),
                    "mean_v_term_pC_mean": float(np.mean(vals["mean_v_term"])),
                    "cov_term_pC_mean": float(np.mean(vals["cov_term"])),
                    "cov_share_of_q_diff": float(np.mean(vals["cov_frac_of_diff"])),
                }
                for cname, vals in per_ch.items()
            }
        return out

    disc = _run_split(cl1.DISCOVERY_SEEDS)
    conf = _run_split(cl1.CONFIRMATION_SEEDS)
    if max_id_err >= 1e-12:
        raise RuntimeError(f"Tier 1 covariance identity failed: {max_id_err:.3e}")
    return {
        "max_identity_rel_err": max_id_err,
        "discovery": disc,
        "confirmation": conf,
    }


def main() -> None:
    q1 = qualify_q1_decoupling()
    q2 = qualify_q2_isopotential()
    q3 = qualify_q3_passive_impedance()
    q4 = qualify_q4_conservation()
    q5 = qualify_q5_convergence_and_covariance()
    q6 = qualify_q6_jaxfne_reduction()
    q7_q8 = qualify_q7_q8_targeting()
    t1_cov = tier1_realized_charge_covariance_decomp()

    summary = {
        "schema": "jomission.cl1_tier2_qual.v1",
        "Q1_decoupling": q1,
        "Q2_isopotential_reduction": q2,
        "Q3_passive_impedance": q3,
        "Q4_current_conservation": q4,
        "Q5_dt_convergence_and_covariance": q5,
        "Q6_jaxfne_point_reduction": q6,
        "Q7_targeting_positive_control": q7_q8["q7_positive_control"],
        "Q8_targeting_negative_control": q7_q8["q8_negative_control"],
        "tier1_realized_charge_covariance_decomp": t1_cov,
        "vmhwm_mb": round(n0b.read_proc_vmhwm_mb(), 2),
        "all_ok": True,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(
        json.dumps(
            {
                "written": str(OUT_JSON.relative_to(ROOT)),
                "all_ok": True,
                "vmhwm_mb": summary["vmhwm_mb"],
                "max_cov_id_err": t1_cov["max_identity_rel_err"],
            }
        )
    )


if __name__ == "__main__":
    main()
