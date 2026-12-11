#!/usr/bin/env python3
"""GPU mechanistic package:
1. EPH-1 physiological scale & finite-disc macrocolumn scaling
2. Layer-specific recurrence dissection (L0..L5) with separated band observables & signed 4-comp LFP
3. Normalized spike divergence vs. matched generic weak-current noise & open-loop matching audit
4. Adaptive HDP-with-EPH (alpha_train = 0, 1, 10) vs. acute removal/restoration/replay
"""
from __future__ import annotations

import inspect
import json
import pathlib
import sys
import time
from typing import Any

import jax
import numpy as np
from scipy import signal

ROOT = pathlib.Path(__file__).resolve().parents[1]
JAXFNE_REPO = pathlib.Path("/mnt/d/repos/jaxfne")
for _p in (str(ROOT), str(JAXFNE_REPO)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from jomission.laminar import emergence_adex as em  # noqa: E402
from jomission.laminar import endogenous_covariance as ec  # noqa: E402
from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402

_YD = json.loads(em.PROTO_PATH.read_text(encoding="utf-8"))
CHANNELS = np.asarray(_YD["axes"]["bin_center_rel_L4"], dtype=np.float64)
FREQS = np.asarray(_YD["axes"]["freq_hz"], dtype=np.float64)
PROTO = np.asarray(_YD["Y"], dtype=np.float64).mean(axis=2)
CHANNEL_ORDER = (
    ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
    ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
    ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
)

B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
TGT_AB = PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = PROTO[:, B_GM40].mean(axis=1)
IDX_S = int(np.argmin(np.abs(CHANNELS - (-0.40))))
IDX_D = int(np.argmin(np.abs(CHANNELS - 0.30)))

OUT_JSON = ROOT / "results" / "lansa_divergence" / "layer_recurrence_and_ephaptic_controls_v1.json"

LAYER_ARMS: dict[str, dict[str, Any]] = {
    "L0_baseline": {"mode": "baseline", "ext_hz": {"S": 1200.0, "M": 1200.0, "D": 1200.0}},
    "L1_S_only": {"mode": "S_only", "ext_hz": {"S": 750.0, "M": 1200.0, "D": 1200.0}},
    "L2_M_only": {"mode": "M_only", "ext_hz": {"S": 1200.0, "M": 750.0, "D": 1200.0}},
    "L3_D_only": {"mode": "D_only", "ext_hz": {"S": 1200.0, "M": 1200.0, "D": 750.0}},
    "L4_interlaminar_only": {"mode": "inter_only", "ext_hz": {"S": 1050.0, "M": 1050.0, "D": 1050.0}},
    "L5_global_R4": {"mode": "global", "ext_hz": {"S": 750.0, "M": 750.0, "D": 750.0}},
}


def _assert_runtime_and_anti_leakage() -> None:
    if jax.default_backend() != "gpu":
        raise RuntimeError(f"Expected GPU backend, got {jax.default_backend()}")
    src = inspect.getsource(ec.train_hdp_with_ephaptic)
    for forbidden in ("PROTO", "r_ab", "r_gm", "welch", "evaluate_blind_spectra"):
        if forbidden in src:
            raise RuntimeError(f"Anti-leakage violation: {forbidden!r} found in train_hdp_with_ephaptic")


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - a.mean()
    bc = b - b.mean()
    den = float(np.sqrt(np.sum(ac ** 2) * np.sum(bc ** 2)))
    return 0.0 if den < 1e-30 else float(np.sum(ac * bc) / den)


def _score_power_map(P_raw: np.ndarray) -> dict[str, float]:
    P = np.maximum(P_raw, 0.0)
    ds_ab = float(P[IDX_D, B_AB].mean() / max(P[IDX_S, B_AB].mean(), 1e-30))
    mu = P.mean(axis=0, keepdims=True)
    sd = np.maximum(P.std(axis=0, keepdims=True), 1e-12)
    R = (P - mu) / sd
    return {
        "r_ab": _pearson(R[:, B_AB].mean(axis=1), TGT_AB),
        "r_gm40": _pearson(R[:, B_GM40].mean(axis=1), TGT_GM40),
        "ds_ab": ds_ab,
    }


def _mean_sd(vals: list[float]) -> dict[str, float]:
    arr = np.asarray(vals, dtype=np.float64)
    return {
        "mean": float(np.mean(arr)),
        "sd": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
    }


def _e_layer_masks(spec: dict[str, Any]) -> np.ndarray:
    masks = np.zeros((3, spec["n_total"]), dtype=np.float32)
    for li, lay in enumerate(em.LAYERS):
        masks[li, spec["pop_slices"][f"{lay}_E"]] = 1.0
    return masks


def _ext_lambda_vec(spec: dict[str, Any], ext_hz: dict[str, float], dt_ms: float) -> np.ndarray:
    return np.asarray([ext_hz[lay] * (dt_ms / 1000.0) for lay in spec["neuron_layer"]], dtype=np.float64)


def _scale_weights_by_layer_arm(spec: dict[str, Any], mode: str) -> np.ndarray:
    w = spec["edge_weight_nS"].copy()
    is_inh = spec["block_is_inh"][spec["edge_block"]]
    nlay = spec["neuron_layer"]
    pre = spec["edge_pre"]
    post = spec["edge_post"]
    for ei in range(w.size):
        lp = nlay[int(pre[ei])]
        lq = nlay[int(post[ei])]
        boost = False
        if mode == "global":
            boost = True
        elif mode == "S_only":
            boost = (lp == "S") and (lq == "S")
        elif mode == "M_only":
            boost = (lp == "M") and (lq == "M")
        elif mode == "D_only":
            boost = (lp == "D") and (lq == "D")
        elif mode == "inter_only":
            boost = lp != lq
        if boost:
            w[ei] *= 4.0 if is_inh[ei] else 8.0
    return w


def _evaluate_run(
    spec: dict[str, Any],
    w_trained: np.ndarray,
    *,
    ext_hz: dict[str, float],
    alpha_eph: float,
    seed: int,
    pop_data: dict[str, dict[str, Any]],
    n_per_layer: int = 50,
    duration_s: float = 8.0,
    discard_ms: int = 2000,
    dt_ms: float = 0.2,
    q_replay: np.ndarray | None = None,
    record_q: bool = False,
    generic_noise_rms_pA: np.ndarray | None = None,
    compute_signed_lfp: bool = True,
) -> dict[str, Any]:
    n_steps = int(round((duration_s * 1000.0) / dt_ms))
    ext_delay_steps = int(round(em.DELAY_MS / dt_ms))
    delays = np.full(spec["edge_pre"].size, ext_delay_steps, dtype=np.int32)
    sample_e_idx = np.concatenate([
        np.arange(
            spec["pop_slices"][f"{lay}_E"].start,
            spec["pop_slices"][f"{lay}_E"].start + n_per_layer,
            dtype=np.int32,
        )
        for lay in em.LAYERS
    ])
    eph_ops = ec.build_eph1_operators_for_emergence_spec(spec, float(alpha_eph))
    lam_vec = _ext_lambda_vec(spec, ext_hz, dt_ms)

    sim = ec.simulate_adex_with_ephaptic_and_currents(
        spec["params"],
        n_steps=n_steps,
        dt_ms=dt_ms,
        edge_pre=spec["edge_pre"],
        edge_post=spec["edge_post"],
        edge_weight_nS=w_trained,
        edge_receptor=spec["edge_receptor"],
        edge_delay_steps=delays,
        receptor_reversal_mV=spec["receptor_reversal_mV"],
        receptor_tau_ms=spec["receptor_tau_ms"],
        I_ext_pA=np.zeros(spec["n_total"], dtype=np.float32),
        ext_targets=spec["ext_targets"],
        ext_lambda=lam_vec,
        ext_weight_nS=float(spec["ext_weight_nS"]),
        ext_delay_steps=ext_delay_steps,
        key=jax.random.PRNGKey(9000 + seed),
        sample_e_idx=sample_e_idx,
        shared_ext_frac=0.0,
        R_eph=eph_ops["R_eph"],
        C_eph=eph_ops["C_eph"],
        e_op=eph_ops["e_op"],
        alpha_eph=float(alpha_eph),
        q_replay=q_replay,
        record_q=record_q,
        e_layer_masks=_e_layer_masks(spec),
        generic_noise_rms_pA=generic_noise_rms_pA,
        generic_noise_tau_ms=15.0,
        generic_noise_seed=777 + seed,
    )

    discard_steps = int(round(discard_ms / dt_ms))
    sp_eval = sim["spikes"][discard_steps:]
    eval_s = duration_s - (discard_ms / 1000.0)

    pop_rates = {}
    log_errs = []
    for pname, sl in spec["pop_slices"].items():
        lay, ct = pname.split("_")
        r_hz = float(sp_eval[:, sl].sum() / (eval_s * (sl.stop - sl.start)))
        pop_rates[pname] = r_hz
        tgt_hz = float(em.INDEPENDENT_RATE_TARGETS_HZ[(lay, ct)])
        log_errs.append(abs(float(np.log(max(r_hz, 0.05) / tgt_hz))))
    mean_abs_log_rate_err = float(np.mean(log_errs))

    # Layer-specific g_rec_E / g_ext
    tau_by_rec = np.asarray(spec["receptor_tau_ms"], dtype=np.float64) * 1e-3
    neuron_rates = sp_eval.sum(axis=0) / eval_s
    edge_g_mean = np.asarray(w_trained, dtype=np.float64) * neuron_rates[spec["edge_pre"]] * tau_by_rec[spec["edge_receptor"]]
    mask_ampa = spec["edge_receptor"] == 0
    g_post_ampa = np.bincount(spec["edge_post"][mask_ampa], weights=edge_g_mean[mask_ampa], minlength=spec["n_total"])
    g_rec_E_over_g_ext = {}
    for lay in em.LAYERS:
        g_ext_lay = float(ext_hz[lay] * float(spec["ext_weight_nS"]) * tau_by_rec[0])
        lmask = np.asarray([ln == lay for ln in spec["neuron_layer"]], dtype=bool)
        g_rec_E_over_g_ext[lay] = float(np.mean(g_post_ampa[lmask]) / max(g_ext_lay, 1e-12))

    e_rms = np.sqrt(np.mean(sim["E_axis_sq_1ms"][discard_ms:], axis=0))
    i_eph_rms = np.sqrt(np.mean(sim["I_eph_sq_1ms"][discard_ms:], axis=0))
    dv_eph_uV = np.sqrt(np.mean(sim["dV_eph_sq_1ms"][discard_ms:], axis=0)) * 1e3
    i_syn_rms = np.sqrt(np.mean(sim["I_syn_sq_1ms"][discard_ms:], axis=0))
    i_noise_rms = np.sqrt(np.mean(sim["I_noise_sq_1ms"][discard_ms:], axis=0))

    cov_tot = ec.compute_endogenous_covariance_metrics(
        sim["I_tot_1ms"], n_per_layer, FREQS, discard_ms=discard_ms, rng_seed=200 + seed
    )

    lfp_by_area: dict[str, Any] = {}
    max_endog_err = 0.0
    P_endog_v1 = None
    for area, pd in pop_data.items():
        lfp_res = ec.evaluate_endogenous_lfp_forward(
            sim["I_tot_1ms"],
            pd["K_pop"],
            CHANNEL_ORDER,
            n_per_layer,
            FREQS,
            discard_ms=discard_ms,
            m_eff_extrap=500,
        )
        max_endog_err = max(max_endog_err, lfp_res["max_endog_decomp_rel_err"])
        if area == "V1_macaque":
            P_endog_v1 = lfp_res["P_endog"]
        lfp_by_area[area] = {
            "endog": _score_power_map(lfp_res["P_endog"]),
            "cross_power_frac_ab": lfp_res["cross_power_frac_ab"],
            "cross_power_frac_gm40": lfp_res["cross_power_frac_gm40"],
        }

    sep_obs = ec.extract_separated_band_observables(
        sp_eval, P_endog_v1, spec["pop_slices"], spec["neuron_layer"], FREQS, CHANNELS, dt_ms=dt_ms
    )

    signed_lfp = None
    max_signed_err = 0.0
    if compute_signed_lfp:
        signed_lfp = ec.decompose_lfp_signed_4comp_power(
            sim["I_4comp_1ms"],
            pop_data["V1_macaque"]["K_pop"],
            CHANNEL_ORDER,
            n_per_layer,
            FREQS,
            CHANNELS,
            discard_ms=discard_ms,
        )
        max_signed_err = signed_lfp["max_signed_lfp_closure_err"]

    out = {
        "all_finite": sim["all_finite"],
        "max_eph_kirchhoff_err": eph_ops["max_abs_colsum"],
        "max_pop_sum_rel_err": cov_tot["max_pop_sum_rel_err"],
        "max_endog_decomp_rel_err": max_endog_err,
        "max_signed_lfp_closure_err": max_signed_err,
        "mean_abs_log_rate_err": mean_abs_log_rate_err,
        "pop_rates": pop_rates,
        "g_rec_E_over_g_ext": g_rec_E_over_g_ext,
        "E_axis_rms_mV_mm": {lay: float(e_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "I_eph_rms_pA": {lay: float(i_eph_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "dV_eph_rms_uV": {lay: float(dv_eph_uV[i]) for i, lay in enumerate(em.LAYERS)},
        "I_syn_rms_pA": {lay: float(i_syn_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "I_noise_rms_pA": {lay: float(i_noise_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "cov_total_within": cov_tot["within"],
        "lfp": lfp_by_area,
        "separated_band_observables": sep_obs,
        "signed_lfp_4comp_v1": signed_lfp["depths"] if signed_lfp is not None else None,
        "spikes_eval": sp_eval,
        "total_spikes_eval": int(np.sum(sp_eval)),
    }
    if record_q:
        out["q_used_trace"] = sim["q_used_trace"]
    return out


def _aggregate_runs(runs: list[dict[str, Any]], ref_runs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    out: dict[str, Any] = {
        "n_seeds": len(runs),
        "all_finite": all(r["all_finite"] for r in runs),
        "mean_abs_log_rate_err": _mean_sd([r["mean_abs_log_rate_err"] for r in runs]),
        "e_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_E"] for r in runs]) for lay in em.LAYERS},
        "pv_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_PV"] for r in runs]) for lay in em.LAYERS},
        "sst_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_SST"] for r in runs]) for lay in em.LAYERS},
        "g_rec_E_over_g_ext": {lay: _mean_sd([r["g_rec_E_over_g_ext"][lay] for r in runs]) for lay in em.LAYERS},
        "E_axis_rms_mV_mm": {lay: _mean_sd([r["E_axis_rms_mV_mm"][lay] for r in runs]) for lay in em.LAYERS},
        "I_eph_rms_pA": {lay: _mean_sd([r["I_eph_rms_pA"][lay] for r in runs]) for lay in em.LAYERS},
        "dV_eph_rms_uV": {lay: _mean_sd([r["dV_eph_rms_uV"][lay] for r in runs]) for lay in em.LAYERS},
        "I_noise_rms_pA": {lay: _mean_sd([r["I_noise_rms_pA"][lay] for r in runs]) for lay in em.LAYERS},
        "cov_total_within": {
            lay: {
                m: _mean_sd([r["cov_total_within"][lay][m] for r in runs])
                for m in ("rho_ab", "rho_gm40")
            }
            for lay in em.LAYERS
        },
        "separated_band_observables": {
            "layers": {
                lay: {
                    k: _mean_sd([r["separated_band_observables"]["layers"][lay][k] for r in runs])
                    for k in (
                        "neuronal_psd_ab_mean",
                        "neuronal_psd_gm40_mean",
                        "f_peak_ab_hz",
                        "peak_db_over_1f_ab",
                        "f_peak_gm40_hz",
                        "peak_db_over_1f_gm40",
                    )
                }
                for lay in em.LAYERS
            },
            "lfp_laminar_ab_D_over_S": _mean_sd([r["separated_band_observables"]["lfp_laminar_ab"]["D_over_S"] for r in runs]),
            "lfp_laminar_gm40_S_over_D": _mean_sd([r["separated_band_observables"]["lfp_laminar_gm40"]["S_over_D"] for r in runs]),
        },
        "lfp": {
            area: {
                m: _mean_sd([r["lfp"][area]["endog"][m] for r in runs])
                for m in ("r_ab", "r_gm40", "ds_ab")
            }
            for area in areas
        },
    }
    if runs[0]["signed_lfp_4comp_v1"] is not None:
        out["signed_lfp_4comp_v1"] = {
            dname: {
                bname: {
                    k: _mean_sd([r["signed_lfp_4comp_v1"][dname][bname][k] for r in runs])
                    for k in (
                        "P_LFP",
                        "P_within_cell_same_comp",
                        "P_within_cell_cross_comp",
                        "P_within_pop_coherence",
                        "P_cross_pop_coherence",
                        "frac_same_comp",
                        "frac_within_cell_cross",
                        "frac_within_pop",
                        "frac_cross_pop",
                    )
                }
                for bname in ("ab", "gm40")
            }
            for dname in ("S_z_neg0p40", "D_z_pos0p30")
        }
    if ref_runs is not None:
        diffs = [float(np.sum(r["spikes_eval"] != ref["spikes_eval"])) for r, ref in zip(runs, ref_runs)]
        tots = [float(ref["total_spikes_eval"]) for ref in ref_runs]
        norms = [d / max(t, 1.0) for d, t in zip(diffs, tots)]
        out["paired_delta_vs_ref"] = {
            "total_spikes_ref": _mean_sd(tots),
            "spike_diff_count_eval": _mean_sd(diffs),
            "norm_spike_diff_frac": _mean_sd(norms),
            "cov_total_within_rho_ab": {
                lay: _mean_sd([r["cov_total_within"][lay]["rho_ab"] - ref["cov_total_within"][lay]["rho_ab"] for r, ref in zip(runs, ref_runs)])
                for lay in em.LAYERS
            },
            "cov_total_within_rho_gm40": {
                lay: _mean_sd([r["cov_total_within"][lay]["rho_gm40"] - ref["cov_total_within"][lay]["rho_gm40"] for r, ref in zip(runs, ref_runs)])
                for lay in em.LAYERS
            },
            "lfp_v1_r_ab": _mean_sd([r["lfp"]["V1_macaque"]["endog"]["r_ab"] - ref["lfp"]["V1_macaque"]["endog"]["r_ab"] for r, ref in zip(runs, ref_runs)]),
            "lfp_v1_r_gm40": _mean_sd([r["lfp"]["V1_macaque"]["endog"]["r_gm40"] - ref["lfp"]["V1_macaque"]["endog"]["r_gm40"] for r, ref in zip(runs, ref_runs)]),
        }
    return out


