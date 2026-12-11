"""Endogenous cross-cell source covariance, EPH-1 ephaptic coupling, and multi-cell forward LFP."""
from __future__ import annotations

from typing import Any

import numpy as np
from scipy import signal

from jomission.laminar import eph1


def build_eph1_operators_for_emergence_spec(spec: dict[str, Any], alpha: float) -> dict[str, Any]:
    """Construct Kirchhoff-closed EPH-1 source (R), field (e), and coupling (C) operators."""
    layers = spec["neuron_layer"]
    ctypes = spec["neuron_ctype"]
    ct_map = {"E": "E", "PV": "PV", "SST": "SOM", "VIP": "SOM"}
    rows = [{"layer": lay, "cell_type": ct_map[ct]} for lay, ct in zip(layers, ctypes)]
    sizes: dict[str, dict[str, int]] = {
        m: {"E": 0, "PV": 0, "SOM": 0} for m in eph1.MODULES
    }
    for r in rows:
        sizes[r["layer"]][r["cell_type"]] += 1

    e_op = eph1.field_operator(sizes)
    R_eph = eph1.source_matrix(rows, ["ampa", "gaba", "gaba_sst"], eph1.MODULES)
    gL_nS = np.asarray(spec["params"].gL_nS, dtype=np.float64)
    C_eph = eph1.coupling_matrix(rows, gL_nS, e_op, eph1.MODULES, float(alpha))
    max_abs_colsum = float(np.max(np.abs(R_eph.sum(axis=0))))
    if max_abs_colsum >= 1e-6:
        raise RuntimeError(f"EPH-1 R_eph failed Kirchhoff conservation: {max_abs_colsum}")
    return {
        "sizes": sizes,
        "e_op": e_op,
        "R_eph": R_eph,
        "C_eph": C_eph,
        "max_abs_colsum": max_abs_colsum,
    }


