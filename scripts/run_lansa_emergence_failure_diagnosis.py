#!/usr/bin/env python3
"""GPU P0 diagnosis of spectrum-blind emergence failure (E2 conductance forensics & 4 interventions)."""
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

from jaxfne import emitters_adex as ea  # noqa: E402
from jomission.laminar import emergence_adex as em  # noqa: E402

OUT_JSON = ROOT / "results" / "lansa_emergence" / "emergence_failure_diagnosis_v1.json"
OUT_FIG = ROOT / "results" / "lansa_emergence" / "emergence_failure_diagnosis_v1.png"

ARM_CONFIGS: dict[str, dict[str, Any]] = {
    "B0_baseline_E2": {
        "n_total": 1200,
        "ext_rate_hz": 1200.0,
        "ext_weight_nS": 2.0,
        "w_e_scale": 1.0,
        "w_i_scale": 1.0,
        "I_ext_by_layer_pA": {"S": 0.0, "M": 0.0, "D": 0.0},
    },
    "I1_recurrent_balanced": {
        "n_total": 1200,
        "ext_rate_hz": 750.0,
        "ext_weight_nS": 2.0,
        "w_e_scale": 8.0,
        "w_i_scale": 4.0,
        "I_ext_by_layer_pA": {"S": 0.0, "M": 0.0, "D": 0.0},
    },
    "I2_larger_N3600": {
        "n_total": 3600,
        "ext_rate_hz": 1200.0,
        "ext_weight_nS": 2.0,
        "w_e_scale": 1.0,
        "w_i_scale": 1.0,
        "I_ext_by_layer_pA": {"S": 0.0, "M": 0.0, "D": 0.0},
    },
    "I3_laminar_thalamic_drive": {
        "n_total": 1200,
        "ext_rate_hz": 1200.0,
        "ext_weight_nS": 2.0,
        "w_e_scale": 1.0,
        "w_i_scale": 1.0,
        "I_ext_by_layer_pA": {"S": -30.0, "M": 80.0, "D": 20.0},
    },
    "I4_combined_recurrent_thalamic_N3600": {
        "n_total": 3600,
        "ext_rate_hz": 750.0,
        "ext_weight_nS": 2.0,
        "w_e_scale": 8.0,
        "w_i_scale": 4.0,
        "I_ext_by_layer_pA": {"S": -20.0, "M": 70.0, "D": 15.0},
    },
}


def _assert_runtime_and_anti_leakage() -> None:
    if jax.default_backend() != "gpu":
        raise RuntimeError(f"Expected GPU backend, got {jax.default_backend()}")
    src = inspect.getsource(_train_hdp_arm)
    for forbidden in ("PROTO", "r_ab", "r_gm", "welch", "evaluate_blind_spectra"):
        if forbidden in src:
            raise RuntimeError(f"Anti-leakage violation: {forbidden!r} found in _train_hdp_arm")


