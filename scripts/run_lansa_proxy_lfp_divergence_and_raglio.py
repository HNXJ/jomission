#!/usr/bin/env python3
"""Lane B: 7-rung Proxy-LFP Divergence Decomposition & Raglio et al. (2026) Causal Kernel Test."""
from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import jax
import jax.numpy as jnp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
for p in (str(ROOT), str(JAXFNE_REPO), str(ROOT / "scripts")):
    if p not in sys.path:
        sys.path.insert(0, p)

import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_node0_replay as n0r  # noqa: E402
import lansa_node0c_factorial as n0c  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402
from jaxfne import emitters_adex as ea  # noqa: E402
from jomission.laminar import emergence_adex as em  # noqa: E402

OUT_DIR = ROOT / "results" / "lansa_divergence"
OUT_JSON = OUT_DIR / "proxy_lfp_divergence_and_raglio_v2_summary.json"
OUT_FIG = OUT_DIR / "fig_proxy_lfp_divergence_and_raglio_v2.png"

FREQS = sc.F.astype(np.float64)
B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
B_GM50 = (FREQS >= 50.0) & (FREQS <= 150.0)
TGT_AB = sc.PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = sc.PROTO[:, B_GM40].mean(axis=1)
TGT_GM50 = sc.PROTO[:, B_GM50].mean(axis=1)


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    den = float(np.sqrt(np.dot(ac, ac) * np.dot(bc, bc)))
    return 0.0 if den == 0.0 else float(np.dot(ac, bc) / den)


def _score_kernel_S(S_mean: np.ndarray, K: np.ndarray) -> tuple[float, float, float]:
    """Score K [M, 150, 9] against S_mean [150, 9, 9]."""
    P = np.einsum("cfi,fij,cfj->cf", K, S_mean, K.conj()).real
    R = P / np.maximum(P.max(axis=0, keepdims=True), 1e-30)
    if K.shape[0] == 21:
        rab = _pearson(R[:, B_AB].mean(axis=1), TGT_AB)
        rgm40 = _pearson(R[:, B_GM40].mean(axis=1), TGT_GM40)
        rgm50 = _pearson(R[:, B_GM50].mean(axis=1), TGT_GM50)
    else:
        tgt_ab = 0.5 * (TGT_AB[:-1] + TGT_AB[1:]) if K.shape[0] == 20 else TGT_AB[1:-1]
        tgt_g4 = 0.5 * (TGT_GM40[:-1] + TGT_GM40[1:]) if K.shape[0] == 20 else TGT_GM40[1:-1]
        tgt_g5 = 0.5 * (TGT_GM50[:-1] + TGT_GM50[1:]) if K.shape[0] == 20 else TGT_GM50[1:-1]
        rab = _pearson(R[:, B_AB].mean(axis=1), tgt_ab)
        rgm40 = _pearson(R[:, B_GM40].mean(axis=1), tgt_g4)
        rgm50 = _pearson(R[:, B_GM50].mean(axis=1), tgt_g5)
    return rab, rgm40, rgm50


def _seed_stats_10(vals: list[float], rng: np.random.Generator) -> dict:
    arr = np.asarray(vals, dtype=np.float64)
    n = arr.size
    boot = np.mean(arr[rng.integers(0, n, size=(2000, n))], axis=1)
    q25, q75 = np.percentile(arr, [25.0, 75.0])
    ci_lo, ci_hi = np.percentile(boot, [2.5, 97.5])
    return {
        "values": [float(v) for v in arr],
        "mean": float(np.mean(arr)),
        "sd": float(np.std(arr, ddof=1) if n > 1 else 0.0),
        "median": float(np.median(arr)),
        "iqr": float(q75 - q25),
        "ci95_boot": [float(ci_lo), float(ci_hi)],
    }