def simulate_adex_with_ephaptic_and_currents(
    params: Any,
    *,
    n_steps: int,
    dt_ms: float,
    edge_pre: np.ndarray,
    edge_post: np.ndarray,
    edge_weight_nS: np.ndarray,
    edge_receptor: np.ndarray,
    edge_delay_steps: np.ndarray,
    receptor_reversal_mV: tuple[float, ...],
    receptor_tau_ms: tuple[float, ...],
    I_ext_pA: np.ndarray,
    ext_targets: np.ndarray,
    ext_lambda: float,
    ext_weight_nS: float,
    ext_delay_steps: int,
    key: Any,
    sample_e_idx: np.ndarray,
    shared_ext_frac: float = 0.0,
    layer_idx_targets: np.ndarray | None = None,
    R_eph: np.ndarray | None = None,
    C_eph: np.ndarray | None = None,
    e_op: np.ndarray | None = None,
    alpha_eph: float = 0.0,
    q_replay: np.ndarray | None = None,
    record_q: bool = False,
    e_layer_masks: np.ndarray | None = None,
) -> dict[str, Any]:
    """Simulate AdEx network with optional EPH-1 feedback and 1 ms binned per-cell currents."""
    import jax
    import jax.numpy as jnp
    from jaxfne import emitters_adex as ea

    bin_steps = int(round(1.0 / dt_ms))
    if n_steps % bin_steps != 0:
        raise ValueError(f"n_steps={n_steps} must be divisible by bin_steps={bin_steps}")
    n_ms = n_steps // bin_steps

    N = int(jnp.shape(params.C_pF)[0])
    R = len(receptor_tau_ms)
    dtype = params.EL_mV.dtype

    pre_j = jnp.asarray(edge_pre, jnp.int32)
    post_j = jnp.asarray(edge_post, jnp.int32)
    seg_j = post_j * R + jnp.asarray(edge_receptor, jnp.int32)
    wmag_j = jnp.abs(jnp.asarray(edge_weight_nS, dtype))
    lag_j = jnp.asarray(edge_delay_steps, jnp.int32)
    d_ext = int(ext_delay_steps)
    L = int(max(int(np.max(np.asarray(edge_delay_steps))), d_ext))

    tau = np.asarray(receptor_tau_ms, dtype=np.float64)
    decay_j = jnp.asarray(np.exp(-dt_ms / tau), dtype)
    rev_j = jnp.asarray(receptor_reversal_mV, dtype)

    targets_j = jnp.asarray(ext_targets, jnp.int32)
    M = int(targets_j.shape[0])
    w_ext_j = jnp.asarray(ext_weight_nS, dtype)
    lam_f = float(ext_lambda)
    shared_frac = float(shared_ext_frac)
    if shared_frac > 0.0 and layer_idx_targets is None:
        raise ValueError("layer_idx_targets required when shared_ext_frac > 0")
    layer_t_j = jnp.asarray(layer_idx_targets, jnp.int32) if layer_idx_targets is not None else None

    I_const = jnp.asarray(I_ext_pA, dtype)
    sample_j = jnp.asarray(sample_e_idx, jnp.int32)

    use_eph = (alpha_eph > 0.0) and (R_eph is not None) and (C_eph is not None) and (e_op is not None)
    record_field = (R_eph is not None) and (e_op is not None)
    R_eph_j = jnp.asarray(R_eph, dtype) if R_eph is not None else None
    C_eph_j = jnp.asarray(C_eph, dtype) if C_eph is not None else None
    e_op_j = jnp.asarray(e_op, dtype) if e_op is not None else None
    n_eph_ch = int(R_eph.shape[0]) if R_eph is not None else 12
    q_rep_b = (
        jnp.asarray(q_replay, dtype).reshape(n_ms, bin_steps, n_eph_ch)
        if q_replay is not None
        else None
    )
    if e_layer_masks is not None:
        ew = np.asarray(e_layer_masks, dtype=np.float64)
        ew = ew / np.maximum(ew.sum(axis=1, keepdims=True), 1.0)
        e_w_j = jnp.asarray(ew, dtype)
    else:
        e_w_j = jnp.full((3, N), 1.0 / float(N), dtype=dtype)

    def _one_step(carry, q_rep_step):
        V, w, ref, g, g_rec, ring, ering, q_prev, t, rkey = carry
        rkey, ks = jax.random.split(rkey)

        arrived = ring[(t - lag_j) % L, pre_j].astype(dtype)
        added = jax.ops.segment_sum(wmag_j * arrived, seg_j, num_segments=N * R).reshape(N, R)
        g_rec = g_rec * decay_j[None, :] + added
        g = g * decay_j[None, :] + added

        earr = ering[(t - d_ext) % L]
        g = g.at[targets_j, 0].add(w_ext_j * earr.astype(dtype))

        I_rec_sample = g_rec[sample_j, :] * (rev_j[None, :] - V[sample_j, None])
        I_tot_all = g * (rev_j[None, :] - V[:, None])
        I_tot_sample = I_tot_all[sample_j, :]
        I_ext_ampa_sample = (g[sample_j, 0] - g_rec[sample_j, 0]) * (rev_j[0] - V[sample_j])
        I_4comp_sample = jnp.stack(
            [I_ext_ampa_sample, I_rec_sample[:, 0], I_rec_sample[:, 1], I_rec_sample[:, 2]],
            axis=1,
        )

        q_used = q_rep_step if q_rep_step is not None else q_prev

        if use_eph:
            I_eph = jnp.matmul(C_eph_j, q_used)
        else:
            I_eph = jnp.zeros((N,), dtype)

        if record_field:
            E_step = jnp.matmul(e_op_j, q_used)
        else:
            E_step = jnp.zeros((3,), dtype)

        I_syn_net_all = jnp.sum(I_tot_all, axis=1)
        I_step = I_syn_net_all + I_const + I_eph
        (V, w, ref), spk = ea.adex_step((V, w, ref), I_step, params, dt_ms, "default")

        if record_field:
            q_new = jnp.einsum("mnr,nr->m", R_eph_j, I_tot_all)
        else:
            q_new = q_prev

        dV_eph_all = I_eph / params.gL_nS
        g_tot_all = jnp.sum(g, axis=1)

        ring = ring.at[t % L].set(spk)
        if shared_frac <= 0.0:
            extc = jax.random.poisson(ks, lam_f, shape=(M,)).astype(jnp.int32)
        else:
            ks_ind, ks_sh = jax.random.split(ks)
            extc_ind = jax.random.poisson(ks_ind, (1.0 - shared_frac) * lam_f, shape=(M,)).astype(jnp.int32)
            extc_sh_lay = jax.random.poisson(ks_sh, shared_frac * lam_f, shape=(3,)).astype(jnp.int32)
            extc = extc_ind + extc_sh_lay[layer_t_j]
        ering = ering.at[t % L].set(extc)

        outs = (
            spk,
            I_rec_sample,
            I_tot_sample,
            I_4comp_sample,
            E_step ** 2,
            jnp.matmul(e_w_j, I_eph ** 2),
            jnp.matmul(e_w_j, dV_eph_all ** 2),
            jnp.matmul(e_w_j, I_syn_net_all ** 2),
            jnp.matmul(e_w_j, jnp.abs(I_syn_net_all)),
            jnp.matmul(e_w_j, g_tot_all),
            jnp.max(jnp.abs(q_new)),
            q_used if record_q else jnp.zeros((1,), dtype),
        )
        return (V, w, ref, g, g_rec, ring, ering, q_new, t + 1, rkey), outs

    def _ms_block(carry, q_rep_ms):
        carry, (
            spks,
            irec,
            itot,
            i4comp,
            esq,
            iephsq,
            dvsq,
            isynsq,
            isynabs,
            gtot,
            qmax,
            qused,
        ) = jax.lax.scan(_one_step, carry, q_rep_ms, length=bin_steps)
        return carry, (
            spks,
            jnp.mean(irec, axis=0),
            jnp.mean(itot, axis=0),
            jnp.mean(i4comp, axis=0),
            jnp.mean(esq, axis=0),
            jnp.mean(iephsq, axis=0),
            jnp.mean(dvsq, axis=0),
            jnp.mean(isynsq, axis=0),
            jnp.mean(isynabs, axis=0),
            jnp.mean(gtot, axis=0),
            jnp.max(qmax),
            qused,
        )

    V0 = jnp.asarray(params.EL_mV, dtype)
    w0 = jnp.zeros((N,), dtype)
    ref0 = jnp.zeros((N,), jnp.int32)
    g0 = jnp.zeros((N, R), dtype)
    g_rec0 = jnp.zeros((N, R), dtype)
    ring0 = jnp.zeros((L, N), jnp.bool_)
    ering0 = jnp.zeros((L, M), jnp.int32)
    q0 = jnp.zeros((n_eph_ch,), dtype)

    carry0 = (V0, w0, ref0, g0, g_rec0, ring0, ering0, q0, jnp.int32(0), key)
    _, (
        spks_b,
        irec_1ms,
        itot_1ms,
        i4comp_1ms,
        esq_1ms,
        iephsq_1ms,
        dvsq_1ms,
        isynsq_1ms,
        isynabs_1ms,
        gtot_1ms,
        qmax_1ms,
        qused_b,
    ) = jax.lax.scan(_ms_block, carry0, q_rep_b, length=n_ms)

    spikes = np.asarray(spks_b).reshape(n_steps, N)
    itot_np = np.asarray(itot_1ms, dtype=np.float32)
    i4_np = np.asarray(i4comp_1ms, dtype=np.float32)
    esq_np = np.asarray(esq_1ms, dtype=np.float64)
    E_axis_rms = np.sqrt(np.mean(esq_np, axis=0))
    all_finite = bool(np.all(np.isfinite(itot_np)) and np.all(np.isfinite(i4_np)) and np.all(np.isfinite(esq_np)))
    out_dict: dict[str, Any] = {
        "spikes": spikes,
        "I_rec_1ms": np.asarray(irec_1ms, dtype=np.float32),
        "I_tot_1ms": itot_np,
        "I_4comp_1ms": i4_np,
        "E_axis_sq_1ms": esq_np,
        "I_eph_sq_1ms": np.asarray(iephsq_1ms, dtype=np.float64),
        "dV_eph_sq_1ms": np.asarray(dvsq_1ms, dtype=np.float64),
        "I_syn_sq_1ms": np.asarray(isynsq_1ms, dtype=np.float64),
        "I_syn_abs_1ms": np.asarray(isynabs_1ms, dtype=np.float64),
        "g_tot_1ms": np.asarray(gtot_1ms, dtype=np.float64),
        "E_axis_rms_mV_mm": E_axis_rms,
        "q_max_abs_pA": float(np.max(np.asarray(qmax_1ms, dtype=np.float64))),
        "all_finite": all_finite,
    }
    if record_q:
        out_dict["q_used_trace"] = np.asarray(qused_b, dtype=np.float32).reshape(n_steps, n_eph_ch)
    return out_dict