def _train_hdp_arm(
    spec: dict[str, Any],
    w_init: np.ndarray,
    *,
    ext_rate_hz: float,
    ext_weight_nS: float,
    I_ext_pA: np.ndarray,
    n_blocks: int = 5,
    block_s: float = 3.0,
    dt_ms: float = 0.2,
    train_seed: int = 1,
) -> np.ndarray:
    """Strictly spectrum-blind HDP rate scaling."""
    rule_name = em.register_homeostatic_ei_hdp_rule()
    n_steps = int(round((block_s * 1000.0) / dt_ms))
    delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32)
    is_inh_edge = spec["block_is_inh"][spec["edge_block"]].astype(np.float32)
    plastic_mask = np.ones(spec["edge_pre"].size, dtype=np.float32)

    w_curr = w_init.copy()
    for bi in range(n_blocks):
        out = ea.simulate_adex_hdp_registered(
            spec["params"],
            n_steps=n_steps,
            dt_ms=dt_ms,
            edge_pre=spec["edge_pre"],
            edge_post=spec["edge_post"],
            edge_weight_nS=w_curr,
            edge_receptor=spec["edge_receptor"],
            edge_delay_steps=delays,
            receptor_reversal_mV=spec["receptor_reversal_mV"],
            receptor_tau_ms=spec["receptor_tau_ms"],
            decay="exp",
            I_ext_pA=I_ext_pA,
            ext_targets=spec["ext_targets"],
            ext_lambda=float(ext_rate_hz * (dt_ms / 1000.0)),
            ext_weight_nS=float(ext_weight_nS),
            ext_receptor=0,
            ext_delay_steps=int(round(em.DELAY_MS / dt_ms)),
            key=jax.random.PRNGKey(3000 * int(train_seed) + bi),
            hdp_rule=rule_name,
            hdp_rule_params={
                "tau_r_ms": 300.0,
                "eta": 5e-4,
                "target_rate_hz": spec["target_rates_hz"],
                "is_inh_edge": is_inh_edge,
            },
            plasticity_mask=plastic_mask,
            record_w_trace=False,
        )
        w_curr = np.asarray(out["w_final_nS"], dtype=np.float32)
    return w_curr


def _peak_db_over_1f(freqs: np.ndarray, psd: np.ndarray, f_lo: float, f_hi: float) -> float:
    fit_mask = (freqs >= 4.0) & (freqs <= 150.0)
    band_mask = (freqs >= f_lo) & (freqs <= f_hi)
    lf = np.log10(freqs[fit_mask])
    lp = 10.0 * np.log10(np.maximum(psd[fit_mask], 1e-30))
    slope, intercept = np.polyfit(lf, lp, 1)
    bg_band = slope * np.log10(freqs[band_mask]) + intercept
    obs_band = 10.0 * np.log10(np.maximum(psd[band_mask], 1e-30))
    return float(np.max(obs_band - bg_band))


