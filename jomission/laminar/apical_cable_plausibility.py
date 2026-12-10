"""Exact finite-volume passive Rall cable Green's functions & FIR predictor dissection."""
from __future__ import annotations

import json
import pathlib
from typing import Any

import numpy as np


def rall_analytical_voltage_profile(
    x_mm: np.ndarray,
    length_mm: float,
    x_syn_mm: float,
    diam_um: float,
    rm_kohm_cm2: float,
    ra_ohm_cm: float,
    cm_uf_cm2: float,
    freqs_hz: np.ndarray,
) -> np.ndarray:
    """Closed-form sealed-end 1D passive cable Green's function V(x, f) for unit current (1 A)."""
    x_m = np.asarray(x_mm, dtype=np.float64) * 1e-3
    L_m = float(length_mm) * 1e-3
    xs_m = float(x_syn_mm) * 1e-3
    d_m = float(diam_um) * 1e-6
    rm_ohm_m2 = float(rm_kohm_cm2) * 0.1
    ra_ohm_m = float(ra_ohm_cm) * 1e-2
    cm_f_m2 = float(cm_uf_cm2) * 1e-2

    tau_m_s = rm_ohm_m2 * cm_f_m2
    lam_dc_m = np.sqrt((d_m * rm_ohm_m2) / (4.0 * ra_ohm_m))
    r_a_per_m = (4.0 * ra_ohm_m) / (np.pi * (d_m ** 2))

    freqs = np.asarray(freqs_hz, dtype=np.float64)
    gamma = np.sqrt(1.0 + 1j * 2.0 * np.pi * freqs * tau_m_s) / lam_dc_m  # [F]

    # V(x, f) = r_a / (gamma * sinh(gamma * L)) * cosh(gamma * min(x, xs)) * cosh(gamma * (L - max(x, xs)))
    x_lo = np.minimum(x_m, xs_m)[:, None]
    x_hi = np.maximum(x_m, xs_m)[:, None]
    gL = gamma[None, :] * L_m
    num = np.cosh(gamma[None, :] * x_lo) * np.cosh(gamma[None, :] * (L_m - x_hi))
    den = gamma[None, :] * np.sinh(gL)
    return r_a_per_m * (num / den)