def verify_adex_eph0_parity(
    spec: dict[str, Any],
    w_trained: np.ndarray,
    *,
    ext_rate_hz: float,
    ext_weight_nS: float,
    I_ext_pA: np.ndarray,
    sample_e_idx: np.ndarray,
    seed: int = 1,
    duration_s: float = 1.0,
    dt_ms: float = 0.2,
) -> int:
    """Verify bitwise spike parity between simulate_adex_with_ephaptic_and_currents(alpha=0) and ea.simulate_adex."""
    import jax
    from jaxfne import emitters_adex as ea

    n_steps = int(round((duration_s * 1000.0) / dt_ms))
    delays = np.full(spec["edge_pre"].size, int(round(2.0 / dt_ms)), dtype=np.int32)
    ext_d = int(round(2.0 / dt_ms))
    ext_lam = float(ext_rate_hz * (dt_ms / 1000.0))

    ref = ea.simulate_adex(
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
        ext_lambda=ext_lam,
        ext_weight_nS=float(ext_weight_nS),
        ext_receptor=0,
        ext_delay_steps=ext_d,
        key=jax.random.PRNGKey(seed),
    )
    cand = simulate_adex_with_ephaptic_and_currents(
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
        I_ext_pA=I_ext_pA,
        ext_targets=spec["ext_targets"],
        ext_lambda=ext_lam,
        ext_weight_nS=float(ext_weight_nS),
        ext_delay_steps=ext_d,
        key=jax.random.PRNGKey(seed),
        sample_e_idx=sample_e_idx,
        shared_ext_frac=0.0,
        alpha_eph=0.0,
    )
    return int(np.max(np.abs(np.asarray(ref["spikes"], dtype=np.int32) - cand["spikes"].astype(np.int32))))