def _evaluate_arm(
    spec: dict[str, Any],
    w_trained: np.ndarray,
    *,
    ext_rate_hz: float,
    ext_weight_nS: float,
    I_ext_pA: np.ndarray,
    eval_seed: int,
    duration_s: float = 8.0,
    discard_s: float = 2.0,
    dt_ms: float = 0.2,
) -> dict[str, Any]:
    n_steps = int(round((duration_s * 1000.0) / dt_ms))
    discard_steps = int(round((discard_s * 1000.0) / dt_ms))
    delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / dt_ms)), dtype=np.int32)
    sim = ea.simulate_adex(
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
        decay="exp",
        I_ext_pA=I_ext_pA,
        ext_targets=spec["ext_targets"],
        ext_lambda=float(ext_rate_hz * (dt_ms / 1000.0)),
        ext_weight_nS=float(ext_weight_nS),
        ext_receptor=0,
        ext_delay_steps=int(round(em.DELAY_MS / dt_ms)),
        key=jax.random.PRNGKey(eval_seed),
    )

    spikes = np.asarray(sim["spikes"], dtype=np.float64)[discard_steps:]
    eval_dur_s = duration_s - discard_s
    pop_rates: dict[str, float] = {}
    pop_targets: dict[str, float] = {}
    log_errs: list[float] = []
    for pname, sl in spec["pop_slices"].items():
        lay, ct = pname.split("_")
        rate_hz = float(spikes[:, sl].sum() / (eval_dur_s * (sl.stop - sl.start)))
        tgt_hz = float(em.INDEPENDENT_RATE_TARGETS_HZ[(lay, ct)])
        pop_rates[pname] = rate_hz
        pop_targets[pname] = tgt_hz
        log_errs.append(abs(float(np.log(max(rate_hz, 0.05) / tgt_hz))))
    mean_abs_log_err = float(np.mean(log_errs))

    # Analytical mean conductances per layer: g_ext = ext_rate * ext_weight * tau_AMPA, g_rec = sum(w * pre_rate * tau) / n_post
    tau_by_rec = np.asarray(spec["receptor_tau_ms"], dtype=np.float64) * 1e-3  # s
    g_ext_nS = float(ext_rate_hz * ext_weight_nS * tau_by_rec[0])
    neuron_rates = spikes.sum(axis=0) / eval_dur_s  # [N]
    pre_rate = neuron_rates[spec["edge_pre"]]
    edge_g_mean = np.asarray(w_trained, dtype=np.float64) * pre_rate * tau_by_rec[spec["edge_receptor"]]

    g_by_layer_rec = {lay: {r: 0.0 for r in spec["receptor_names"]} for lay in em.LAYERS}
    post_arr = spec["edge_post"]
    rec_arr = spec["edge_receptor"]
    for ri, rname in enumerate(spec["receptor_names"]):
        mask_r = rec_arr == ri
        g_post_r = np.bincount(post_arr[mask_r], weights=edge_g_mean[mask_r], minlength=spec["n_total"])
        for lay in em.LAYERS:
            lmask = np.asarray([ln == lay for ln in spec["neuron_layer"]], dtype=bool)
            g_by_layer_rec[lay][rname] = float(np.mean(g_post_r[lmask]))

    cond_ratios = {
        lay: {
            "g_ext_nS": g_ext_nS,
            **{f"g_rec_{r}_nS": g_by_layer_rec[lay][r] for r in spec["receptor_names"]},
            "g_rec_E_over_g_ext": float(g_by_layer_rec[lay]["AMPA"] / max(g_ext_nS, 1e-12)),
            "g_rec_total_over_g_ext": float(sum(g_by_layer_rec[lay].values()) / max(g_ext_nS, 1e-12)),
        }
        for lay in em.LAYERS
    }

    # Neuronal 2 ms binned Welch spectra & SL correlations (exact match to emergence_adex.py:600-685)
    step_2ms = int(round(2.0 / dt_ms))
    n_2ms = (spikes.shape[0] // step_2ms) * step_2ms
    sp2 = spikes[:n_2ms].reshape(n_2ms // step_2ms, step_2ms, spec["n_total"]).sum(axis=1)

    yd = json.loads(em.PROTO_PATH.read_text(encoding="utf-8"))
    proto_depths = np.asarray(yd["axes"]["bin_center_rel_L4"], dtype=np.float64)
    proto_freqs = np.asarray(yd["axes"]["freq_hz"], dtype=np.float64)
    proto_21x150 = np.asarray(yd["Y"], dtype=np.float64).mean(axis=2)
    d_idxs = [int(np.argmin(np.abs(proto_depths - em.LAYER_DEPTH_MM[l]))) for l in em.LAYERS]
    proto_3x150 = proto_21x150[d_idxs, :]

    layer_psd: list[np.ndarray] = []
    layer_snr_db: dict[str, dict[str, float]] = {}
    freqs_w: np.ndarray | None = None
    for lay in em.LAYERS:
        l_mask = np.asarray([ln == lay for ln in spec["neuron_layer"]], dtype=bool)
        rate_ts = sp2[:, l_mask].sum(axis=1) / 0.002
        fw, psd = signal.welch(rate_ts, fs=500.0, nperseg=min(500, rate_ts.size), scaling="spectrum")
        freqs_w = fw
        layer_psd.append(psd)
        layer_snr_db[lay] = {
            "ab_peak_db_over_1f": _peak_db_over_1f(fw, psd, 10.0, 30.0),
            "gm40_peak_db_over_1f": _peak_db_over_1f(fw, psd, 40.0, 100.0),
        }
    assert freqs_w is not None
    psd_3xf = np.stack(layer_psd, axis=0)
    sl_norm_3xf = psd_3xf / np.maximum(psd_3xf.max(axis=0, keepdims=True), 1e-30)

    f_mask_150 = (freqs_w >= 4.0) & (freqs_w <= 150.0)
    f_eval = freqs_w[f_mask_150]
    proto_3xf = np.stack([np.interp(f_eval, proto_freqs, proto_3x150[li]) for li in range(3)], axis=0)
    sl_eval = sl_norm_3xf[:, f_mask_150]

    b_ab = (f_eval >= 10.0) & (f_eval <= 30.0)
    b_gm40 = (f_eval >= 40.0) & (f_eval <= 100.0)
    b_gm50 = (f_eval >= 50.0) & (f_eval <= 150.0)
    r_ab_neur = em._pearson(sl_eval[:, b_ab].mean(axis=1), proto_3xf[:, b_ab].mean(axis=1))
    r_gm40_neur = em._pearson(sl_eval[:, b_gm40].mean(axis=1), proto_3xf[:, b_gm40].mean(axis=1))
    r_gm50_neur = em._pearson(sl_eval[:, b_gm50].mean(axis=1), proto_3xf[:, b_gm50].mean(axis=1))

    # Conservation-closed dipole LFP (exact match to emergence_adex.py:638-684)
    exc_rates_3 = np.stack(
        [sp2[:, np.asarray([(ln == l and ct == "E") for ln, ct in zip(spec["neuron_layer"], spec["neuron_ctype"])])].sum(axis=1) / 0.002 for l in em.LAYERS],
        axis=0,
    )
    z_layers = np.array([-0.40, 0.00, 0.30])
    K_unip = em.dipole_kernel_at(proto_depths, z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_gt200 = K_unip - em.dipole_kernel_at(np.array([-0.80]), z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_pia0 = K_unip - em.dipole_kernel_at(np.array([-0.60]), z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    lfp_res: dict[str, dict[str, float]] = {}
    for ref_lbl, K_r in (("unipolar_inf", K_unip), ("ref_guide_tube_200um", K_gt200), ("ref_pia_0um", K_pia0)):
        phi_21xt = K_r @ exc_rates_3
        f_lfp, psd_21xf = signal.welch(phi_21xt, fs=500.0, nperseg=min(500, phi_21xt.shape[1]), scaling="spectrum", axis=1)
        fm = (f_lfp >= 4.0) & (f_lfp <= 150.0)
        fe = f_lfp[fm]
        p_norm = psd_21xf[:, fm] / np.maximum(psd_21xf[:, fm].max(axis=0, keepdims=True), 1e-30)
        pr_21xf = np.stack([np.interp(fe, proto_freqs, proto_21x150[ci]) for ci in range(21)], axis=0)
        lfp_res[ref_lbl] = {
            "r_ab": em._pearson(p_norm[:, (fe >= 10.0) & (fe <= 30.0)].mean(axis=1), pr_21xf[:, (fe >= 10.0) & (fe <= 30.0)].mean(axis=1)),
            "r_gm40": em._pearson(p_norm[:, (fe >= 40.0) & (fe <= 100.0)].mean(axis=1), pr_21xf[:, (fe >= 40.0) & (fe <= 100.0)].mean(axis=1)),
        }

    return {
        "mean_abs_log_rate_err": mean_abs_log_err,
        "pop_rates_hz": pop_rates,
        "conductance_ratios": cond_ratios,
        "neuronal_sl": {"r_ab": r_ab_neur, "r_gm40": r_gm40_neur, "r_gm50": r_gm50_neur},
        "layer_osc_snr_db": layer_snr_db,
        "dipole_lfp": lfp_res,
    }


def _make_figure(payload: dict[str, Any]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    arms_out = payload["arms"]
    plt.rcParams.update({"font.size": 8.0, "axes.titlesize": 8.8, "axes.labelsize": 8.0})
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.4), dpi=220, constrained_layout=True)
    arm_keys = list(ARM_CONFIGS.keys())
    short_lbl = ["B0\nBase E2", "I1\nRecBal", "I2\nN=3600", "I3\nThal", "I4\nComb."]
    x = np.arange(len(arm_keys))

    axes[0, 0].bar(x, [arms_out[k]["g_rec_E_over_g_ext_mean"]["S"] for k in arm_keys], width=0.25, label="S (L2/3)", color="#1565c0")
    axes[0, 0].bar(x + 0.25, [arms_out[k]["g_rec_E_over_g_ext_mean"]["M"] for k in arm_keys], width=0.25, label="M (L4)", color="#ef6c00")
    axes[0, 0].bar(x + 0.50, [arms_out[k]["g_rec_E_over_g_ext_mean"]["D"] for k in arm_keys], width=0.25, label="D (L5/6)", color="#2e7d32")
    axes[0, 0].set_xticks(x + 0.25)
    axes[0, 0].set_xticklabels(short_lbl)
    axes[0, 0].set_ylabel("g_rec,AMPA / g_ext ratio")
    axes[0, 0].set_title("A. Recurrent vs. external drive dominance", fontweight="bold")
    axes[0, 0].legend(frameon=False, fontsize=7.0)

    axes[0, 1].bar(x - 0.18, [arms_out[k]["neuronal_r_ab_mean"] for k in arm_keys], yerr=[arms_out[k]["neuronal_r_ab_sd"] for k in arm_keys], capsize=2.5, width=0.35, color="#1565c0", label="Neur. r_ab")
    axes[0, 1].bar(x + 0.18, [arms_out[k]["neuronal_r_gm40_mean"] for k in arm_keys], yerr=[arms_out[k]["neuronal_r_gm40_sd"] for k in arm_keys], capsize=2.5, width=0.35, color="#c62828", label="Neur. r_gm40")
    axes[0, 1].axhline(0.60, color="#333333", ls="--", lw=0.8)
    axes[0, 1].axhline(0.0, color="#78909c", lw=0.6)
    axes[0, 1].set_xticks(x)
    axes[0, 1].set_xticklabels(short_lbl)
    axes[0, 1].set_ylabel("SL correlation vs. PROTO")
    axes[0, 1].set_title("B. Neuronal SL emergence (spectrum-blind HDP)", fontweight="bold")
    axes[0, 1].legend(frameon=False, fontsize=7.0)

    axes[1, 0].bar(x - 0.18, [arms_out[k]["layer_osc_snr_db_mean"]["S"]["gm40_peak_db_over_1f"] for k in arm_keys], width=0.35, color="#c62828", label="S gamma peak dB")
    axes[1, 0].bar(x + 0.18, [arms_out[k]["layer_osc_snr_db_mean"]["D"]["ab_peak_db_over_1f"] for k in arm_keys], width=0.35, color="#1565c0", label="D alpha/beta peak dB")
    axes[1, 0].set_xticks(x)
    axes[1, 0].set_xticklabels(short_lbl)
    axes[1, 0].set_ylabel("Peak dB over 1/f")
    axes[1, 0].set_title("C. Laminar oscillation SNR over 1/f", fontweight="bold")
    axes[1, 0].legend(frameon=False, fontsize=7.0)

    axes[1, 1].bar(x, [arms_out[k]["rate_err_mean"] for k in arm_keys], yerr=[arms_out[k]["rate_err_sd"] for k in arm_keys], capsize=2.5, width=0.5, color="#26a69a")
    axes[1, 1].set_xticks(x)
    axes[1, 1].set_xticklabels(short_lbl)
    axes[1, 1].set_ylabel("Mean |log(rate/target)|")
    axes[1, 1].set_title("D. HDP firing-rate convergence (n=3 seeds)", fontweight="bold")

    fig.suptitle("LANSA P0: Spectrum-Blind Emergence Failure Diagnosis & Discriminating Interventions", fontsize=10.4, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220)
    plt.close(fig)


def main() -> int:
    if "--plot-only" in sys.argv:
        payload = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        _make_figure(payload)
        print("EMERGENCE_FAILURE_DIAGNOSIS_PLOT_OK")
        return 0
    _assert_runtime_and_anti_leakage()
    t0 = time.perf_counter()
    seeds = (1, 2, 3)
    arms_out: dict[str, Any] = {}

    for arm_name, cfg in ARM_CONFIGS.items():
        seed_rows = []
        for s in seeds:
            spec = em.build_independent_column_spec(include_vip=False, n_total=cfg["n_total"], seed=s)
            is_inh = spec["block_is_inh"][spec["edge_block"]]
            w_init = spec["edge_weight_nS"].copy()
            w_init[~is_inh] *= float(cfg["w_e_scale"])
            w_init[is_inh] *= float(cfg["w_i_scale"])
            I_ext_pA = np.asarray([cfg["I_ext_by_layer_pA"][ln] for ln in spec["neuron_layer"]], dtype=np.float32)

            w_tr = _train_hdp_arm(
                spec,
                w_init,
                ext_rate_hz=cfg["ext_rate_hz"],
                ext_weight_nS=cfg["ext_weight_nS"],
                I_ext_pA=I_ext_pA,
                train_seed=s,
            )
            ev = _evaluate_arm(
                spec,
                w_tr,
                ext_rate_hz=cfg["ext_rate_hz"],
                ext_weight_nS=cfg["ext_weight_nS"],
                I_ext_pA=I_ext_pA,
                eval_seed=900 + s,
            )
            seed_rows.append(ev)

        arms_out[arm_name] = {
            "config": cfg,
            "n_seeds": len(seeds),
            "rate_err_mean": float(np.mean([r["mean_abs_log_rate_err"] for r in seed_rows])),
            "rate_err_sd": float(np.std([r["mean_abs_log_rate_err"] for r in seed_rows], ddof=1)),
            "neuronal_r_ab_mean": float(np.mean([r["neuronal_sl"]["r_ab"] for r in seed_rows])),
            "neuronal_r_ab_sd": float(np.std([r["neuronal_sl"]["r_ab"] for r in seed_rows], ddof=1)),
            "neuronal_r_gm40_mean": float(np.mean([r["neuronal_sl"]["r_gm40"] for r in seed_rows])),
            "neuronal_r_gm40_sd": float(np.std([r["neuronal_sl"]["r_gm40"] for r in seed_rows], ddof=1)),
            "lfp_gt200_r_ab_mean": float(np.mean([r["dipole_lfp"]["ref_guide_tube_200um"]["r_ab"] for r in seed_rows])),
            "lfp_gt200_r_gm40_mean": float(np.mean([r["dipole_lfp"]["ref_guide_tube_200um"]["r_gm40"] for r in seed_rows])),
            "g_rec_E_over_g_ext_mean": {
                lay: float(np.mean([r["conductance_ratios"][lay]["g_rec_E_over_g_ext"] for r in seed_rows]))
                for lay in em.LAYERS
            },
            "layer_osc_snr_db_mean": {
                lay: {
                    m: float(np.mean([r["layer_osc_snr_db"][lay][m] for r in seed_rows]))
                    for m in ("ab_peak_db_over_1f", "gm40_peak_db_over_1f")
                }
                for lay in em.LAYERS
            },
            "per_seed": seed_rows,
        }

    payload = {
        "schema": "jomission.lansa_emergence.failure_diagnosis.v1",
        "smoke": False,
        "backend": jax.default_backend(),
        "anti_leakage_checked": True,
        "arms": arms_out,
        "wall_s": float(time.perf_counter() - t0),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    try:
        _make_figure(payload)
    except ImportError:
        pass

    print(f"EMERGENCE_FAILURE_DIAGNOSIS_OK backend={payload['backend']} wall_s={payload['wall_s']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