def solve_finite_rall_cable_return(
    length_mm: float,
    diam_um: float,
    rm_kohm_cm2: float,
    ra_ohm_cm: float,
    cm_uf_cm2: float,
    freqs_hz: np.ndarray,
    x_syn_frac: float,
    soma_diam_um: float = 0.0,
    n_seg: int = 40,
) -> dict[str, Any]:
    """Solve finite-volume passive Rall cable for transmembrane currents i_m(k, f) [n_seg, F]."""
    if n_seg < 4:
        raise ValueError("n_seg must be >= 4")
    if not (0.0 <= x_syn_frac <= 1.0):
        raise ValueError("x_syn_frac must lie in [0, 1]")

    L_m = float(length_mm) * 1e-3
    dx_m = L_m / float(n_seg)
    d_m = float(diam_um) * 1e-6
    rm_ohm_m2 = float(rm_kohm_cm2) * 0.1
    ra_ohm_m = float(ra_ohm_cm) * 1e-2
    cm_f_m2 = float(cm_uf_cm2) * 1e-2

    tau_m_s = rm_ohm_m2 * cm_f_m2
    lam_dc_mm = float(np.sqrt((d_m * rm_ohm_m2) / (4.0 * ra_ohm_m)) * 1e3)
    freqs = np.asarray(freqs_hz, dtype=np.float64)

    g_ax = np.pi * (d_m ** 2) / (4.0 * ra_ohm_m * dx_m)
    G_ax = np.zeros((n_seg, n_seg), dtype=np.complex128)
    idx = np.arange(n_seg - 1)
    G_ax[idx, idx] += g_ax
    G_ax[idx + 1, idx + 1] += g_ax
    G_ax[idx, idx + 1] -= g_ax
    G_ax[idx + 1, idx] -= g_ax

    g_mem_seg_dc = (np.pi * d_m * dx_m) / rm_ohm_m2
    g_soma_dc = (np.pi * ((float(soma_diam_um) * 1e-6) ** 2)) / rm_ohm_m2 if soma_diam_um > 0.0 else 0.0

    k_s = int(np.clip(round(float(x_syn_frac) * (n_seg - 1)), 0, n_seg - 1))
    e_inj = np.zeros(n_seg, dtype=np.complex128)
    e_inj[k_s] = 1.0

    V_xf = np.zeros((n_seg, freqs.size), dtype=np.complex128)
    im_xf = np.zeros((n_seg, freqs.size), dtype=np.complex128)
    for fi, f in enumerate(freqs):
        factor = 1.0 + 1j * 2.0 * np.pi * float(f) * tau_m_s
        y_vec = np.full(n_seg, g_mem_seg_dc * factor, dtype=np.complex128)
        y_vec[0] += g_soma_dc * factor
        A = G_ax + np.diag(y_vec)
        v = np.linalg.solve(A, e_inj)
        V_xf[:, fi] = v
        # Exact telescoping axial flux divergence: im = -(G_ax @ v), avoiding O(g_ax * V) cancellation
        flux = g_ax * np.diff(v)
        im_xf[0, fi] = flux[0]
        im_xf[1:-1, fi] = flux[1:] - flux[:-1]
        im_xf[-1, fi] = -flux[-1]

    kirchhoff_err = float(np.max(np.abs(im_xf.sum(axis=0))))
    x_mm = (np.arange(n_seg, dtype=np.float64) + 0.5) * (float(length_mm) / float(n_seg))

    lam_20 = lam_dc_mm / float(np.real(np.sqrt(1.0 + 1j * 2.0 * np.pi * 20.0 * tau_m_s)))
    lam_70 = lam_dc_mm / float(np.real(np.sqrt(1.0 + 1j * 2.0 * np.pi * 70.0 * tau_m_s)))

    # Return centroid & RMS spread of passive return current (excluding injection site when distinct)
    ret_mask = np.ones(n_seg, dtype=bool)
    ret_mask[k_s] = False
    fi_20 = int(np.argmin(np.abs(freqs - 20.0)))
    w_ret_20 = np.abs(im_xf[ret_mask, fi_20])
    x_ret_20 = x_mm[ret_mask]
    ret_centroid_20_mm = float(np.sum(w_ret_20 * x_ret_20) / max(np.sum(w_ret_20), 1e-30))
    ret_rms_20_mm = float(np.sqrt(np.sum(w_ret_20 * ((x_ret_20 - ret_centroid_20_mm) ** 2)) / max(np.sum(w_ret_20), 1e-30)))

    return {
        "x_mm": x_mm,
        "x_syn_mm": float(x_mm[k_s]),
        "k_syn": k_s,
        "V_xf": V_xf,
        "im_xf": im_xf,
        "kirchhoff_err": kirchhoff_err,
        "tau_m_ms": float(tau_m_s * 1e3),
        "lam_dc_mm": lam_dc_mm,
        "lam_20hz_mm": lam_20,
        "lam_70hz_mm": lam_70,
        "ret_centroid_20hz_mm": ret_centroid_20_mm,
        "ret_rms_spread_20hz_mm": ret_rms_20_mm,
    }