def _dpss_spectra_net(I_net_1ms: np.ndarray, discard_ms: int) -> np.ndarray:
    """Compute [K_tapers, 150, N_cells] DPSS rfft spectra on 1 s windows."""
    X = np.asarray(I_net_1ms[discard_ms:], dtype=np.float64)
    n_win = X.shape[0] // 1000
    X_w = X[: n_win * 1000].reshape(n_win, 1000, X.shape[1])
    tapers = signal.windows.dpss(1000, NW=2.0, Kmax=3)  # [3, 1000]
    xw = X_w[:, None, :, :] * tapers[None, :, :, None]
    F = np.fft.rfft(xw, axis=2)[:, :, 1:151, :]
    return F.reshape(n_win * 3, 150, X.shape[1])


def compute_endogenous_covariance_metrics(
    I_1ms: np.ndarray,
    n_per_layer: int,
    freqs_hz: np.ndarray,
    *,
    discard_ms: int = 2000,
    rng_seed: int = 0,
) -> dict[str, Any]:
    """Compute endogenous normalized cross-covariance rho_endog, MSC, and window-shift null."""
    M = int(n_per_layer)
    F_cell = _dpss_spectra_net(I_1ms.sum(axis=2), discard_ms)  # [K, 150, 3*M]
    K_tap = float(F_cell.shape[0])

    b_ab = (freqs_hz >= 10.0) & (freqs_hz <= 30.0)
    b_gm = (freqs_hz >= 40.0) & (freqs_hz <= 100.0)

    def _eval_from_spectra(F_mat: np.ndarray) -> tuple[dict[str, Any], float]:
        slices = {"S": slice(0, M), "M": slice(M, 2 * M), "D": slice(2 * M, 3 * M)}
        S_auto_by_lay: dict[str, np.ndarray] = {}
        C_diag_by_lay: dict[str, np.ndarray] = {}
        within_out: dict[str, dict[str, float]] = {}
        max_pop_err = 0.0

        for lay, sl in slices.items():
            X = F_mat[:, :, sl]  # [K, F, M]
            C = np.einsum("kfm,kfn->fmn", X, X.conj()) / K_tap  # [F, M, M]
            diag_c = np.diagonal(C, axis1=1, axis2=2).real  # [F, M]
            S_auto = np.mean(diag_c, axis=1)  # [F]
            S_auto_by_lay[lay] = S_auto
            C_diag_by_lay[lay] = diag_c

            off_mask = ~np.eye(M, dtype=bool)
            S_cross = np.mean(C[:, off_mask].real, axis=1)
            rho_f = S_cross / np.maximum(S_auto, 1e-30)

            # Exact algebraic population-sum identity check
            P_pop_direct = np.mean(np.abs(np.mean(X, axis=2)) ** 2, axis=0)
            P_pop_id = (S_auto / float(M)) * (1.0 + float(M - 1) * rho_f)
            rel_err = float(
                np.max(np.abs(P_pop_direct - P_pop_id)) / max(float(np.max(np.abs(P_pop_direct))), 1e-30)
            )
            max_pop_err = max(max_pop_err, rel_err)

            den_msc = np.maximum(diag_c[:, :, None] * diag_c[:, None, :], 1e-30)
            msc_mat = (np.abs(C) ** 2) / den_msc
            msc_f = np.mean(msc_mat[:, off_mask], axis=1)

            within_out[lay] = {
                "rho_ab": float(np.mean(rho_f[b_ab])),
                "rho_gm40": float(np.mean(rho_f[b_gm])),
                "msc_ab": float(np.mean(msc_f[b_ab])),
                "msc_gm40": float(np.mean(msc_f[b_gm])),
                "s_auto_ab": float(np.mean(S_auto[b_ab])),
                "s_auto_gm40": float(np.mean(S_auto[b_gm])),
            }

        between_out: dict[str, dict[str, float]] = {}
        for l1, l2 in (("S", "M"), ("M", "D"), ("S", "D")):
            X1 = F_mat[:, :, slices[l1]]
            X2 = F_mat[:, :, slices[l2]]
            C12 = np.einsum("kfm,kfn->fmn", X1, X2.conj()) / K_tap
            S_cross12 = np.mean(C12.real, axis=(1, 2))
            denom = np.sqrt(np.maximum(S_auto_by_lay[l1] * S_auto_by_lay[l2], 1e-30))
            rho12 = S_cross12 / denom
            den_msc12 = np.maximum(C_diag_by_lay[l1][:, :, None] * C_diag_by_lay[l2][:, None, :], 1e-30)
            msc12 = np.mean((np.abs(C12) ** 2) / den_msc12, axis=(1, 2))
            between_out[f"{l1}_{l2}"] = {
                "rho_ab": float(np.mean(rho12[b_ab])),
                "rho_gm40": float(np.mean(rho12[b_gm])),
                "msc_ab": float(np.mean(msc12[b_ab])),
                "msc_gm40": float(np.mean(msc12[b_gm])),
            }

        return {"within": within_out, "between": between_out}, max_pop_err

    obs, max_pop_err = _eval_from_spectra(F_cell)

    # Window-permutation null control per neuron (destroys cross-cell synchrony, preserves single-cell PSD)
    X_net = np.asarray(I_1ms[discard_ms:].sum(axis=2), dtype=np.float64)
    n_win = X_net.shape[0] // 1000
    X_w = X_net[: n_win * 1000].reshape(n_win, 1000, X_net.shape[1]).copy()
    rng = np.random.default_rng(rng_seed)
    for ni in range(X_w.shape[2]):
        perm = rng.permutation(n_win)
        X_w[:, :, ni] = X_w[perm, :, ni]
    tapers = signal.windows.dpss(1000, NW=2.0, Kmax=3)
    xw = X_w[:, None, :, :] * tapers[None, :, :, None]
    F_null = np.fft.rfft(xw, axis=2)[:, :, 1:151, :].reshape(n_win * 3, 150, X_net.shape[1])
    null_res, _ = _eval_from_spectra(F_null)

    return {
        "within": obs["within"],
        "between": obs["between"],
        "null_within": null_res["within"],
        "null_between": null_res["between"],
        "max_pop_sum_rel_err": max_pop_err,
    }