def _q_match_metrics(q_rep: np.ndarray, q_ref: np.ndarray, discard_steps: int = 10000) -> dict[str, float]:
    qr = np.asarray(q_rep[discard_steps:], dtype=np.float64)
    qf = np.asarray(q_ref[discard_steps:], dtype=np.float64)
    rms_ratio = float(np.sqrt(np.mean(qr ** 2)) / max(np.sqrt(np.mean(qf ** 2)), 1e-30))
    cov_r = np.cov(qr, rowvar=False).ravel()
    cov_f = np.cov(qf, rowvar=False).ravel()
    cov_corr = _pearson(cov_r, cov_f)
    # 1 ms binned PSD correlation (1..150 Hz)
    n_ms = qr.shape[0] // 5
    qr_1ms = qr[: n_ms * 5].reshape(n_ms, 5, 12).mean(axis=1)
    qf_1ms = qf[: n_ms * 5].reshape(n_ms, 5, 12).mean(axis=1)
    fw, pr = signal.welch(qr_1ms, fs=1000.0, axis=0, nperseg=min(1000, n_ms))
    _, pf = signal.welch(qf_1ms, fs=1000.0, axis=0, nperseg=min(1000, n_ms))
    b = (fw >= 1.0) & (fw <= 150.0)
    psd_corr = _pearson(np.log10(np.maximum(pr[b].ravel(), 1e-30)), np.log10(np.maximum(pf[b].ravel(), 1e-30)))
    return {"q_rms_ratio": rms_ratio, "q_psd_corr_1_150hz": psd_corr, "q_cov_12x12_corr": cov_corr}