def run_part_b1_7rung_ladder() -> dict:
    """Frozen-activity 7-rung decomposition on retained Stage2:Ref (n=10) archives."""
    sealed_ra = json.loads((ROOT / "results/lansa_nulls/forward_lfp_route_a/summary.json").read_text(encoding="utf-8"))
    prim_inv, pinned_shas = n0r.load_primary_archive_inventory()
    s2_runs = [(c, a, s, npz, js) for (c, a, s, npz, js) in prim_inv if c == "Stage2" and a == "Ref"]
    if len(s2_runs) != 10:
        raise RuntimeError(f"Expected 10 Stage2:Ref runs, found {len(s2_runs)}")

    zu_rws = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K_rws_3 = np.exp(-((mf.CHANNELS[:, None] - zu_rws[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    # Expand K_rws_3 [21, 3] to [21, 150, 9] for Rung 1b signed biophysical current
    K_rws_9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
    for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
        ui = ra.MODULES.index(u)
        K_rws_9[:, :, ci] = K_rws_3[:, ui : ui + 1]

    # Rung 2: Unconserved 1/r monopole kernel (r0=0.10 mm = 100 um)
    z_contacts_um = ra.Z_CONTACTS_UM
    z_soma_um = np.array([-400.0, 0.0, 300.0])  # Note: pia-positive -> S=+700, M=0, D=-525 in M_star
    z_soma_mstar = np.array([ra.MORPHOLOGIES["M_star_pyramidal"][u][1] for u in ra.MODULES], dtype=np.float64)
    K_mono_9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
    for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
        ui = ra.MODULES.index(u)
        dist = np.sqrt((z_contacts_um - z_soma_mstar[ui]) ** 2 + 100.0 ** 2)
        K_mono_9[:, :, ci] = (1e-3 / (4.0 * np.pi * 0.3 * dist))[:, None]

    # Rung 3 & 6: Conservation-closed node0c kernels
    k_dict, _ = n0c.build_node0c_kernels()
    Kp = k_dict["primary_grid"]  # (T=4, K=3, G=3, M=4, R=3, 21, 150, 9)
    K_som_uni = Kp[2, 1, 1, 0, 0]     # somatic, 15ms, 150, L5E_mean, unipolar
    K_ap_uni = Kp[0, 1, 1, 0, 0]      # distal_apical, 15ms, 150, L5E_mean, unipolar
    K_ap_gt = Kp[0, 1, 1, 0, 1]       # 200 um guide tube
    K_ap_pia = Kp[0, 1, 1, 0, 2]      # 0 um pia
    K_ap_car = K_ap_uni - K_ap_uni.mean(axis=0, keepdims=True)
    K_ap_bip = K_ap_uni[1:] - K_ap_uni[:-1]
    K_ap_csd = -(K_ap_uni[2:] - 2.0 * K_ap_uni[1:-1] + K_ap_uni[:-2])

    # Rung 5: Distributed apical return L_ap in {0.15, 0.30, 0.60, 1.00} mm on deep sink +0.30 mm
    z_mm = mf.CHANNELS
    r0_mm = 0.10
    dist_ap_kernels: dict[str, np.ndarray] = {}
    for lap in (0.15, 0.30, 0.60, 1.00):
        # Deep sink at +0.30 mm, uniform distributed apical return over [+0.30 - lap, +0.30]
        # Exact Kirchhoff arsinh form from lansa_t4_analytical
        z_snk = 0.30
        k_d = (-1.0 / np.sqrt((z_mm - z_snk) ** 2 + r0_mm ** 2)) + (
            1.0 / lap * (np.arcsinh((z_snk - z_mm) / r0_mm) - np.arcsinh((z_snk - lap - z_mm) / r0_mm))
        )
        # S and M keep compact dipoles (somatic vs apical 0.15 mm)
        k_s = -1.0 / np.sqrt((z_mm + 0.40) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.55) ** 2 + r0_mm ** 2)
        k_m = -1.0 / np.sqrt((z_mm - 0.00) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.15) ** 2 + r0_mm ** 2)
        Kd = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
        for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
            Kd[:, :, ci] = (k_s if u == "S" else (k_m if u == "M" else k_d))[:, None]
        dist_ap_kernels[f"dist_apical_L{int(round(lap*100)):03d}"] = Kd

    rung_names = [
        "R0_rws_Lminus_s015",
        "R1a_rws_unsigned_Lplus",
        "R1b_rws_biophys_signed",
        "R2_monopole_1overr",
        "R3a_closed_somatic_uni",
        "R3b_closed_apical_uni",
        "R4a_apical_diag_only",
        "R4b_apical_within_only",
        "R6a_apical_gt200",
        "R6b_apical_pia0",
        "R6c_apical_car",
        "R6d_apical_bipolar",
        "R6e_apical_csd1d",
    ] + list(dist_ap_kernels.keys())

    acc: dict[str, list[tuple[float, float, float]]] = {k: [] for k in rung_names}
    max_coh_alg_err = 0.0

    for _c, _a, _s, npz_p, json_p in s2_runs:
        tag = npz_p.stem
        if s1.sha256_file(npz_p) != pinned_shas[tag]:
            raise RuntimeError(f"SHA mismatch on {tag}")
        rec = json.loads(json_p.read_text(encoding="utf-8"))
        dt_ms = float(rec["dt_ms"])
        with np.load(npz_p) as zf:
            g_nS = np.asarray(zf["g_nS"], dtype=np.float64)

        # Rung 0 & 1a: RWS L- and L+ (6-ms shifted)
        ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(ra.MODULES))
        _, Fa = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
        _, Fg = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
        Flm = 65.0 * Fa - 24.75 * Fg
        Flp = 65.0 * Fa + 24.75 * Fg
        Slm = np.einsum("wkfu,wkfv->wfuv", Flm, Flm.conj()).mean(axis=0) / float(Flm.shape[1])
        Slp = np.einsum("wkfu,wkfv->wfuv", Flp, Flp.conj()).mean(axis=0) / float(Flp.shape[1])
        Rlm = sc.rp_map(Slm, K_rws_3)
        Rlp = sc.rp_map(Slp, K_rws_3)
        acc["R0_rws_Lminus_s015"].append((
            _pearson(Rlm[:, B_AB].mean(axis=1), TGT_AB),
            _pearson(Rlm[:, B_GM40].mean(axis=1), TGT_GM40),
            _pearson(Rlm[:, B_GM50].mean(axis=1), TGT_GM50),
        ))
        acc["R1a_rws_unsigned_Lplus"].append((
            _pearson(Rlp[:, B_AB].mean(axis=1), TGT_AB),
            _pearson(Rlp[:, B_GM40].mean(axis=1), TGT_GM40),
            _pearson(Rlp[:, B_GM50].mean(axis=1), TGT_GM50),
        ))

        # 9-ch DPSS cross-spectrum at V0=-65 mV
        g_9, rev_9 = ra.extract_grouped_conductances(g_nS, rec)
        _, F_g = rws.dpss_rfft(rws.bin_1ms_post_discard(g_9, dt_ms, 2.0))
        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_mean = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()).mean(axis=0) / float(I_65.shape[1])

        # Rung 4: Coherence masks
        idx9 = np.arange(9)
        S_diag = np.zeros_like(S_mean)
        S_diag[:, idx9, idx9] = S_mean[:, idx9, idx9]
        w_mask = np.zeros((9, 9), dtype=bool)
        for b in range(3):
            w_mask[3 * b : 3 * (b + 1), 3 * b : 3 * (b + 1)] = True
        S_within = S_mean * w_mask[None, :, :]
        S_inter = S_mean * (~w_mask)[None, :, :]

        P_full = np.einsum("cfi,fij,cfj->cf", K_ap_uni, S_mean, K_ap_uni.conj()).real
        P_within = np.einsum("cfi,fij,cfj->cf", K_ap_uni, S_within, K_ap_uni.conj()).real
        P_inter = np.einsum("cfi,fij,cfj->cf", K_ap_uni, S_inter, K_ap_uni.conj()).real
        max_coh_alg_err = max(max_coh_alg_err, float(np.max(np.abs(P_full - (P_within + P_inter)))))

        kernel_map = {
            "R1b_rws_biophys_signed": (S_mean, K_rws_9),
            "R2_monopole_1overr": (S_mean, K_mono_9),
            "R3a_closed_somatic_uni": (S_mean, K_som_uni),
            "R3b_closed_apical_uni": (S_mean, K_ap_uni),
            "R4a_apical_diag_only": (S_diag, K_ap_uni),
            "R4b_apical_within_only": (S_within, K_ap_uni),
            "R6a_apical_gt200": (S_mean, K_ap_gt),
            "R6b_apical_pia0": (S_mean, K_ap_pia),
            "R6c_apical_car": (S_mean, K_ap_car),
            "R6d_apical_bipolar": (S_mean, K_ap_bip),
            "R6e_apical_csd1d": (S_mean, K_ap_csd),
        }
        for dk, Kd in dist_ap_kernels.items():
            kernel_map[dk] = (S_mean, Kd)

        for rname, (Sm, Km) in kernel_map.items():
            acc[rname].append(_score_kernel_S(Sm, Km))

        del g_nS, ga, gg, Fa, Fg, Flm, Flp, Slm, Slp, g_9, F_g, I_65, S_mean
        gc.collect()

    r0_ab = float(np.mean([x[0] for x in acc["R0_rws_Lminus_s015"]]))
    sealed_ab = float(sealed_ra["groups"]["Stage2:Ref"]["rws"]["Lminus_s015"]["mean_r_ab"])
    rung0_err = abs(r0_ab - sealed_ab)
    if rung0_err >= 1e-12:
        raise RuntimeError(f"Rung 0 parity failed: {r0_ab} vs {sealed_ab} (err={rung0_err:.3e})")

    boot_rng = np.random.default_rng(20261210)
    rungs_summary = {
        rn: {
            "r_ab": float(np.mean([x[0] for x in vals])),
            "r_gm_40_100": float(np.mean([x[1] for x in vals])),
            "r_gm_50_150": float(np.mean([x[2] for x in vals])),
            "r_ab_stats": _seed_stats_10([x[0] for x in vals], boot_rng),
            "r_gm_40_100_stats": _seed_stats_10([x[1] for x in vals], boot_rng),
            "r_gm_50_150_stats": _seed_stats_10([x[2] for x in vals], boot_rng),
        }
        for rn, vals in acc.items()
    }
    return {
        "n_seeds": len(s2_runs),
        "gt200_reference_um": -200.0,
        "parity_rung0_err": rung0_err,
        "coherence_algebraic_max_err": max_coh_alg_err,
        "rungs": rungs_summary,
    }