def evaluate_endogenous_lfp_forward(
    I_1ms: np.ndarray,
    K_pop: np.ndarray,
    channel_order: tuple[tuple[str, str], ...],
    n_per_layer: int,
    freqs_hz: np.ndarray,
    *,
    discard_ms: int = 2000,
    m_eff_extrap: int = 500,
) -> dict[str, Any]:
    """Compute exact multi-cell heterogeneous forward LFP power and 3-way decomposition."""
    M = int(n_per_layer)
    X = np.asarray(I_1ms[discard_ms:], dtype=np.float64)
    n_win = X.shape[0] // 1000
    X_w = X[: n_win * 1000].reshape(n_win, 1000, 3, M, 3)  # [W, T, L, M, R]
    tapers = signal.windows.dpss(1000, NW=2.0, Kmax=3)
    xw = X_w[:, None, :, :, :, :] * tapers[None, :, :, None, None, None]
    I_f = np.fft.rfft(xw, axis=2)[:, :, 1:151, :, :, :].reshape(n_win * 3, 150, 3, M, 3)
    K_tap = float(I_f.shape[0])

    # Map K_pop [M, C, F, 9] into [3, M, C, F, 3] aligned with (S,M,D) x (AMPA, PV, SST)
    rec_names = ("AMPA", "PV", "SST")
    lay_names = ("S", "M", "D")
    ch_map = {}
    for ci, (lm, rm) in enumerate(channel_order):
        r_clean = rm.replace("GABA_", "")
        ch_map[(lm, r_clean)] = ci

    n_c, n_f = K_pop.shape[1], K_pop.shape[2]
    K_lmr = np.zeros((3, M, n_c, n_f, 3), dtype=np.complex128)
    for li, lm in enumerate(lay_names):
        for ri, rm in enumerate(rec_names):
            K_lmr[li, :, :, :, ri] = K_pop[:, :, :, ch_map[(lm, rm)]]

    # Phi_cell [K_tap, 3, M, C, F]
    Phi_cell = np.einsum("lmcfr,kflmr->klmcf", K_lmr, I_f)
    Phi_layer = np.mean(Phi_cell, axis=2)  # [K_tap, 3, C, F]
    Phi_endog = np.sum(Phi_layer, axis=1)  # [K_tap, C, F]

    P_endog = np.mean(np.abs(Phi_endog) ** 2, axis=0)
    P_auto_layer = np.sum(np.mean(np.abs(Phi_cell) ** 2, axis=0), axis=1) / float(M ** 2)  # [3, C, F]
    P_auto = np.sum(P_auto_layer, axis=0)
    P_layer_tot = np.mean(np.abs(Phi_layer) ** 2, axis=0)  # [3, C, F]
    P_cross_within = np.sum(P_layer_tot - P_auto_layer, axis=0)
    P_cross_between = P_endog - np.sum(P_layer_tot, axis=0)

    closure_err = float(np.max(np.abs(P_endog - (P_auto + P_cross_within + P_cross_between))))
    rel_closure_err = float(closure_err / max(float(np.max(np.abs(P_endog))), 1e-30))

    # Mean transfer operator K_coh applied to population-mean current
    K_coh_lmr = np.mean(K_lmr, axis=1)  # [3, C, F, 3]
    I_mean_lr = np.mean(I_f, axis=3)  # [K_tap, F, 3, 3]
    Phi_mean_K = np.einsum("lcfr,kflr->kcf", K_coh_lmr, I_mean_lr)
    P_mean_K = np.mean(np.abs(Phi_mean_K) ** 2, axis=0)

    # Extrapolation to column size M_eff
    m_e = float(m_eff_extrap)
    P_m500 = (
        (float(M) / m_e) * P_auto
        + ((m_e - 1.0) / m_e) * (float(M) / float(M - 1)) * P_cross_within
        + P_cross_between
    )

    b_ab = (freqs_hz >= 10.0) & (freqs_hz <= 30.0)
    b_gm = (freqs_hz >= 40.0) & (freqs_hz <= 100.0)
    P_cross_tot = P_cross_within + P_cross_between
    cross_frac_ab = float(np.sum(P_cross_tot[:, b_ab]) / max(float(np.sum(P_endog[:, b_ab])), 1e-30))
    cross_frac_gm40 = float(np.sum(P_cross_tot[:, b_gm]) / max(float(np.sum(P_endog[:, b_gm])), 1e-30))

    return {
        "P_endog": P_endog,
        "P_mean_K": P_mean_K,
        "P_m500": P_m500,
        "P_auto": P_auto,
        "P_cross_within": P_cross_within,
        "P_cross_between": P_cross_between,
        "max_endog_decomp_rel_err": rel_closure_err,
        "cross_power_frac_ab": cross_frac_ab,
        "cross_power_frac_gm40": cross_frac_gm40,
    }