def run_all() -> dict[str, Any]:
    t0 = time.time()
    _assert_runtime_and_anti_leakage()

    n_per_layer = 50
    seeds = (1, 2, 3)
    dt_ms = 0.2
    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    pop_data = {
        area: sgf.draw_heterogeneous_macaque_population(
            area, CHANNELS, FREQS, CHANNEL_ORDER, n_cells=n_per_layer, seed=20261210
        )
        for area in areas
    }

    specs_by_seed = {s: em.build_independent_column_spec(include_vip=False, n_total=1200, seed=s) for s in seeds}
    eph_ops_by_seed = {s: ec.build_eph1_operators_for_emergence_spec(specs_by_seed[s], 1.0) for s in seeds}

    # Part 1: Physiological scale & finite-disc scaling
    part1_scale = ec.compute_eph1_physiological_scale_analysis(eph_ops_by_seed[1]["sizes"])

    max_eph_kcl = max(eph_ops_by_seed[s]["max_abs_colsum"] for s in seeds)
    max_pop_sum = 0.0
    max_endog_dec = 0.0
    max_signed_lfp = 0.0

    # Part 2: Layer-specific recurrence dissection (L0..L5)
    part2_layers: dict[str, Any] = {}
    w_l5_a0: dict[int, np.ndarray] = {}
    runs_l5_a0: list[dict[str, Any]] = []

    for aname, acfg in LAYER_ARMS.items():
        runs: list[dict[str, Any]] = []
        for s in seeds:
            spec = specs_by_seed[s]
            w_init = _scale_weights_by_layer_arm(spec, acfg["mode"])
            lam_vec = _ext_lambda_vec(spec, acfg["ext_hz"], dt_ms)
            w_tr = ec.train_hdp_with_ephaptic(
                spec,
                w_init,
                ext_lambda_per_target=lam_vec,
                ext_weight_nS=float(spec["ext_weight_nS"]),
                I_ext_pA=np.zeros(spec["n_total"], dtype=np.float32),
                R_eph=eph_ops_by_seed[s]["R_eph"],
                C_eph=eph_ops_by_seed[s]["C_eph"],
                alpha_eph=0.0,
                train_seed=s,
            )
            if aname == "L5_global_R4":
                w_l5_a0[s] = w_tr.copy()
            ev = _evaluate_run(
                spec,
                w_tr,
                ext_hz=acfg["ext_hz"],
                alpha_eph=0.0,
                seed=s,
                pop_data=pop_data,
                n_per_layer=n_per_layer,
                compute_signed_lfp=True,
            )
            max_eph_kcl = max(max_eph_kcl, ev["max_eph_kirchhoff_err"])
            max_pop_sum = max(max_pop_sum, ev["max_pop_sum_rel_err"])
            max_endog_dec = max(max_endog_dec, ev["max_endog_decomp_rel_err"])
            max_signed_lfp = max(max_signed_lfp, ev["max_signed_lfp_closure_err"])
            runs.append(ev)
        if aname == "L5_global_R4":
            runs_l5_a0 = runs
        part2_layers[aname] = {"config": acfg, **_aggregate_runs(runs)}

    # Part 3: Normalized spike divergence, matched generic noise & open-loop matching audit
    l5_ext = LAYER_ARMS["L5_global_R4"]["ext_hz"]
    cl_a1_runs: list[dict[str, Any]] = []
    q_a1_by_seed: dict[int, np.ndarray] = {}
    for s in seeds:
        ev = _evaluate_run(
            specs_by_seed[s],
            w_l5_a0[s],
            ext_hz=l5_ext,
            alpha_eph=1.0,
            seed=s,
            pop_data=pop_data,
            n_per_layer=n_per_layer,
            record_q=True,
            compute_signed_lfp=False,
        )
        q_a1_by_seed[s] = ev.pop("q_used_trace")
        cl_a1_runs.append(ev)

    rep_cross_runs: list[dict[str, Any]] = []
    rep_rev_runs: list[dict[str, Any]] = []
    noise_ctrl_runs: list[dict[str, Any]] = []
    cross_match_list: list[dict[str, float]] = []
    rev_match_list: list[dict[str, float]] = []

    for idx_s, s in enumerate(seeds):
        other_s = seeds[(idx_s + 1) % len(seeds)]
        q_cross = q_a1_by_seed[other_s]
        q_rev = q_a1_by_seed[s][::-1].copy()
        cross_match_list.append(_q_match_metrics(q_cross, q_a1_by_seed[s]))
        rev_match_list.append(_q_match_metrics(q_rev, q_a1_by_seed[s]))

        rep_cross_runs.append(_evaluate_run(
            specs_by_seed[s], w_l5_a0[s], ext_hz=l5_ext, alpha_eph=1.0, seed=s,
            pop_data=pop_data, n_per_layer=n_per_layer, q_replay=q_cross, compute_signed_lfp=False,
        ))
        rep_rev_runs.append(_evaluate_run(
            specs_by_seed[s], w_l5_a0[s], ext_hz=l5_ext, alpha_eph=1.0, seed=s,
            pop_data=pop_data, n_per_layer=n_per_layer, q_replay=q_rev, compute_signed_lfp=False,
        ))
        target_rms = np.asarray([cl_a1_runs[idx_s]["I_eph_rms_pA"][lay] for lay in em.LAYERS], dtype=np.float64)
        noise_ctrl_runs.append(_evaluate_run(
            specs_by_seed[s], w_l5_a0[s], ext_hz=l5_ext, alpha_eph=0.0, seed=s,
            pop_data=pop_data, n_per_layer=n_per_layer, generic_noise_rms_pA=target_rms, compute_signed_lfp=False,
        ))

    part3_controls = {
        "closed_loop_alpha_1p0": _aggregate_runs(cl_a1_runs, ref_runs=runs_l5_a0),
        "CTRL_generic_weak_noise": _aggregate_runs(noise_ctrl_runs, ref_runs=runs_l5_a0),
        "replay_cross_seed_alpha_1p0": {
            **_aggregate_runs(rep_cross_runs, ref_runs=runs_l5_a0),
            "q_matching_audit": {k: _mean_sd([m[k] for m in cross_match_list]) for k in cross_match_list[0]},
        },
        "replay_time_reversed_alpha_1p0": {
            **_aggregate_runs(rep_rev_runs, ref_runs=runs_l5_a0),
            "q_matching_audit": {k: _mean_sd([m[k] for m in rev_match_list]) for k in rev_match_list[0]},
        },
    }

    # Part 4: Adaptive HDP-in-the-loop comparison (alpha_train = 0, 1, 10)
    w_l5_a1: dict[int, np.ndarray] = {}
    w_l5_a10: dict[int, np.ndarray] = {}
    for s in seeds:
        spec = specs_by_seed[s]
        w_init = _scale_weights_by_layer_arm(spec, "global")
        lam_vec = _ext_lambda_vec(spec, l5_ext, dt_ms)
        ops_a1 = ec.build_eph1_operators_for_emergence_spec(spec, 1.0)
        ops_a10 = ec.build_eph1_operators_for_emergence_spec(spec, 10.0)
        w_l5_a1[s] = ec.train_hdp_with_ephaptic(
            spec, w_init, ext_lambda_per_target=lam_vec, ext_weight_nS=float(spec["ext_weight_nS"]),
            I_ext_pA=np.zeros(spec["n_total"], dtype=np.float32),
            R_eph=ops_a1["R_eph"], C_eph=ops_a1["C_eph"], alpha_eph=1.0, train_seed=s,
        )
        w_l5_a10[s] = ec.train_hdp_with_ephaptic(
            spec, w_init, ext_lambda_per_target=lam_vec, ext_weight_nS=float(spec["ext_weight_nS"]),
            I_ext_pA=np.zeros(spec["n_total"], dtype=np.float32),
            R_eph=ops_a10["R_eph"], C_eph=ops_a10["C_eph"], alpha_eph=10.0, train_seed=s,
        )

    def _w_rel_diff(w_dict: dict[int, np.ndarray]) -> dict[str, float]:
        vals = [
            float(np.linalg.norm(w_dict[s] - w_l5_a0[s]) / max(float(np.linalg.norm(w_l5_a0[s])), 1e-30))
            for s in seeds
        ]
        return _mean_sd(vals)

    # Evaluate trained_a0 at test_a10; trained_a1 at test_a1, test_a0; trained_a10 at test_a10, test_a0, replay_cross_a10
    tr0_test10 = [_evaluate_run(specs_by_seed[s], w_l5_a0[s], ext_hz=l5_ext, alpha_eph=10.0, seed=s, pop_data=pop_data, compute_signed_lfp=False) for s in seeds]
    tr1_test1 = [_evaluate_run(specs_by_seed[s], w_l5_a1[s], ext_hz=l5_ext, alpha_eph=1.0, seed=s, pop_data=pop_data, compute_signed_lfp=False) for s in seeds]
    tr1_test0 = [_evaluate_run(specs_by_seed[s], w_l5_a1[s], ext_hz=l5_ext, alpha_eph=0.0, seed=s, pop_data=pop_data, compute_signed_lfp=False) for s in seeds]

    tr10_test10: list[dict[str, Any]] = []
    q_tr10_by_seed: dict[int, np.ndarray] = {}
    for s in seeds:
        ev = _evaluate_run(
            specs_by_seed[s], w_l5_a10[s], ext_hz=l5_ext, alpha_eph=10.0, seed=s,
            pop_data=pop_data, record_q=True, compute_signed_lfp=False,
        )
        q_tr10_by_seed[s] = ev.pop("q_used_trace")
        tr10_test10.append(ev)
    tr10_test0 = [_evaluate_run(specs_by_seed[s], w_l5_a10[s], ext_hz=l5_ext, alpha_eph=0.0, seed=s, pop_data=pop_data, compute_signed_lfp=False) for s in seeds]
    tr10_rep_cross = [
        _evaluate_run(
            specs_by_seed[s], w_l5_a10[s], ext_hz=l5_ext, alpha_eph=10.0, seed=s,
            pop_data=pop_data, q_replay=q_tr10_by_seed[seeds[(i + 1) % 3]], compute_signed_lfp=False,
        )
        for i, s in enumerate(seeds)
    ]

    part4_adaptive = {
        "trained_a0": {
            "test_a0": _aggregate_runs(runs_l5_a0),
            "test_a1": _aggregate_runs(cl_a1_runs, ref_runs=runs_l5_a0),
            "test_a10": _aggregate_runs(tr0_test10, ref_runs=runs_l5_a0),
        },
        "trained_a1": {
            "weight_rel_diff_vs_a0": _w_rel_diff(w_l5_a1),
            "test_a1": _aggregate_runs(tr1_test1, ref_runs=runs_l5_a0),
            "test_a0_removed": _aggregate_runs(tr1_test0, ref_runs=tr1_test1),
        },
        "trained_a10": {
            "weight_rel_diff_vs_a0": _w_rel_diff(w_l5_a10),
            "test_a10": _aggregate_runs(tr10_test10, ref_runs=runs_l5_a0),
            "test_a0_removed": _aggregate_runs(tr10_test0, ref_runs=tr10_test10),
            "test_replay_cross_a10": _aggregate_runs(tr10_rep_cross, ref_runs=tr10_test10),
        },
    }

    out = {
        "schema": "lansa_layer_recurrence_and_ephaptic_controls_v1",
        "backend": jax.default_backend(),
        "anti_leakage_checked": True,
        "max_eph_kirchhoff_err": max_eph_kcl,
        "max_pop_sum_rel_err": max_pop_sum,
        "max_endog_decomp_rel_err": max_endog_dec,
        "max_signed_lfp_closure_err": max_signed_lfp,
        "n_per_layer_sampled": n_per_layer,
        "runtime_sec": float(time.time() - t0),
        "part1_physiological_scale": part1_scale,
        "part2_layer_recurrence": part2_layers,
        "part3_perturbation_and_replay_controls": part3_controls,
        "part4_adaptive_hdp_with_ephaptic": part4_adaptive,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all()
    print(json.dumps({
        "backend": res["backend"],
        "max_eph_kirchhoff_err": res["max_eph_kirchhoff_err"],
        "max_pop_sum_rel_err": res["max_pop_sum_rel_err"],
        "max_endog_decomp_rel_err": res["max_endog_decomp_rel_err"],
        "max_signed_lfp_closure_err": res["max_signed_lfp_closure_err"],
        "runtime_sec": res["runtime_sec"],
    }, indent=2))