def _simulate_adex_with_currents(
    spec: dict,
    edge_weight_nS: np.ndarray,
    *,
    dt_ms: float = 0.2,
    duration_s: float = 8.0,
    discard_s: float = 2.0,
    drive_scale: float = 1.0,
    seed: int = 1,
    ablate_adapt: bool = False,
) -> dict[str, np.ndarray]:
    """Run AdEx column and record 2ms-binned layer rates, V, w, and exact transmembrane currents."""
    n_steps = int(round((duration_s * 1000.0) / dt_ms))
    bin_steps = int(round(2.0 / dt_ms))  # 10 steps per 2ms bin
    n_bins = n_steps // bin_steps
    discard_bins = int(round((discard_s * 1000.0) / 2.0))

    params = spec["params"]
    if ablate_adapt:
        params = params._replace(
            a_nS=jnp.zeros_like(params.a_nS),
            b_pA=jnp.zeros_like(params.b_pA),
        )

    N = spec["n_total"]
    R = len(spec["receptor_tau_ms"])
    dtype = jnp.float32
    pre_j = jnp.asarray(spec["edge_pre"], jnp.int32)
    post_j = jnp.asarray(spec["edge_post"], jnp.int32)
    seg_j = post_j * R + jnp.asarray(spec["edge_receptor"], jnp.int32)
    wmag = jnp.abs(jnp.asarray(edge_weight_nS, dtype))
    lag_j = jnp.full((spec["edge_pre"].size,), int(round(em.DELAY_MS / dt_ms)), dtype=jnp.int32)
    d_ext = int(round(em.DELAY_MS / dt_ms))
    L = d_ext
    decay_j = jnp.asarray(np.exp(-dt_ms / np.asarray(spec["receptor_tau_ms"], dtype=np.float64)), dtype)
    rev_j = jnp.asarray(spec["receptor_reversal_mV"], dtype)
    lam_f = float(spec["ext_rate_hz_base"] * drive_scale * (dt_ms / 1000.0))
    targets_j = jnp.asarray(spec["ext_targets"], jnp.int32)
    w_ext_j = float(spec["ext_weight_nS"])

    layer_masks = jnp.asarray(
        np.stack([np.asarray([ln == l for ln in spec["neuron_layer"]], dtype=np.float32) for l in em.LAYERS], axis=0)
    )  # [3, N]

    def _step(carry, _):
        V, w, ref, g, ring, ering, t, rkey = carry
        rkey, ks = jax.random.split(rkey)
        arrived_f = ring[(t - lag_j) % L, pre_j].astype(dtype)
        added = jax.ops.segment_sum(wmag * arrived_f, seg_j, num_segments=N * R).reshape(N, R)
        g = g * decay_j[None, :] + added
        earr = ering[(t - d_ext) % L].astype(dtype)
        g = g.at[targets_j, 0].add(w_ext_j * earr)

        I_syn_dyn = jnp.sum(g * (rev_j[None, :] - V[:, None]), axis=1)
        I_syn_fix = jnp.sum(g * (rev_j[None, :] - (-65.0)), axis=1)
        I_leak = params.gL_nS * (params.EL_mV - V)
        is_lif = params.Delta_mV == 0.0
        safe_delta = jnp.where(is_lif, jnp.ones_like(params.Delta_mV), params.Delta_mV)
        arg_exp = jnp.minimum((V - params.VT_mV) / safe_delta, 20.0)
        I_exp = jnp.where(is_lif, jnp.zeros_like(arg_exp), params.gL_nS * params.Delta_mV * jnp.exp(arg_exp))
        I_adapt = -w

        (V_new, w_new, ref_new), spk = ea.adex_step((V, w, ref), I_syn_dyn, params, dt_ms)
        I_cap = params.C_pF * (V_new - V) / dt_ms  # capacitive displacement current

        # Exact discrete KCL check on active non-spiking steps (I_m === 0 in 1-comp AdEx)
        active_non_spk = (ref <= 0) & (~spk)
        kcl_rhs = I_leak + I_exp + I_adapt + I_syn_dyn
        kcl_err_step = jnp.max(jnp.where(active_non_spk, jnp.abs(I_cap - kcl_rhs), 0.0))
        spk_reset_imp_step = jnp.sum(jnp.where(spk, jnp.abs(I_cap - kcl_rhs), 0.0)) / jnp.maximum(jnp.sum(spk.astype(dtype)), 1.0)

        ring = ring.at[t % L].set(spk)
        extc = jax.random.poisson(ks, lam_f, shape=(targets_j.shape[0],)).astype(jnp.int32)
        ering = ering.at[t % L].set(extc)

        # Layer-summed observables [3]
        spk_3 = layer_masks @ spk.astype(dtype)
        syn_fix_3 = layer_masks @ I_syn_fix
        syn_dyn_3 = layer_masks @ I_syn_dyn
        leak_3 = layer_masks @ I_leak
        adapt_3 = layer_masks @ I_adapt
        exp_3 = layer_masks @ I_exp
        obs = jnp.stack([spk_3, syn_fix_3, syn_dyn_3, leak_3, adapt_3, exp_3], axis=0)  # [6, 3]
        return (V_new, w_new, ref_new, g, ring, ering, t + 1, rkey), (obs, kcl_err_step, spk_reset_imp_step)

    carry0 = (
        jnp.asarray(params.EL_mV, dtype),
        jnp.zeros((N,), dtype),
        jnp.zeros((N,), jnp.int32),
        jnp.zeros((N, R), dtype),
        jnp.zeros((L, N), bool),
        jnp.zeros((L, targets_j.shape[0]), jnp.int32),
        jnp.int32(0),
        jax.random.PRNGKey(int(seed)),
    )

    @jax.jit
    def _run_sim(c0):
        _, (ys, kcl_errs, reset_imps) = jax.lax.scan(_step, c0, None, length=n_bins * bin_steps)
        # Bin to 2 ms: sum spikes, mean currents
        ys_b = ys.reshape(n_bins, bin_steps, 6, 3)
        spk_2ms = ys_b[:, :, 0, :].sum(axis=1) / 0.002  # Hz summed
        cur_2ms = ys_b[:, :, 1:, :].mean(axis=1)         # [n_bins, 5, 3]
        return spk_2ms, cur_2ms, jnp.max(kcl_errs), jnp.mean(reset_imps)

    spk_2ms, cur_2ms, max_kcl_err, mean_reset_imp = _run_sim(carry0)
    spk_np = np.asarray(spk_2ms)[discard_bins:]
    cur_np = np.asarray(cur_2ms)[discard_bins:]
    return {
        "rates_3": spk_np,          # [T, 3]
        "syn_fix_3": cur_np[:, 0],  # [T, 3]
        "syn_dyn_3": cur_np[:, 1],  # [T, 3]
        "leak_3": cur_np[:, 2],     # [T, 3]
        "adapt_3": cur_np[:, 3],    # [T, 3]
        "exp_3": cur_np[:, 4],      # [T, 3]
        "max_active_nonspiking_kcl_err_pA": float(max_kcl_err),
        "mean_spike_reset_impulse_pA": float(mean_reset_imp),
    }