COMP_NAMES = ("AMPA_ext", "AMPA_rec", "GABA_PV", "GABA_SST")


def decompose_current_components_auto_cross(
    I_4comp_1ms: np.ndarray,
    n_per_layer: int,
    freqs_hz: np.ndarray,
    *,
    discard_ms: int = 2000,
) -> dict[str, Any]:
    """Exact 4-component (AMPA_ext, AMPA_rec, GABA_PV, GABA_SST) auto/cross-power decomposition."""
    M = int(n_per_layer)
    X = np.asarray(I_4comp_1ms[discard_ms:], dtype=np.float64)
    n_win = X.shape[0] // 1000
    X_w = X[: n_win * 1000].reshape(n_win, 1000, 3, M, 4)
    tapers = signal.windows.dpss(1000, NW=2.0, Kmax=3)
    xw = X_w[:, None, :, :, :, :] * tapers[None, :, :, None, None, None]
    F_comp = np.fft.rfft(xw, axis=2)[:, :, 1:151, :, :, :].reshape(n_win * 3, 150, 3, M, 4)
    K_tap = float(F_comp.shape[0])

    b_ab = (freqs_hz >= 10.0) & (freqs_hz <= 30.0)
    b_gm = (freqs_hz >= 40.0) & (freqs_hz <= 100.0)

    lay_names = ("S", "M", "D")
    max_closure_err = 0.0
    layers_out: dict[str, Any] = {}

    for li, lay in enumerate(lay_names):
        Xc = F_comp[:, :, li, :, :]  # [K, F, M, 4]
        X_sum_cells = np.sum(Xc, axis=2)  # [K, F, 4]
        T_mat = np.einsum("kfc,kfd->fcd", X_sum_cells, X_sum_cells.conj()).real / (K_tap * float(M ** 2))
        A_mat = np.einsum("kfmc,kfmd->fcd", Xc, Xc.conj()).real / (K_tap * float(M ** 2))
        B_mat = T_mat - A_mat

        P_pop = np.mean(np.abs(np.mean(np.sum(Xc, axis=3), axis=2)) ** 2, axis=0)  # [F]
        P_rec = np.sum(A_mat + B_mat, axis=(1, 2))
        rel_err = float(np.max(np.abs(P_pop - P_rec)) / max(float(np.max(np.abs(P_pop))), 1e-30))
        max_closure_err = max(max_closure_err, rel_err)

        diag_A = np.diagonal(A_mat, axis1=1, axis2=2)  # [F, 4]
        diag_B = np.diagonal(B_mat, axis1=1, axis2=2)  # [F, 4]
        rho_comp = diag_B / np.maximum(float(M - 1) * diag_A, 1e-30)  # [F, 4]

        bands_out: dict[str, Any] = {}
        for bname, bmask in (("ab", b_ab), ("gm40", b_gm)):
            A_b = np.mean(A_mat[bmask], axis=0)
            B_b = np.mean(B_mat[bmask], axis=0)
            auto_sum = float(np.sum(A_b))
            cross_sum = float(np.sum(B_b))
            tot = auto_sum + cross_sum
            bands_out[bname] = {
                "auto_sum": auto_sum,
                "cross_sum": cross_sum,
                "total_power": tot,
                "cross_frac": float(cross_sum / max(tot, 1e-30)),
                "auto_4x4": A_b.tolist(),
                "cross_4x4": B_b.tolist(),
                "comp_auto_diag": {cname: float(A_b[ci, ci]) for ci, cname in enumerate(COMP_NAMES)},
                "comp_cross_diag": {cname: float(B_b[ci, ci]) for ci, cname in enumerate(COMP_NAMES)},
                "comp_rho": {cname: float(np.mean(rho_comp[bmask, ci])) for ci, cname in enumerate(COMP_NAMES)},
            }
        layers_out[lay] = bands_out

    return {
        "component_names": list(COMP_NAMES),
        "layers": layers_out,
        "max_comp_decomp_rel_err": max_closure_err,
    }
