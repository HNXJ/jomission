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
OUT_JSON = OUT_DIR / "proxy_lfp_divergence_and_raglio_summary.json"
OUT_FIG = OUT_DIR / "fig_proxy_lfp_divergence_and_raglio.png"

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

    rungs_summary = {
        rn: {
            "r_ab": float(np.mean([x[0] for x in vals])),
            "r_gm_40_100": float(np.mean([x[1] for x in vals])),
            "r_gm_50_150": float(np.mean([x[2] for x in vals])),
        }
        for rn, vals in acc.items()
    }
    return {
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
        I_adapt = -w

        (V_new, w_new, ref_new), spk = ea.adex_step((V, w, ref), I_syn_dyn, params, dt_ms)
        I_cap = params.C_pF * (V_new - V) / dt_ms  # capacitive displacement current

        ring = ring.at[t % L].set(spk)
        extc = jax.random.poisson(ks, lam_f, shape=(targets_j.shape[0],)).astype(jnp.int32)
        ering = ering.at[t % L].set(extc)

        # Layer-summed observables [3]
        spk_3 = layer_masks @ spk.astype(dtype)
        syn_fix_3 = layer_masks @ I_syn_fix
        syn_dyn_3 = layer_masks @ I_syn_dyn
        leak_3 = layer_masks @ I_leak
        adapt_3 = layer_masks @ I_adapt
        cap_3 = layer_masks @ I_cap
        obs = jnp.stack([spk_3, syn_fix_3, syn_dyn_3, leak_3, adapt_3, cap_3], axis=0)  # [6, 3]
        return (V_new, w_new, ref_new, g, ring, ering, t + 1, rkey), obs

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
        _, ys = jax.lax.scan(_step, c0, None, length=n_bins * bin_steps)
        # Bin to 2 ms: sum spikes, mean currents
        ys_b = ys.reshape(n_bins, bin_steps, 6, 3)
        spk_2ms = ys_b[:, :, 0, :].sum(axis=1) / 0.002  # Hz summed
        cur_2ms = ys_b[:, :, 1:, :].mean(axis=1)         # [n_bins, 5, 3]
        return spk_2ms, cur_2ms

    spk_2ms, cur_2ms = _run_sim(carry0)
    spk_np = np.asarray(spk_2ms)[discard_bins:]
    cur_np = np.asarray(cur_2ms)[discard_bins:]
    return {
        "rates_3": spk_np,          # [T, 3]
        "syn_fix_3": cur_np[:, 0],  # [T, 3]
        "syn_dyn_3": cur_np[:, 1],  # [T, 3]
        "leak_3": cur_np[:, 2],     # [T, 3]
        "adapt_3": cur_np[:, 3],    # [T, 3]
        "cap_3": cur_np[:, 4],      # [T, 3]
    }


def _raglio_fir_eval(
    X_list: list[np.ndarray],
    y_target: np.ndarray,
    *,
    downsample_steps: int = 2,
    n_lags: int = 75,
) -> dict[str, float]:
    """Causal FIR prediction (Raglio et al. 2026): train first 60%, gap >= n_lags, test final segment."""
    # Downsample 2ms -> 4ms so 75 lags covers exactly 300 ms causal history
    X = np.concatenate([x[::downsample_steps] for x in X_list], axis=1)  # [T, F_feat]
    y = y_target[::downsample_steps]  # [T]
    X = (X - X.mean(axis=0, keepdims=True)) / np.maximum(X.std(axis=0, keepdims=True), 1e-8)
    y = (y - y.mean()) / max(float(y.std()), 1e-8)

    T = y.shape[0]
    n_feat = X.shape[1]
    t_tr_end = int(0.60 * T)
    t_te_start = t_tr_end + n_lags + 2

    def _design(t0: int, t1: int) -> tuple[np.ndarray, np.ndarray]:
        rows = []
        for t in range(t0, t1):
            # Lags k = 0..n_lags-1 predicting y[t+1]
            rows.append(X[t - n_lags + 1 : t + 1][::-1].reshape(-1))
        return np.stack(rows, axis=0), y[t0 + 1 : t1 + 1]

    X_tr, y_tr = _design(n_lags, t_tr_end)
    X_te, y_te = _design(t_te_start, T - 1)

    # Ridge-regularized pseudoinverse
    lam = 1e-2 * float(X_tr.shape[0])
    A = X_tr.T @ X_tr + lam * np.eye(X_tr.shape[1])
    w = np.linalg.solve(A, X_tr.T @ y_tr)
    y_pred = X_te @ w

    rho = _pearson(y_te, y_pred)
    ss_res = float(np.sum((y_te - y_pred) ** 2))
    ss_tot = float(np.sum((y_te - np.mean(y_te)) ** 2))
    r2 = 1.0 - ss_res / max(ss_tot, 1e-12)

    # Fast (0-30 ms -> lags 0..7) vs Slow (30-300 ms -> lags 8..74) kernel energy share
    w_lag = w.reshape(n_lags, n_feat)
    e_lag = np.sum(w_lag ** 2, axis=1)
    e_tot = max(float(np.sum(e_lag)), 1e-12)
    fast_share = float(np.sum(e_lag[:8]) / e_tot)
    slow_share = float(np.sum(e_lag[8:]) / e_tot)
    return {"rho_test": rho, "r2_test": r2, "fast_0_30ms_share": fast_share, "slow_30_300ms_share": slow_share}


def run_part_b2_currents_and_raglio() -> dict:
    """Part B2: AdEx frozen-replay current decomposition, interactive adapt ablation, and Raglio FIR."""
    yd = json.loads((ROOT / "docs/laminar_motif/data/lansa_lfp_Y.json").read_text(encoding="utf-8"))
    proto_depths = np.asarray(yd["axes"]["bin_center_rel_L4"], dtype=float)
    proto_freqs = np.asarray(yd["axes"]["freq_hz"], dtype=float)
    proto_21x150 = np.asarray(yd["Y"], dtype=float).mean(axis=2)

    z_layers = np.array([-0.40, 0.00, 0.30])
    K_rws = np.exp(-((proto_depths[:, None] - z_layers[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    K_unip = np.zeros((21, 3), dtype=float)
    for li, zl in enumerate(z_layers):
        K_unip[:, li] = -1.0 / np.sqrt((proto_depths - zl) ** 2 + 0.10 ** 2) + 1.0 / np.sqrt((proto_depths - (zl - 0.15)) ** 2 + 0.10 ** 2)
    K_gt200 = K_unip - K_unip[4:5, :]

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

    rule_name = em.register_homeostatic_ei_hdp_rule()
    comp_keys = ("syn_fix", "syn_dyn", "syn_plus_leak", "syn_plus_adapt", "all_transmembrane")
    frozen_acc: dict[str, list[tuple[float, float]]] = {k: [] for k in comp_keys}
    abl_acc: list[tuple[float, float]] = []
    raglio_acc: dict[str, dict[str, list[dict]]] = {
        "base_rws": {p: [] for p in ("rates_only", "rates_plus_syn", "rates_plus_adapt", "rates_plus_all")},
        "base_lfp": {p: [] for p in ("rates_only", "rates_plus_syn", "rates_plus_adapt", "rates_plus_all")},
        "elev_lfp": {p: [] for p in ("rates_only", "rates_plus_syn", "rates_plus_adapt", "rates_plus_all")},
    }

    for s in (1, 2, 3):
        spec = em.build_independent_column_spec(include_vip=False, n_total=1200, seed=100 * s)
        # Brief HDP equilibration (3x3s) to operate in physiological rate regime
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

        sim_base = _simulate_adex_with_currents(spec, w_curr, seed=800 + s, drive_scale=1.0, ablate_adapt=False)
        sim_elev = _simulate_adex_with_currents(spec, w_curr, seed=850 + s, drive_scale=1.5, ablate_adapt=False)
        sim_noab = _simulate_adex_with_currents(spec, w_curr, seed=800 + s, drive_scale=1.0, ablate_adapt=True)

        # Frozen-activity current replay on gt200 LFP kernel
        comps = {
            "syn_fix": sim_base["syn_fix_3"],
            "syn_dyn": sim_base["syn_dyn_3"],
            "syn_plus_leak": sim_base["syn_dyn_3"] + sim_base["leak_3"],
            "syn_plus_adapt": sim_base["syn_dyn_3"] + sim_base["adapt_3"],
            "all_transmembrane": sim_base["syn_dyn_3"] + sim_base["leak_3"] + sim_base["adapt_3"] - sim_base["cap_3"],
        }
        for ck, sig in comps.items():
            rab, rgm, _ = _score_kernel_S(sig, K_gt200) if False else _score_21_signal(sig, K_gt200)
            frozen_acc[ck].append((rab, rgm))

        rab_na, rgm_na, _ = _score_21_signal(sim_noab["syn_dyn_3"], K_gt200)
        abl_acc.append((rab_na, rgm_na))

        # Raglio causal FIR targets (center contact L4)
        _, _, y_base_rws = _score_21_signal(sim_base["syn_fix_3"], K_rws)
        _, _, y_base_lfp = _score_21_signal(comps["all_transmembrane"], K_gt200)
        elev_all = sim_elev["syn_dyn_3"] + sim_elev["leak_3"] + sim_elev["adapt_3"] - sim_elev["cap_3"]
        _, _, y_elev_lfp = _score_21_signal(elev_all, K_gt200)

        for cond_key, sim_d, y_t in (
            ("base_rws", sim_base, y_base_rws),
            ("base_lfp", sim_base, y_base_lfp),
            ("elev_lfp", sim_elev, y_elev_lfp),
        ):
            preds = {
                "rates_only": [sim_d["rates_3"]],
                "rates_plus_syn": [sim_d["rates_3"], sim_d["syn_dyn_3"]],
                "rates_plus_adapt": [sim_d["rates_3"], sim_d["adapt_3"]],
                "rates_plus_all": [sim_d["rates_3"], sim_d["syn_dyn_3"], sim_d["adapt_3"], sim_d["leak_3"], sim_d["cap_3"]],
            }
            for pk, xlist in preds.items():
                raglio_acc[cond_key][pk].append(_raglio_fir_eval(xlist, y_t))

    return {
        "n_seeds": 3,
        "frozen_current_replay_gt200": {
            ck: {
                "r_ab": float(np.mean([x[0] for x in vals])),
                "r_gm_40_100": float(np.mean([x[1] for x in vals])),
            }
            for ck, vals in frozen_acc.items()
        },
        "interactive_adapt_ablation_gt200": {
            "r_ab": float(np.mean([x[0] for x in abl_acc])),
            "r_gm_40_100": float(np.mean([x[1] for x in abl_acc])),
        },
        "raglio_causal_fir": {
            ck: {
                pk: {
                    m: float(np.mean([r[m] for r in rows]))
                    for m in ("rho_test", "r2_test", "fast_0_30ms_share", "slow_30_300ms_share")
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
        ("all_transmembrane", "All Im"),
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

    # D: Raglio causal FIR out-of-sample prediction
    axD = axes[1, 1]
    rag = b2["raglio_causal_fir"]
    p_list = [("rates_only", "Rates"), ("rates_plus_syn", "+Syn"), ("rates_plus_adapt", "+Adapt"), ("rates_plus_all", "+All Im")]
    xd = np.arange(len(p_list))
    bw = 0.25
    axD.bar(xd - bw, [rag["base_rws"][k]["rho_test"] for k, _ in p_list], width=bw, color="#ef6c00", label="RWS (base)")
    axD.bar(xd, [rag["base_lfp"][k]["rho_test"] for k, _ in p_list], width=bw, color="#1565c0", label="LFP (base)")
    axD.bar(xd + bw, [rag["elev_lfp"][k]["rho_test"] for k, _ in p_list], width=bw, color="#6a1b9a", label="LFP (1.5× drive)")
    axD.set_xticks(xd)
    axD.set_xticklabels([lbl for _, lbl in p_list], fontsize=7.8)
    axD.set_ylim(0.0, 1.05)
    axD.set_ylabel("Out-of-sample RhoTest")
    axD.set_title("D. Raglio (2026) causal FIR LFP predictability", fontweight="bold", fontsize=9.2)
    axD.legend(frameon=False, fontsize=7.0, loc="upper right")

    fig.suptitle("Lane B: Proxy–LFP Mechanistic Decomposition & Raglio (2026) Causal Kernel Test", fontsize=11.0, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    b1 = run_part_b1_7rung_ladder()
    b2 = run_part_b2_currents_and_raglio()
    summary = {
        "schema": "jomission.lansa_divergence.lane_b.v1",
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