def _block_avg_5ms(arr: np.ndarray) -> np.ndarray:
    """Anti-aliased 2 ms -> 5 ms block average (repeat to 1 ms, average 5 consecutive 1 ms bins)."""
    up = np.repeat(arr, 2, axis=0)
    n5 = (up.shape[0] // 5) * 5
    return up[:n5].reshape((n5 // 5, 5) + up.shape[1:]).mean(axis=1)


def _raglio_fir_eval(
    X_list: list[np.ndarray],
    y_target: np.ndarray,
    *,
    n_lags: int = 60,
    include_lag0: bool = True,
    already_5ms: bool = False,
    ridge_mults: tuple[float, ...] = (1e-2, 1e-1, 1.0, 10.0, 100.0, 1e3, 1e4),
) -> tuple[dict[str, float], np.ndarray]:
    """Qualified causal FIR: 5 ms anti-aliased bins, train-only z-score, 4-fold blocked ridge CV, untouched test."""
    if already_5ms:
        X = np.concatenate(X_list, axis=1)
        y = np.asarray(y_target, dtype=np.float64)
    else:
        X = np.concatenate([_block_avg_5ms(x) for x in X_list], axis=1)
        y = _block_avg_5ms(y_target[:, None])[:, 0]

    T = y.shape[0]
    n_feat = X.shape[1]
    t_tr_end = int(0.60 * T)
    t_te_start = t_tr_end + n_lags + 2

    # Train-only z-scoring (zero test leakage)
    x_mu = X[:t_tr_end].mean(axis=0, keepdims=True)
    x_sd = np.maximum(X[:t_tr_end].std(axis=0, keepdims=True), 1e-8)
    y_mu = float(y[:t_tr_end].mean())
    y_sd = max(float(y[:t_tr_end].std()), 1e-8)
    X = (X - x_mu) / x_sd
    y = (y - y_mu) / y_sd

    def _design(t0: int, t1: int) -> tuple[np.ndarray, np.ndarray]:
        rows, tgts = [], []
        for t in range(t0, t1):
            rows.append(X[t - n_lags + 1 : t + 1][::-1].reshape(-1))
            tgts.append(y[t] if include_lag0 else y[t + 1])
        return np.stack(rows, axis=0), np.asarray(tgts, dtype=np.float64)

    X_tr, y_tr = _design(n_lags, t_tr_end)
    X_te, y_te = _design(t_te_start, T - 1)
    n_tr, p_dim = X_tr.shape

    # Temporally blocked 4-fold CV with n_lags+2 guard gap around each validation block
    n_folds = 4
    fold_len = n_tr // n_folds
    gap = n_lags + 2
    best_mult = ridge_mults[0]
    best_cv_r2 = -1e18
    eye_p = np.eye(p_dim, dtype=np.float64)
    for mult in ridge_mults:
        fold_r2s = []
        for fi in range(n_folds):
            v0 = fi * fold_len
            v1 = (fi + 1) * fold_len if fi < n_folds - 1 else n_tr
            mask_tr = np.ones(n_tr, dtype=bool)
            mask_tr[max(0, v0 - gap) : min(n_tr, v1 + gap)] = False
            Xf_tr, yf_tr = X_tr[mask_tr], y_tr[mask_tr]
            Xf_va, yf_va = X_tr[v0:v1], y_tr[v0:v1]
            lam = mult * float(Xf_tr.shape[0])
            wf = np.linalg.solve(Xf_tr.T @ Xf_tr + lam * eye_p, Xf_tr.T @ yf_tr)
            yp_v = Xf_va @ wf
            ss_r = float(np.sum((yf_va - yp_v) ** 2))
            ss_t = max(float(np.sum((yf_va - np.mean(yf_va)) ** 2)), 1e-12)
            fold_r2s.append(1.0 - ss_r / ss_t)
        mean_cv = float(np.mean(fold_r2s))
        if mean_cv > best_cv_r2:
            best_cv_r2 = mean_cv
            best_mult = float(mult)

    lam = best_mult * float(n_tr)
    w = np.linalg.solve(X_tr.T @ X_tr + lam * eye_p, X_tr.T @ y_tr)
    y_pred = X_te @ w

    rho = _pearson(y_te, y_pred)
    ss_res = float(np.sum((y_te - y_pred) ** 2))
    ss_tot = max(float(np.sum((y_te - np.mean(y_te)) ** 2)), 1e-12)
    r2 = 1.0 - ss_res / ss_tot

    # Fast (0-30 ms -> lags 0..5 at 5ms) vs Slow (30-300 ms -> lags 6..59) kernel energy share
    w_lag = w.reshape(n_lags, n_feat)
    e_lag = np.sum(w_lag ** 2, axis=1)
    e_tot = max(float(np.sum(e_lag)), 1e-12)
    fast_share = float(np.sum(e_lag[:6]) / e_tot)
    slow_share = float(np.sum(e_lag[6:]) / e_tot)
    return {
        "n_tr": int(n_tr),
        "p_dim": int(p_dim),
        "best_ridge_mult": best_mult,
        "cv_r2": best_cv_r2,
        "rho_test": rho,
        "r2_test": r2,
        "fast_0_30ms_share": fast_share,
        "slow_30_300ms_share": slow_share,
    }, w


def _run_synthetic_positive_control() -> dict:
    """Synthetic positive control: 3 AR(1) channels at 5 ms, known fast (15 ms) + slow (120 ms) kernel."""
    rng = np.random.default_rng(20261210)
    T_5ms = 4000  # 20.0 s at 5 ms
    n_lags = 60   # 300 ms
    X = np.zeros((T_5ms, 3), dtype=np.float64)
    for t in range(1, T_5ms):
        X[t] = 0.72 * X[t - 1] + rng.normal(0.0, 1.0, size=3)
    lags_ms = np.arange(n_lags, dtype=np.float64) * 5.0
    w_true = np.zeros((n_lags, 3), dtype=np.float64)
    w_true[:, 0] = 0.8 * np.exp(-lags_ms / 15.0)
    w_true[:, 1] = -0.6 * np.exp(-lags_ms / 120.0)
    w_true[:, 2] = 0.35 * np.exp(-lags_ms / 40.0)
    w_flat = w_true.reshape(-1)
    e_true = np.sum(w_true ** 2, axis=1)
    true_fast = float(np.sum(e_true[:6]) / np.sum(e_true))
    true_slow = float(np.sum(e_true[6:]) / np.sum(e_true))

    y_clean = np.zeros(T_5ms, dtype=np.float64)
    for t in range(n_lags, T_5ms):
        y_clean[t] = float(X[t - n_lags + 1 : t + 1][::-1].reshape(-1) @ w_flat)
    sig_std = float(np.std(y_clean[n_lags:]))

    out = {"true_fast_0_30ms_share": true_fast, "true_slow_30_300ms_share": true_slow}
    for snr in (10.0, 2.0):
        y_obs = y_clean + rng.normal(0.0, sig_std / np.sqrt(snr), size=T_5ms)
        res, w_est = _raglio_fir_eval([X], y_obs, n_lags=n_lags, include_lag0=True, already_5ms=True)
        cos_sim = float(np.dot(w_est, w_flat) / (np.linalg.norm(w_est) * np.linalg.norm(w_flat)))
        res["kernel_cosine_sim"] = cos_sim
        out[f"snr_{int(snr)}"] = res
    return out


def run_part_b2_currents_and_raglio() -> dict:
    """Part B2: AdEx frozen-replay current decomposition, interactive adapt ablation, and Raglio FIR."""
    yd = json.loads((ROOT / "docs/laminar_motif/data/lansa_lfp_Y.json").read_text(encoding="utf-8"))
    proto_depths = np.asarray(yd["axes"]["bin_center_rel_L4"], dtype=float)
    proto_freqs = np.asarray(yd["axes"]["freq_hz"], dtype=float)
    proto_21x150 = np.asarray(yd["Y"], dtype=float).mean(axis=2)

    z_layers = np.array([-0.40, 0.00, 0.30])
    K_rws = np.exp(-((proto_depths[:, None] - z_layers[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    assert abs(float(proto_depths[0]) - (-0.60)) < 1e-12
    K_unip = em.dipole_kernel_at(proto_depths, z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_ref_gt200 = em.dipole_kernel_at(np.array([-0.80]), z_layers, r0_mm=0.10, apical_offset_mm=0.15)
    K_gt200 = K_unip - K_ref_gt200

    def _score_21_signal(sig_3xt: np.ndarray, K_21x3: np.ndarray) -> tuple[float, float, np.ndarray]:
        phi = K_21x3 @ sig_3xt.T
        fw, psd = signal.welch(phi, fs=500.0, nperseg=min(500, phi.shape[1]), scaling="spectrum", axis=1)
        fm = (fw >= 4.0) & (fw <= 150.0)
        fe = fw[fm]
        pn = psd[:, fm] / np.maximum(psd[:, fm].max(axis=0, keepdims=True), 1e-30)
        pr = np.stack([np.interp(fe, proto_freqs, proto_21x150[ci]) for ci in range(21)], axis=0)
        rab = _pearson(pn[:, (fe >= 10.0) & (fe <= 30.0)].mean(axis=1), pr[:, (fe >= 10.0) & (fe <= 30.0)].mean(axis=1))
        rgm = _pearson(pn[:, (fe >= 40.0) & (fe <= 100.0)].mean(axis=1), pr[:, (fe >= 40.0) & (fe <= 100.0)].mean(axis=1))
        return rab, rgm, phi[10]  # L4 center contact time series

    synth_ctrl = _run_synthetic_positive_control()
    rule_name = em.register_homeostatic_ei_hdp_rule()
    comp_keys = ("syn_fix", "syn_dyn", "syn_plus_leak", "syn_plus_adapt", "syn_plus_exp")
    frozen_acc: dict[str, list[tuple[float, float]]] = {k: [] for k in comp_keys}
    abl_acc: list[tuple[float, float]] = []
    kcl_errs: list[float] = []
    reset_imps: list[float] = []
    raglio_acc: dict[str, dict[str, list[dict]]] = {
        f"{tgt}_{lag}": {p: [] for p in ("rates_only", "rates_plus_syn", "rates_plus_adapt")}
        for tgt in ("base_rws", "base_syn_lfp", "base_syn_adapt_lfp", "elev_syn_lfp")
        for lag in ("k0", "k1")
    }

    for s in (1, 2, 3):
        spec = em.build_independent_column_spec(include_vip=False, n_total=1200, seed=100 * s)
        # Brief HDP equilibration (4x3s) to operate in physiological rate regime
        delays = np.full(spec["edge_pre"].size, int(round(em.DELAY_MS / 0.2)), dtype=np.int32)
        is_inh = spec["block_is_inh"][spec["edge_block"]].astype(np.float32)
        w_curr = spec["edge_weight_nS"].copy()
        for bi in range(4):
            h_out = ea.simulate_adex_hdp_registered(
                spec["params"], n_steps=15000, dt_ms=0.2,
                edge_pre=spec["edge_pre"], edge_post=spec["edge_post"],
                edge_weight_nS=w_curr, edge_receptor=spec["edge_receptor"],
                edge_delay_steps=delays, receptor_reversal_mV=spec["receptor_reversal_mV"],
                receptor_tau_ms=spec["receptor_tau_ms"], decay="exp",
                ext_targets=spec["ext_targets"], ext_lambda=spec["ext_rate_hz_base"] * 0.0002,
                ext_weight_nS=float(spec["ext_weight_nS"]), ext_receptor=0,
                ext_delay_steps=int(round(em.DELAY_MS / 0.2)), key=jax.random.PRNGKey(3000 * s + bi),
                hdp_rule=rule_name, hdp_rule_params={"tau_r_ms": 300.0, "eta": 5e-4, "target_rate_hz": spec["target_rates_hz"], "is_inh_edge": is_inh},
                plasticity_mask=np.ones(spec["edge_pre"].size, dtype=np.float32),
            )
            w_curr = np.asarray(h_out["w_final_nS"], dtype=np.float32)

        # 24.0 s (2.0 s discard -> 22.0 s = 4400 bins at 5 ms) for qualified Raglio FIR
        sim_base = _simulate_adex_with_currents(spec, w_curr, duration_s=24.0, discard_s=2.0, seed=800 + s, drive_scale=1.0, ablate_adapt=False)
        sim_elev = _simulate_adex_with_currents(spec, w_curr, duration_s=24.0, discard_s=2.0, seed=850 + s, drive_scale=1.5, ablate_adapt=False)
        sim_noab = _simulate_adex_with_currents(spec, w_curr, duration_s=8.0, discard_s=2.0, seed=800 + s, drive_scale=1.0, ablate_adapt=True)

        kcl_errs.append(sim_base["max_active_nonspiking_kcl_err_pA"])
        reset_imps.append(sim_base["mean_spike_reset_impulse_pA"])

        # Sub-component current proxies on repaired gt200 (z=-0.80 mm) -- NO spike-reset all_transmembrane
        comps = {
            "syn_fix": sim_base["syn_fix_3"],
            "syn_dyn": sim_base["syn_dyn_3"],
            "syn_plus_leak": sim_base["syn_dyn_3"] + sim_base["leak_3"],
            "syn_plus_adapt": sim_base["syn_dyn_3"] + sim_base["adapt_3"],
            "syn_plus_exp": sim_base["syn_dyn_3"] + sim_base["exp_3"],
        }
        for ck, sig in comps.items():
            rab, rgm, _ = _score_21_signal(sig, K_gt200)
            frozen_acc[ck].append((rab, rgm))

        rab_na, rgm_na, _ = _score_21_signal(sim_noab["syn_dyn_3"], K_gt200)
        abl_acc.append((rab_na, rgm_na))

        # Raglio causal FIR targets (center contact L4, excluding spike-reset artifact)
        _, _, y_base_rws = _score_21_signal(sim_base["syn_fix_3"], K_rws)
        _, _, y_base_syn_lfp = _score_21_signal(sim_base["syn_dyn_3"], K_gt200)
        _, _, y_base_sa_lfp = _score_21_signal(sim_base["syn_dyn_3"] + sim_base["adapt_3"], K_gt200)
        _, _, y_elev_syn_lfp = _score_21_signal(sim_elev["syn_dyn_3"], K_gt200)

        for tgt_key, sim_d, y_t in (
            ("base_rws", sim_base, y_base_rws),
            ("base_syn_lfp", sim_base, y_base_syn_lfp),
            ("base_syn_adapt_lfp", sim_base, y_base_sa_lfp),
            ("elev_syn_lfp", sim_elev, y_elev_syn_lfp),
        ):
            preds = {
                "rates_only": [sim_d["rates_3"]],
                "rates_plus_syn": [sim_d["rates_3"], sim_d["syn_dyn_3"]],
                "rates_plus_adapt": [sim_d["rates_3"], sim_d["adapt_3"]],
            }
            for inc0, lag_lbl in ((True, "k0"), (False, "k1")):
                for pk, xlist in preds.items():
                    r_eval, _ = _raglio_fir_eval(xlist, y_t, n_lags=60, include_lag0=inc0)
                    raglio_acc[f"{tgt_key}_{lag_lbl}"][pk].append(r_eval)

    return {
        "n_seeds": 3,
        "gt200_reference_mm": -0.80,
        "kcl_accounting": {
            "max_active_nonspiking_kcl_err_pA": float(np.max(kcl_errs)),
            "per_seed_kcl_err_pA": kcl_errs,
            "mean_spike_reset_impulse_pA": float(np.mean(reset_imps)),
            "all_transmembrane_withdrawn": True,
            "reason": "1-compartment AdEx satisfies I_m === 0 on non-spiking steps; V_thr->V_reset creates ~25,000 pA reset impulses (a firing-rate Dirac proxy).",
        },
        "frozen_current_replay_gt200": {
            ck: {
                "r_ab": float(np.mean([x[0] for x in vals])),
                "r_gm_40_100": float(np.mean([x[1] for x in vals])),
                "per_seed_r_ab": [float(x[0]) for x in vals],
                "per_seed_r_gm_40_100": [float(x[1]) for x in vals],
            }
            for ck, vals in frozen_acc.items()
        },
        "interactive_adapt_ablation_gt200": {
            "r_ab": float(np.mean([x[0] for x in abl_acc])),
            "r_gm_40_100": float(np.mean([x[1] for x in abl_acc])),
            "per_seed_r_ab": [float(x[0]) for x in abl_acc],
            "per_seed_r_gm_40_100": [float(x[1]) for x in abl_acc],
        },
        "synthetic_positive_control": synth_ctrl,
        "raglio_causal_fir": {
            ck: {
                pk: {
                    m: float(np.mean([r[m] for r in rows]))
                    for m in ("n_tr", "p_dim", "best_ridge_mult", "cv_r2", "rho_test", "r2_test", "fast_0_30ms_share", "slow_30_300ms_share")
                }
                for pk, rows in pdict.items()
            }
            for ck, pdict in raglio_acc.items()
        },
    }


def _make_figure(b1: dict, b2: dict) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.2))
    fig.subplots_adjust(hspace=0.42, wspace=0.32, top=0.90)

    # A: 7-rung waterfall
    axA = axes[0, 0]
    rungs = b1["rungs"]
    keys = [
        ("R0_rws_Lminus_s015", "R0 RWS L−"),
        ("R1a_rws_unsigned_Lplus", "R1a L+"),
        ("R1b_rws_biophys_signed", "R1b Signed"),
        ("R2_monopole_1overr", "R2 1/r mono"),
        ("R3a_closed_somatic_uni", "R3a Soma"),
        ("R3b_closed_apical_uni", "R3b Apical"),
        ("R6a_apical_gt200", "R6a 200μm"),
        ("R6b_apical_pia0", "R6b Pia0"),
        ("dist_apical_L030", "R5 Dist0.3"),
        ("dist_apical_L100", "R5 Dist1.0"),
    ]
    x = np.arange(len(keys))
    rab = [rungs[k]["r_ab"] for k, _ in keys]
    rgm = [rungs[k]["r_gm_40_100"] for k, _ in keys]
    axA.bar(x - 0.18, rab, width=0.35, color="#1565c0", label="r_αβ")
    axA.bar(x + 0.18, rgm, width=0.35, color="#ef6c00", label="r_γ (40–100)")
    axA.axhline(0.60, color="#111111", ls="--", lw=0.7)
    axA.axhline(0.0, color="#78909c", lw=0.6)
    axA.set_xticks(x)
    axA.set_xticklabels([lbl for _, lbl in keys], rotation=35, ha="right", fontsize=6.8)
    axA.set_ylim(-0.95, 1.05)
    axA.set_ylabel("Laminar r vs. PROTO")
    axA.set_title("A. 7-rung frozen-activity divergence ladder", fontweight="bold", fontsize=9.2)
    axA.legend(frameon=False, fontsize=7.0, loc="lower right")

    # B: Coherence & referencing isolation
    axB = axes[0, 1]
    b_keys = [
        ("R3b_closed_apical_uni", "Full S"),
        ("R4a_apical_diag_only", "Diag only"),
        ("R4b_apical_within_only", "Within-lay."),
        ("R6a_apical_gt200", "200μm gt"),
        ("R6b_apical_pia0", "0μm pia"),
        ("R6c_apical_car", "CAR"),
        ("R6d_apical_bipolar", "Bipolar"),
        ("R6e_apical_csd1d", "1D CSD"),
    ]
    xb = np.arange(len(b_keys))
    axB.bar(xb, [rungs[k]["r_ab"] for k, _ in b_keys], color="#0277bd", width=0.55)
    axB.axhline(0.0, color="#78909c", lw=0.6)
    axB.set_xticks(xb)
    axB.set_xticklabels([lbl for _, lbl in b_keys], rotation=30, ha="right", fontsize=7.0)
    axB.set_ylim(-0.95, 0.85)
    axB.set_ylabel("r_αβ vs. PROTO")
    axB.set_title("B. Coherence & electrode referencing breakdown", fontweight="bold", fontsize=9.2)

    # C: AdEx current replay vs interactive adaptation ablation
    axC = axes[1, 0]
    fr = b2["frozen_current_replay_gt200"]
    c_keys = [
        ("syn_fix", "I_syn(V0)"),
        ("syn_dyn", "I_syn(V)"),
        ("syn_plus_leak", "+I_leak"),
        ("syn_plus_adapt", "+I_adapt"),
        ("syn_plus_exp", "+I_exp"),
    ]
    xc = np.arange(len(c_keys) + 1)
    c_rab = [fr[k]["r_ab"] for k, _ in c_keys] + [b2["interactive_adapt_ablation_gt200"]["r_ab"]]
    c_rgm = [fr[k]["r_gm_40_100"] for k, _ in c_keys] + [b2["interactive_adapt_ablation_gt200"]["r_gm_40_100"]]
    axC.bar(xc - 0.18, c_rab, width=0.35, color="#2e7d32", label="r_αβ")
    axC.bar(xc + 0.18, c_rgm, width=0.35, color="#c62828", label="r_γ (40–100)")
    axC.axhline(0.0, color="#78909c", lw=0.6)
    axC.set_xticks(xc)
    axC.set_xticklabels([lbl for _, lbl in c_keys] + ["No-adapt (int.)"], rotation=28, ha="right", fontsize=7.0)
    axC.set_ylabel("200 μm LFP r vs. PROTO")
    axC.set_title("C. Transmembrane currents & adaptation ablation", fontweight="bold", fontsize=9.2)
    axC.legend(frameon=False, fontsize=7.0)

    # D: Qualified Raglio causal FIR out-of-sample R2 (k=0 vs k=1)
    axD = axes[1, 1]
    rag = b2["raglio_causal_fir"]
    p_list = [("rates_only", "Rates"), ("rates_plus_syn", "+Syn"), ("rates_plus_adapt", "+Adapt")]
    xd = np.arange(len(p_list))
    bw = 0.20
    axD.bar(xd - 1.5 * bw, [rag["base_rws_k0"][k]["r2_test"] for k, _ in p_list], width=bw, color="#ef6c00", label="RWS (k=0)")
    axD.bar(xd - 0.5 * bw, [rag["base_syn_lfp_k0"][k]["r2_test"] for k, _ in p_list], width=bw, color="#1565c0", label="Syn LFP (k=0)")
    axD.bar(xd + 0.5 * bw, [rag["base_syn_lfp_k1"][k]["r2_test"] for k, _ in p_list], width=bw, color="#90caf9", label="Syn LFP (k=1)")
    axD.bar(xd + 1.5 * bw, [rag["elev_syn_lfp_k0"][k]["r2_test"] for k, _ in p_list], width=bw, color="#6a1b9a", label="1.5× LFP (k=0)")
    axD.axhline(0.0, color="#333333", lw=0.6)
    axD.set_xticks(xd)
    axD.set_xticklabels([lbl for _, lbl in p_list], fontsize=7.8)
    axD.set_ylim(-0.1, 1.15)
    axD.set_ylabel("Out-of-sample R2_test")
    axD.set_title("D. Qualified Raglio (2026) causal FIR (5 ms, CV ridge)", fontweight="bold", fontsize=9.2)
    axD.legend(frameon=False, fontsize=6.8, loc="upper left", ncol=2)

    fig.suptitle("Lane B: Proxy–LFP Mechanistic Decomposition & Raglio (2026) Causal Kernel Test", fontsize=11.0, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    b1 = run_part_b1_7rung_ladder()
    b2 = run_part_b2_currents_and_raglio()
    summary = {
        "schema": "jomission.lansa_divergence.lane_b.v2",
        "protocol": "docs/laminar_motif/PROTOCOL_PROXY_LFP_DIVERGENCE_AND_RAGLIO_2026-12-10.md",
        "part_b1_frozen_7rung": b1,
        "part_b2_currents_and_raglio": b2,
        "wall_s": float(time.perf_counter() - t0),
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    _make_figure(b1, b2)
    print(f"LANE_B_OK parity_rung0_err={b1['parity_rung0_err']:.3e} coh_err={b1['coherence_algebraic_max_err']:.3e} wall_s={summary['wall_s']:.2f}")


if __name__ == "__main__":
    main()