def build_cable_lfp_kernel(
    z_contacts_mm: np.ndarray,
    z_soma_mm: float,
    length_mm: float,
    diam_um: float,
    rm_kohm_cm2: float,
    ra_ohm_cm: float,
    cm_uf_cm2: float,
    freqs_hz: np.ndarray,
    x_syn_frac: float,
    soma_diam_um: float = 0.0,
    r0_mm: float = 0.10,
    sigma_s_m: float = 0.30,
    n_seg: int = 40,
    direction: float = -1.0,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Project finite-volume passive Rall cable currents to 21-contact extracellular LFP [C, F]."""
    sol = solve_finite_rall_cable_return(
        length_mm=length_mm,
        diam_um=diam_um,
        rm_kohm_cm2=rm_kohm_cm2,
        ra_ohm_cm=ra_ohm_cm,
        cm_uf_cm2=cm_uf_cm2,
        freqs_hz=freqs_hz,
        x_syn_frac=x_syn_frac,
        soma_diam_um=soma_diam_um,
        n_seg=n_seg,
    )
    z_seg_mm = float(z_soma_mm) + float(direction) * sol["x_mm"]
    z_c = np.asarray(z_contacts_mm, dtype=np.float64)[:, None]
    dist_mm = np.sqrt((z_c - z_seg_mm[None, :]) ** 2 + float(r0_mm) ** 2)
    K_vc = 1.0 / (4.0 * np.pi * float(sigma_s_m) * dist_mm)  # [C, n_seg]
    K_cf = K_vc @ sol["im_xf"]  # [C, F]
    return K_cf, sol


def dissect_raglio_fir_predictors(v2_summary_path: pathlib.Path) -> dict[str, Any]:
    """Classify all 24 (8 targets x 3 predictors) FIR cells into mechanistic predictor regimes."""
    data = json.loads(v2_summary_path.read_text(encoding="utf-8"))
    b2 = data["part_b2_currents_and_raglio"]
    rag = b2["raglio_causal_fir"]

    rows: list[dict[str, Any]] = []
    for tgt_key, pdict in rag.items():
        is_k0 = tgt_key.endswith("_k0")
        r2_rates = float(pdict["rates_only"]["r2_test"])
        for pred_key in ("rates_only", "rates_plus_syn", "rates_plus_adapt"):
            m = pdict[pred_key]
            r2 = float(m["r2_test"])
            rho = float(m["rho_test"])
            fast = float(m["fast_0_30ms_share"])
            if pred_key == "rates_only":
                regime = "SPIKE_ONLY_PREDICTION"
            elif pred_key == "rates_plus_syn":
                regime = "INSTANTANEOUS_FORWARD_RECONSTRUCTION" if is_k0 else "CAUSAL_CURRENT_PREDICTION"
            else:
                regime = "ADAPTATION_INCREMENTAL"
            rows.append({
                "target": tgt_key,
                "predictor": pred_key,
                "lag0_included": is_k0,
                "regime": regime,
                "r2_test": r2,
                "rho_test": rho,
                "fast_0_30ms_share": fast,
                "delta_r2_vs_rates": float(r2 - r2_rates) if pred_key != "rates_only" else 0.0,
                "cv_r2": float(m["cv_r2"]),
                "best_ridge_mult": float(m["best_ridge_mult"]),
            })

    summary_by_regime: dict[str, dict[str, Any]] = {}
    for reg in (
        "SPIKE_ONLY_PREDICTION",
        "CAUSAL_CURRENT_PREDICTION",
        "INSTANTANEOUS_FORWARD_RECONSTRUCTION",
        "ADAPTATION_INCREMENTAL",
    ):
        sub = [r for r in rows if r["regime"] == reg]
        r2s = [r["r2_test"] for r in sub]
        summary_by_regime[reg] = {
            "n_cells": len(sub),
            "r2_min": float(min(r2s)),
            "r2_max": float(max(r2s)),
            "delta_r2_max": float(max(r["delta_r2_vs_rates"] for r in sub)),
        }

    return {
        "n_cells_total": len(rows),
        "cells": rows,
        "summary_by_regime": summary_by_regime,
        "synthetic_positive_control": b2["synthetic_positive_control"],
    }


def run_synthetic_identity_control(seed: int = 20261210, n_bins: int = 4400, n_lags: int = 60) -> dict[str, Any]:
    """Planted-identity FIR control: y_t = 0.85 c_t + 0.15 eps_t evaluated at k0 (lag 0) vs k1 (lag >= 1)."""
    rng = np.random.default_rng(seed)
    c = np.zeros(n_bins, dtype=np.float64)
    x_unrel = rng.normal(0.0, 1.0, size=n_bins)
    for t in range(1, n_bins):
        c[t] = 0.7 * c[t - 1] + np.sqrt(1.0 - 0.7 ** 2) * rng.normal()
    eps = rng.normal(0.0, 1.0, size=n_bins)
    y = 0.85 * c + 0.15 * eps
    X = np.stack([x_unrel, c], axis=0)  # [2, T]

    def _eval(include_lag0: bool) -> dict[str, float]:
        start_lag = 0 if include_lag0 else 1
        eff_lags = n_lags if include_lag0 else (n_lags - 1)
        t_start = n_lags
        t_end = n_bins - 1
        n_total = t_end - t_start
        n_tr = int(0.60 * n_total)
        gap = n_lags  # 300 ms gap
        tr_idx = np.arange(t_start, t_start + n_tr)
        te_idx = np.arange(t_start + n_tr + gap, t_end)

        def _build(indices: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            cols = []
            for ti in indices:
                feat = []
                for lag in range(start_lag, n_lags):
                    feat.append(X[:, ti - lag])
                cols.append(np.concatenate(feat))
            return np.asarray(cols, dtype=np.float64), y[indices]

        X_tr, y_tr = _build(tr_idx)
        X_te, y_te = _build(te_idx)
        mu_x = X_tr.mean(axis=0, keepdims=True)
        sd_x = np.maximum(X_tr.std(axis=0, keepdims=True), 1e-8)
        mu_y = float(y_tr.mean())
        sd_y = max(float(y_tr.std()), 1e-8)
        Xtr_z = (X_tr - mu_x) / sd_x
        Xte_z = (X_te - mu_x) / sd_x
        ytr_z = (y_tr - mu_y) / sd_y
        yte_z = (y_te - mu_y) / sd_y

        # 5-fold temporally blocked CV
        fold_size = Xtr_z.shape[0] // 5
        alphas = (0.01, 0.1, 1.0, 10.0, 100.0)
        best_alpha = 1.0
        best_cv = -1e9
        for alpha in alphas:
            cv_scores = []
            for fk in range(5):
                v0, v1 = fk * fold_size, (fk + 1) * fold_size
                mask_tr = np.ones(Xtr_z.shape[0], dtype=bool)
                mask_tr[max(0, v0 - gap) : min(Xtr_z.shape[0], v1 + gap)] = False
                Xf_tr, yf_tr = Xtr_z[mask_tr], ytr_z[mask_tr]
                Xf_va, yf_va = Xtr_z[v0:v1], ytr_z[v0:v1]
                lam = alpha * Xf_tr.shape[1]
                w = np.linalg.solve(Xf_tr.T @ Xf_tr + lam * np.eye(Xf_tr.shape[1]), Xf_tr.T @ yf_tr)
                pred = Xf_va @ w
                ss_res = float(np.sum((yf_va - pred) ** 2))
                ss_tot = max(float(np.sum((yf_va - yf_va.mean()) ** 2)), 1e-12)
                cv_scores.append(1.0 - ss_res / ss_tot)
            mean_cv = float(np.mean(cv_scores))
            if mean_cv > best_cv:
                best_cv = mean_cv
                best_alpha = alpha

        lam = best_alpha * Xtr_z.shape[1]
        w_fin = np.linalg.solve(Xtr_z.T @ Xtr_z + lam * np.eye(Xtr_z.shape[1]), Xtr_z.T @ ytr_z)
        pred_te = Xte_z @ w_fin
        ss_res = float(np.sum((yte_z - pred_te) ** 2))
        ss_tot = max(float(np.sum((yte_z - yte_z.mean()) ** 2)), 1e-12)
        r2_test = 1.0 - ss_res / ss_tot

        w_reshaped = w_fin.reshape(eff_lags, 2)
        lag0_share = float(np.sum(w_reshaped[0] ** 2) / max(np.sum(w_reshaped ** 2), 1e-30)) if include_lag0 else 0.0
        return {
            "r2_test": float(r2_test),
            "cv_r2": float(best_cv),
            "best_alpha": float(best_alpha),
            "lag0_energy_share": lag0_share,
        }

    return {
        "k0_instantaneous_constituent": _eval(include_lag0=True),
        "k1_strictly_causal": _eval(include_lag0=False),
    }
