#!/usr/bin/env python3
"""GPU mechanistic dissection: 4-component auto/cross decomposition, R0..R4 continuation,
frozen-reference acute ephaptic sweep (alpha=0..1), and open-loop replay controls.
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

OUT_JSON = ROOT / "results" / "lansa_divergence" / "recurrence_and_ephaptic_dissection_v1.json"

RECURRENCE_LADDER: dict[str, dict[str, float]] = {
    "R0": {"w_e_scale": 1.0, "w_i_scale": 1.0, "ext_rate_hz": 1200.0},
    "R1": {"w_e_scale": 2.0, "w_i_scale": 1.5, "ext_rate_hz": 1100.0},
    "R2": {"w_e_scale": 4.0, "w_i_scale": 2.5, "ext_rate_hz": 950.0},
    "R3": {"w_e_scale": 6.0, "w_i_scale": 3.25, "ext_rate_hz": 850.0},
    "R4": {"w_e_scale": 8.0, "w_i_scale": 4.0, "ext_rate_hz": 750.0},
}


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


def _train_hdp_blind(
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
    from jaxfne import emitters_adex as ea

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


def _assert_runtime_and_anti_leakage() -> None:
    if jax.default_backend() != "gpu":
        raise RuntimeError(f"Expected GPU backend, got {jax.default_backend()}")
    src = inspect.getsource(_train_hdp_blind)
    for forbidden in ("PROTO", "r_ab", "r_gm", "welch", "evaluate_blind_spectra"):
        if forbidden in src:
            raise RuntimeError(f"Anti-leakage violation: {forbidden!r} found in _train_hdp_blind")


def _e_layer_masks(spec: dict[str, Any]) -> np.ndarray:
    masks = np.zeros((3, spec["n_total"]), dtype=np.float32)
    for li, lay in enumerate(em.LAYERS):
        sl = spec["pop_slices"][f"{lay}_E"]
        masks[li, sl] = 1.0
    return masks


def _mean_sd(vals: list[float]) -> dict[str, float]:
    arr = np.asarray(vals, dtype=np.float64)
    return {
        "mean": float(np.mean(arr)),
        "sd": float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0,
    }


def _evaluate_run(
    spec: dict[str, Any],
    w_trained: np.ndarray,
    *,
    ext_rate_hz: float,
    alpha_eph: float,
    seed: int,
    pop_data: dict[str, dict[str, Any]],
    n_per_layer: int = 50,
    duration_s: float = 8.0,
    discard_ms: int = 2000,
    dt_ms: float = 0.2,
    q_replay: np.ndarray | None = None,
    record_q: bool = False,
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
    I_ext = np.zeros(spec["n_total"], dtype=np.float32)
    eph_ops = ec.build_eph1_operators_for_emergence_spec(spec, float(alpha_eph))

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
        I_ext_pA=I_ext,
        ext_targets=spec["ext_targets"],
        ext_lambda=float(ext_rate_hz * (dt_ms / 1000.0)),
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
    )

    sum_err = float(np.max(np.abs(sim["I_4comp_1ms"].sum(axis=2) - sim["I_tot_1ms"].sum(axis=2))))
    rel_sum_err = sum_err / max(float(np.max(np.abs(sim["I_tot_1ms"].sum(axis=2)))), 1e-30)
    if rel_sum_err >= 1e-5:
        raise RuntimeError(f"4-component sum mismatch vs I_tot_1ms: abs={sum_err}, rel={rel_sum_err}")

    discard_steps = int(round(discard_ms / dt_ms))
    sp_eval = sim["spikes"][discard_steps:]
    eval_s = duration_s - (discard_ms / 1000.0)

    pop_rates = {}
    for pname, sl in spec["pop_slices"].items():
        pop_rates[pname] = float(sp_eval[:, sl].sum() / (eval_s * (sl.stop - sl.start)))

    # Analytical g_rec_E / g_ext per layer
    tau_by_rec = np.asarray(spec["receptor_tau_ms"], dtype=np.float64) * 1e-3
    g_ext_nS = float(ext_rate_hz * float(spec["ext_weight_nS"]) * tau_by_rec[0])
    neuron_rates = sp_eval.sum(axis=0) / eval_s
    edge_g_mean = np.asarray(w_trained, dtype=np.float64) * neuron_rates[spec["edge_pre"]] * tau_by_rec[spec["edge_receptor"]]
    mask_ampa = spec["edge_receptor"] == 0
    g_post_ampa = np.bincount(spec["edge_post"][mask_ampa], weights=edge_g_mean[mask_ampa], minlength=spec["n_total"])
    g_rec_E_over_g_ext = {}
    for lay in em.LAYERS:
        lmask = np.asarray([ln == lay for ln in spec["neuron_layer"]], dtype=bool)
        g_rec_E_over_g_ext[lay] = float(np.mean(g_post_ampa[lmask]) / max(g_ext_nS, 1e-12))

    # Post-discard physical field & polarization proxies
    e_rms = np.sqrt(np.mean(sim["E_axis_sq_1ms"][discard_ms:], axis=0))
    i_eph_rms = np.sqrt(np.mean(sim["I_eph_sq_1ms"][discard_ms:], axis=0))
    dv_eph_uV = np.sqrt(np.mean(sim["dV_eph_sq_1ms"][discard_ms:], axis=0)) * 1e3
    i_syn_rms = np.sqrt(np.mean(sim["I_syn_sq_1ms"][discard_ms:], axis=0))
    i_syn_abs = np.mean(sim["I_syn_abs_1ms"][discard_ms:], axis=0)
    g_tot_mean = np.mean(sim["g_tot_1ms"][discard_ms:], axis=0)

    cov_tot = ec.compute_endogenous_covariance_metrics(
        sim["I_tot_1ms"], n_per_layer, FREQS, discard_ms=discard_ms, rng_seed=200 + seed
    )
    comp_dec = ec.decompose_current_components_auto_cross(
        sim["I_4comp_1ms"], n_per_layer, FREQS, discard_ms=discard_ms
    )

    lfp_by_area: dict[str, Any] = {}
    max_endog_err = 0.0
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
        lfp_by_area[area] = {
            "endog": _score_power_map(lfp_res["P_endog"]),
            "m500": _score_power_map(lfp_res["P_m500"]),
            "cross_power_frac_ab": lfp_res["cross_power_frac_ab"],
            "cross_power_frac_gm40": lfp_res["cross_power_frac_gm40"],
        }

    out = {
        "all_finite": sim["all_finite"],
        "max_eph_kirchhoff_err": eph_ops["max_abs_colsum"],
        "max_4comp_sum_err": sum_err,
        "max_pop_sum_rel_err": cov_tot["max_pop_sum_rel_err"],
        "max_comp_decomp_rel_err": comp_dec["max_comp_decomp_rel_err"],
        "max_endog_decomp_rel_err": max_endog_err,
        "pop_rates": pop_rates,
        "g_rec_E_over_g_ext": g_rec_E_over_g_ext,
        "E_axis_rms_mV_mm": {lay: float(e_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "I_eph_rms_pA": {lay: float(i_eph_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "dV_eph_rms_uV": {lay: float(dv_eph_uV[i]) for i, lay in enumerate(em.LAYERS)},
        "I_syn_rms_pA": {lay: float(i_syn_rms[i]) for i, lay in enumerate(em.LAYERS)},
        "I_eph_over_Isyn_rms": {lay: float(i_eph_rms[i] / max(i_syn_rms[i], 1e-30)) for i, lay in enumerate(em.LAYERS)},
        "I_syn_abs_mean_pA": {lay: float(i_syn_abs[i]) for i, lay in enumerate(em.LAYERS)},
        "g_tot_mean_nS": {lay: float(g_tot_mean[i]) for i, lay in enumerate(em.LAYERS)},
        "cov_total_within": cov_tot["within"],
        "cov_total_between": cov_tot["between"],
        "comp_decomp": comp_dec["layers"],
        "lfp": lfp_by_area,
        "spikes_eval": sp_eval,
    }
    if record_q:
        out["q_used_trace"] = sim["q_used_trace"]
    return out


def _aggregate_seed_runs(runs: list[dict[str, Any]], ref_runs: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    out: dict[str, Any] = {
        "n_seeds": len(runs),
        "all_finite": all(r["all_finite"] for r in runs),
        "e_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_E"] for r in runs]) for lay in em.LAYERS},
        "pv_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_PV"] for r in runs]) for lay in em.LAYERS},
        "sst_rates_hz": {lay: _mean_sd([r["pop_rates"][f"{lay}_SST"] for r in runs]) for lay in em.LAYERS},
        "g_rec_E_over_g_ext": {lay: _mean_sd([r["g_rec_E_over_g_ext"][lay] for r in runs]) for lay in em.LAYERS},
        "E_axis_rms_mV_mm": {lay: _mean_sd([r["E_axis_rms_mV_mm"][lay] for r in runs]) for lay in em.LAYERS},
        "I_eph_rms_pA": {lay: _mean_sd([r["I_eph_rms_pA"][lay] for r in runs]) for lay in em.LAYERS},
        "dV_eph_rms_uV": {lay: _mean_sd([r["dV_eph_rms_uV"][lay] for r in runs]) for lay in em.LAYERS},
        "I_eph_over_Isyn_rms": {lay: _mean_sd([r["I_eph_over_Isyn_rms"][lay] for r in runs]) for lay in em.LAYERS},
        "I_syn_abs_mean_pA": {lay: _mean_sd([r["I_syn_abs_mean_pA"][lay] for r in runs]) for lay in em.LAYERS},
        "g_tot_mean_nS": {lay: _mean_sd([r["g_tot_mean_nS"][lay] for r in runs]) for lay in em.LAYERS},
        "cov_total_within": {
            lay: {
                m: _mean_sd([r["cov_total_within"][lay][m] for r in runs])
                for m in ("rho_ab", "rho_gm40", "s_auto_ab", "s_auto_gm40")
            }
            for lay in em.LAYERS
        },
        "comp_decomp": {
            lay: {
                band: {
                    "auto_sum": _mean_sd([r["comp_decomp"][lay][band]["auto_sum"] for r in runs]),
                    "cross_sum": _mean_sd([r["comp_decomp"][lay][band]["cross_sum"] for r in runs]),
                    "cross_frac": _mean_sd([r["comp_decomp"][lay][band]["cross_frac"] for r in runs]),
                    "comp_rho": {
                        c: _mean_sd([r["comp_decomp"][lay][band]["comp_rho"][c] for r in runs])
                        for c in ec.COMP_NAMES
                    },
                    "auto_4x4_mean": np.mean([r["comp_decomp"][lay][band]["auto_4x4"] for r in runs], axis=0).tolist(),
                    "cross_4x4_mean": np.mean([r["comp_decomp"][lay][band]["cross_4x4"] for r in runs], axis=0).tolist(),
                }
                for band in ("ab", "gm40")
            }
            for lay in em.LAYERS
        },
        "lfp": {
            area: {
                "endog": {
                    m: _mean_sd([r["lfp"][area]["endog"][m] for r in runs])
                    for m in ("r_ab", "r_gm40", "ds_ab")
                },
                "m500": {
                    m: _mean_sd([r["lfp"][area]["m500"][m] for r in runs])
                    for m in ("r_ab", "r_gm40", "ds_ab")
                },
                "cross_power_frac_ab": _mean_sd([r["lfp"][area]["cross_power_frac_ab"] for r in runs]),
                "cross_power_frac_gm40": _mean_sd([r["lfp"][area]["cross_power_frac_gm40"] for r in runs]),
            }
            for area in areas
        },
    }
    if ref_runs is not None:
        out["paired_delta_vs_alpha0"] = {
            "spike_diff_count_eval": _mean_sd([
                float(np.sum(r["spikes_eval"] != ref["spikes_eval"]))
                for r, ref in zip(runs, ref_runs)
            ]),
            "E_axis_rms_mV_mm": {
                lay: _mean_sd([r["E_axis_rms_mV_mm"][lay] - ref["E_axis_rms_mV_mm"][lay] for r, ref in zip(runs, ref_runs)])
                for lay in em.LAYERS
            },
            "cov_total_within_rho_ab": {
                lay: _mean_sd([r["cov_total_within"][lay]["rho_ab"] - ref["cov_total_within"][lay]["rho_ab"] for r, ref in zip(runs, ref_runs)])
                for lay in em.LAYERS
            },
            "cov_total_within_rho_gm40": {
                lay: _mean_sd([r["cov_total_within"][lay]["rho_gm40"] - ref["cov_total_within"][lay]["rho_gm40"] for r, ref in zip(runs, ref_runs)])
                for lay in em.LAYERS
            },
            "lfp_endog_r_ab": {
                area: _mean_sd([r["lfp"][area]["endog"]["r_ab"] - ref["lfp"][area]["endog"]["r_ab"] for r, ref in zip(runs, ref_runs)])
                for area in areas
            },
            "lfp_endog_r_gm40": {
                area: _mean_sd([r["lfp"][area]["endog"]["r_gm40"] - ref["lfp"][area]["endog"]["r_gm40"] for r, ref in zip(runs, ref_runs)])
                for area in areas
            },
        }
    return out


def run_all() -> dict[str, Any]:
    t0 = time.time()
    _assert_runtime_and_anti_leakage()

    n_per_layer = 50
    seeds = (1, 2, 3)
    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    pop_data = {
        area: sgf.draw_heterogeneous_macaque_population(
            area, CHANNELS, FREQS, CHANNEL_ORDER, n_cells=n_per_layer, seed=20261210
        )
        for area in areas
    }

    # Verify bitwise parity on seed 1
    spec0 = em.build_independent_column_spec(include_vip=False, n_total=1200, seed=1)
    sample0 = np.concatenate([
        np.arange(spec0["pop_slices"][f"{lay}_E"].start, spec0["pop_slices"][f"{lay}_E"].start + n_per_layer, dtype=np.int32)
        for lay in em.LAYERS
    ])
    parity_max_spike_diff = ec.verify_adex_eph0_parity(
        spec0,
        spec0["edge_weight_nS"],
        ext_rate_hz=1200.0,
        ext_weight_nS=float(spec0["ext_weight_nS"]),
        I_ext_pA=np.zeros(spec0["n_total"], dtype=np.float32),
        sample_e_idx=sample0,
        seed=101,
    )
    if parity_max_spike_diff != 0:
        raise RuntimeError(f"Parity failed: {parity_max_spike_diff}")

    max_eph_kcl = 0.0
    max_4comp_sum = 0.0
    max_pop_sum = 0.0
    max_comp_dec = 0.0
    max_endog_dec = 0.0

    # Part A: Recurrence-strength continuation R0..R4 + 4-component decomposition
    specs_by_seed = {s: em.build_independent_column_spec(include_vip=False, n_total=1200, seed=s) for s in seeds}
    r4_weights_by_seed: dict[int, np.ndarray] = {}
    partA_out: dict[str, Any] = {}

    for rname, cfg in RECURRENCE_LADDER.items():
        seed_runs: list[dict[str, Any]] = []
        for s in seeds:
            spec = specs_by_seed[s]
            is_inh = spec["block_is_inh"][spec["edge_block"]]
            w_init = spec["edge_weight_nS"].copy()
            w_init[~is_inh] *= cfg["w_e_scale"]
            w_init[is_inh] *= cfg["w_i_scale"]
            w_tr = _train_hdp_blind(
                spec,
                w_init,
                ext_rate_hz=cfg["ext_rate_hz"],
                ext_weight_nS=float(spec["ext_weight_nS"]),
                I_ext_pA=np.zeros(spec["n_total"], dtype=np.float32),
                train_seed=s,
            )
            if rname == "R4":
                r4_weights_by_seed[s] = w_tr.copy()
            ev = _evaluate_run(
                spec,
                w_tr,
                ext_rate_hz=cfg["ext_rate_hz"],
                alpha_eph=0.0,
                seed=s,
                pop_data=pop_data,
                n_per_layer=n_per_layer,
            )
            max_eph_kcl = max(max_eph_kcl, ev["max_eph_kirchhoff_err"])
            max_4comp_sum = max(max_4comp_sum, ev["max_4comp_sum_err"])
            max_pop_sum = max(max_pop_sum, ev["max_pop_sum_rel_err"])
            max_comp_dec = max(max_comp_dec, ev["max_comp_decomp_rel_err"])
            max_endog_dec = max(max_endog_dec, ev["max_endog_decomp_rel_err"])
            seed_runs.append(ev)

        partA_out[rname] = {"config": cfg, **_aggregate_seed_runs(seed_runs)}

    # Part B: Frozen-reference acute ephaptic sweep on R4 (alpha=0..1) + replay controls
    r4_ext = RECURRENCE_LADDER["R4"]["ext_rate_hz"]
    alphas = (0.0, 0.25, 0.50, 0.75, 1.0)
    acute_runs_by_alpha: dict[float, list[dict[str, Any]]] = {a: [] for a in alphas}
    q_traces_alpha1: dict[int, np.ndarray] = {}

    for a in alphas:
        for s in seeds:
            ev = _evaluate_run(
                specs_by_seed[s],
                r4_weights_by_seed[s],
                ext_rate_hz=r4_ext,
                alpha_eph=a,
                seed=s,
                pop_data=pop_data,
                n_per_layer=n_per_layer,
                record_q=(a == 1.0),
            )
            max_eph_kcl = max(max_eph_kcl, ev["max_eph_kirchhoff_err"])
            max_4comp_sum = max(max_4comp_sum, ev["max_4comp_sum_err"])
            max_pop_sum = max(max_pop_sum, ev["max_pop_sum_rel_err"])
            max_comp_dec = max(max_comp_dec, ev["max_comp_decomp_rel_err"])
            max_endog_dec = max(max_endog_dec, ev["max_endog_decomp_rel_err"])
            if a == 1.0:
                q_traces_alpha1[s] = ev.pop("q_used_trace")
            acute_runs_by_alpha[a].append(ev)

    ref_runs_a0 = acute_runs_by_alpha[0.0]
    ref_runs_a1 = acute_runs_by_alpha[1.0]

    # Replay controls at alpha = 1.0
    replay_self_max_spike_diff = 0
    cross_runs: list[dict[str, Any]] = []
    rev_runs: list[dict[str, Any]] = []

    for idx_s, s in enumerate(seeds):
        ev_self = _evaluate_run(
            specs_by_seed[s],
            r4_weights_by_seed[s],
            ext_rate_hz=r4_ext,
            alpha_eph=1.0,
            seed=s,
            pop_data=pop_data,
            n_per_layer=n_per_layer,
            q_replay=q_traces_alpha1[s],
        )
        sdiff = int(np.max(np.abs(ev_self["spikes_eval"].astype(np.int32) - ref_runs_a1[idx_s]["spikes_eval"].astype(np.int32))))
        replay_self_max_spike_diff = max(replay_self_max_spike_diff, sdiff)

        other_seed = seeds[(idx_s + 1) % len(seeds)]
        ev_cross = _evaluate_run(
            specs_by_seed[s],
            r4_weights_by_seed[s],
            ext_rate_hz=r4_ext,
            alpha_eph=1.0,
            seed=s,
            pop_data=pop_data,
            n_per_layer=n_per_layer,
            q_replay=q_traces_alpha1[other_seed],
        )
        cross_runs.append(ev_cross)

        ev_rev = _evaluate_run(
            specs_by_seed[s],
            r4_weights_by_seed[s],
            ext_rate_hz=r4_ext,
            alpha_eph=1.0,
            seed=s,
            pop_data=pop_data,
            n_per_layer=n_per_layer,
            q_replay=q_traces_alpha1[s][::-1].copy(),
        )
        rev_runs.append(ev_rev)

    if replay_self_max_spike_diff != 0:
        raise RuntimeError(f"Replay self-consistency failed: {replay_self_max_spike_diff}")

    partB_acute = {}
    for a in alphas:
        key = f"alpha_{str(a).replace('.', 'p')}"
        partB_acute[key] = _aggregate_seed_runs(acute_runs_by_alpha[a], ref_runs=ref_runs_a0)

    partB_controls = {
        "replay_self_max_spike_diff": replay_self_max_spike_diff,
        "replay_cross_seed_open_loop": _aggregate_seed_runs(cross_runs, ref_runs=ref_runs_a0),
        "replay_time_reversed_open_loop": _aggregate_seed_runs(rev_runs, ref_runs=ref_runs_a0),
    }

    out = {
        "schema": "lansa_recurrence_and_ephaptic_dissection_v1",
        "backend": jax.default_backend(),
        "anti_leakage_checked": True,
        "parity_max_spike_diff": parity_max_spike_diff,
        "replay_self_max_spike_diff": replay_self_max_spike_diff,
        "max_eph_kirchhoff_err": max_eph_kcl,
        "max_4comp_sum_err": max_4comp_sum,
        "max_pop_sum_rel_err": max_pop_sum,
        "max_comp_decomp_rel_err": max_comp_dec,
        "max_endog_decomp_rel_err": max_endog_dec,
        "n_per_layer_sampled": n_per_layer,
        "runtime_sec": float(time.time() - t0),
        "partA_recurrence_continuation": partA_out,
        "partB_acute_ephaptic_sweep": partB_acute,
        "partB_open_loop_replay_controls": partB_controls,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all()
    print(json.dumps({
        "backend": res["backend"],
        "parity_max_spike_diff": res["parity_max_spike_diff"],
        "replay_self_max_spike_diff": res["replay_self_max_spike_diff"],
        "max_eph_kirchhoff_err": res["max_eph_kirchhoff_err"],
        "max_4comp_sum_err": res["max_4comp_sum_err"],
        "max_pop_sum_rel_err": res["max_pop_sum_rel_err"],
        "max_comp_decomp_rel_err": res["max_comp_decomp_rel_err"],
        "max_endog_decomp_rel_err": res["max_endog_decomp_rel_err"],
        "runtime_sec": res["runtime_sec"],
    }, indent=2))
