"""Feasible inverse source-covariance family & Dale/Allen-constrained linearized cortical circuits."""
from __future__ import annotations

from typing import Any

import numpy as np
from scipy import optimize

POP9_NAMES = (
    "S_E", "S_PV", "S_SST",
    "M_E", "M_PV", "M_SST",
    "D_E", "D_PV", "D_SST",
)
POP9_DALE_SIGNS = np.array([1.0, -1.0, -1.0, 1.0, -1.0, -1.0, 1.0, -1.0, -1.0], dtype=np.float64)
POP9_TAU_MS = np.array([10.0, 5.0, 20.0, 10.0, 5.0, 20.0, 10.0, 5.0, 20.0], dtype=np.float64)
REC_TAU_MS = np.array([2.0, 5.0, 12.0], dtype=np.float64)  # AMPA, PV, SST
REC_SIGNS = np.array([1.0, -1.0, -1.0], dtype=np.float64)


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    den = float(np.sqrt(np.sum(ac * ac) * np.sum(bc * bc)))
    return 0.0 if den < 1e-30 else float(np.sum(ac * bc) / den)


def _effective_rank_stats(S: np.ndarray) -> tuple[float, float]:
    eigs = np.maximum(np.linalg.eigvalsh(0.5 * (S + S.conj().T)), 0.0)
    tot = float(np.sum(eigs))
    if tot <= 1e-30:
        return 0.0, 0.0
    p = eigs / tot
    nz = p[p > 1e-12]
    erank = float(np.exp(-np.sum(nz * np.log(nz))))
    pr = float((tot * tot) / max(float(np.sum(eigs * eigs)), 1e-30))
    return erank, pr


def _project_psd_unit_diag(R: np.ndarray) -> np.ndarray:
    R_h = 0.5 * (R + R.conj().T)
    vals, vecs = np.linalg.eigh(R_h)
    vals = np.maximum(vals, 1e-8)
    R_p = (vecs * vals[None, :]) @ vecs.conj().T
    d = np.sqrt(np.maximum(np.real(np.diag(R_p)), 1e-12))
    R_p = R_p / np.outer(d, d)
    np.fill_diagonal(R_p, 1.0 + 0.0j)
    return 0.5 * (R_p + R_p.conj().T)


def _score_band(K_b: np.ndarray, S: np.ndarray, tgt: np.ndarray, idx_s: int, idx_d: int) -> tuple[float, float, float]:
    P_cf = np.einsum("cfp,pq,cfq->cf", K_b, S, K_b.conj()).real
    P_cf = np.maximum(P_cf, 0.0)
    mu = P_cf.mean(axis=0, keepdims=True)
    sd = np.maximum(P_cf.std(axis=0, keepdims=True), 1e-12)
    prof = ((P_cf - mu) / sd).mean(axis=1)
    p_mean = P_cf.mean(axis=1)
    return _pearson(prof, tgt), float(p_mean[idx_d] / max(p_mean[idx_s], 1e-30)), float(p_mean[idx_s] / max(p_mean[idx_d], 1e-30))


def _build_R_rank(vec: np.ndarray, gamma_max: float, rank: int) -> np.ndarray:
    U = (vec[: 9 * rank] + 1j * vec[9 * rank : 18 * rank]).reshape(9, rank)
    U = U / np.maximum(np.linalg.norm(U, axis=1, keepdims=True), 1e-12)
    G = U @ U.conj().T
    np.fill_diagonal(G, 1.0 + 0.0j)
    off = np.abs(G - np.diag(np.diag(G)))
    lam = min(1.0, float(gamma_max) / max(float(np.max(off)), 1e-12))
    R = (1.0 - lam) * np.eye(9, dtype=np.complex128) + lam * G
    np.fill_diagonal(R, 1.0 + 0.0j)
    return R


def _assemble_S(theta: np.ndarray, R: np.ndarray) -> np.ndarray:
    d = np.exp(np.clip(theta, -3.5, 3.5))
    S = (d[:, None] * d[None, :]) * R
    return 0.5 * (S + S.conj().T)


def _fit_rank_r_for_areas(
    K_bars: dict[str, np.ndarray],
    b_ab: np.ndarray,
    b_gm: np.ndarray,
    tgt_ab: np.ndarray,
    tgt_gm: np.ndarray,
    idx_s: int,
    idx_d: int,
    *,
    rank: int,
    gamma_cap: float,
    reg_mu: float,
    n_restarts: int,
    seed: int,
    areas_opt: tuple[str, ...],
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    u_dim = 2 * 9 * rank
    dim = 18 + 2 * u_dim
    bounds = [(-3.5, 3.5)] * 18 + [(-3.0, 3.0)] * (2 * u_dim)

    def _unpack(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        R_ab = _build_R_rank(x[18 : 18 + u_dim], gamma_cap, rank=rank)
        R_gm = _build_R_rank(x[18 + u_dim :], gamma_cap, rank=rank)
        return _assemble_S(x[:9], R_ab), _assemble_S(x[9:18], R_gm), R_ab, R_gm

    def _obj(x: np.ndarray) -> float:
        S_ab, S_gm, R_ab, R_gm = _unpack(x)
        score = 0.0
        for a in areas_opt:
            Kb = K_bars[a]
            rab, _, _ = _score_band(Kb[:, b_ab, :], S_ab, tgt_ab, idx_s, idx_d)
            rgm, _, _ = _score_band(Kb[:, b_gm, :], S_gm, tgt_gm, idx_s, idx_d)
            score += (rab + rgm) / float(len(areas_opt))
        reg = 0.0
        if reg_mu > 0.0:
            eye9 = np.eye(9, dtype=np.complex128)
            reg = reg_mu * (float(np.sum(np.abs(R_ab - eye9) ** 2)) + float(np.sum(np.abs(R_gm - eye9) ** 2)))
        return -score + reg

    best_val = 1e9
    best_x = np.zeros(dim, dtype=np.float64)
    for ri in range(n_restarts):
        x0 = np.zeros(dim, dtype=np.float64) if ri == 0 else rng.normal(0.0, 0.55, size=dim)
        res = optimize.minimize(_obj, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 160})
        if float(res.fun) < best_val:
            best_val = float(res.fun)
            best_x = res.x.copy()

    S_ab, S_gm, _, _ = _unpack(best_x)
    per_area = {}
    for a, Kb in K_bars.items():
        rab, ds_ab, _ = _score_band(Kb[:, b_ab, :], S_ab, tgt_ab, idx_s, idx_d)
        rgm, _, sd_gm = _score_band(Kb[:, b_gm, :], S_gm, tgt_gm, idx_s, idx_d)
        per_area[a] = {"r_ab": rab, "r_gm40": rgm, "ds_ab": ds_ab, "sd_gm40": sd_gm}

    def _s_stats(S: np.ndarray) -> dict[str, Any]:
        eigs = np.linalg.eigvalsh(S)
        diag = np.maximum(np.real(np.diag(S)), 1e-30)
        coh = np.abs(S) / np.sqrt(np.outer(diag, diag))
        np.fill_diagonal(coh, 0.0)
        erank, pr = _effective_rank_stats(S)
        return {
            "min_eig": float(np.min(eigs)),
            "max_offdiag_coherency": float(np.max(coh)),
            "src_D_over_S": float(np.sum(diag[6:9]) / max(float(np.sum(diag[0:3])), 1e-30)),
            "src_S_over_D": float(np.sum(diag[0:3]) / max(float(np.sum(diag[6:9])), 1e-30)),
            "effective_rank": erank,
            "participation_ratio": pr,
        }

    return S_ab, S_gm, {
        "per_area": per_area,
        "S_ab_stats": _s_stats(S_ab),
        "S_gm_stats": _s_stats(S_gm),
    }


def analyze_feasible_covariance_family(
    K_pop_by_area: dict[str, np.ndarray],
    channel_order: tuple[tuple[str, str], ...],
    freqs_hz: np.ndarray,
    proto_ab: np.ndarray,
    proto_gm40: np.ndarray,
    channels_mm: np.ndarray,
    *,
    gamma_cap: float = 0.30,
    n_ensemble: int = 8,
    seed: int = 20261211,
) -> dict[str, Any]:
    """Characterize rank, leave-one-pair-out necessity, sparse-k complexity, and shared template."""
    K_bars = {a: np.mean(np.asarray(Kp, dtype=np.complex128), axis=0) for a, Kp in K_pop_by_area.items()}
    b_ab = (freqs_hz >= 10.0) & (freqs_hz <= 30.0)
    b_gm = (freqs_hz >= 40.0) & (freqs_hz <= 100.0)
    idx_s = int(np.argmin(np.abs(channels_mm - (-0.40))))
    idx_d = int(np.argmin(np.abs(channels_mm - 0.30)))
    tgt_ab = np.asarray(proto_ab, dtype=np.float64)
    tgt_gm = np.asarray(proto_gm40, dtype=np.float64)

    # 1. Rank sweep per area
    rank_sweep: dict[str, Any] = {}
    for area in K_bars:
        rank_sweep[area] = {}
        for rk in (1, 2, 3, 5):
            _, _, info = _fit_rank_r_for_areas(
                {area: K_bars[area]}, b_ab, b_gm, tgt_ab, tgt_gm, idx_s, idx_d,
                rank=rk, gamma_cap=gamma_cap, reg_mu=0.0, n_restarts=3, seed=seed + rk, areas_opt=(area,),
            )
            rank_sweep[area][f"rank_{rk}"] = {
                **info["per_area"][area],
                "S_ab_stats": info["S_ab_stats"],
                "S_gm_stats": info["S_gm_stats"],
            }

    # 2. Regularized V1 ensemble (n_ensemble=8) & leave-one-pair-out necessity audit
    K_v1 = K_bars["V1_macaque"]
    pairs = [(p, q) for p in range(9) for q in range(p + 1, 9)]
    pair_names = [f"{channel_order[p][0]}_{channel_order[p][1]}__{channel_order[q][0]}_{channel_order[q][1]}" for p, q in pairs]

    coh_ab_ens = np.zeros((n_ensemble, len(pairs)))
    coh_gm_ens = np.zeros((n_ensemble, len(pairs)))
    ph_ab_ens = np.zeros((n_ensemble, len(pairs)), dtype=np.complex128)
    ph_gm_ens = np.zeros((n_ensemble, len(pairs)), dtype=np.complex128)
    drop_ab_ens = np.zeros((n_ensemble, len(pairs)))
    drop_gm_ens = np.zeros((n_ensemble, len(pairs)))
    ens_base_scores = []

    for ei in range(n_ensemble):
        S_ab, S_gm, info = _fit_rank_r_for_areas(
            {"V1_macaque": K_v1}, b_ab, b_gm, tgt_ab, tgt_gm, idx_s, idx_d,
            rank=5, gamma_cap=gamma_cap, reg_mu=0.01, n_restarts=2, seed=seed + 100 + ei, areas_opt=("V1_macaque",),
        )
        rab0 = info["per_area"]["V1_macaque"]["r_ab"]
        rgm0 = info["per_area"]["V1_macaque"]["r_gm40"]
        ens_base_scores.append((rab0, rgm0))

        d_ab = np.sqrt(np.maximum(np.real(np.diag(S_ab)), 1e-30))
        d_gm = np.sqrt(np.maximum(np.real(np.diag(S_gm)), 1e-30))
        R_ab = S_ab / np.outer(d_ab, d_ab)
        R_gm = S_gm / np.outer(d_gm, d_gm)

        for pi, (p, q) in enumerate(pairs):
            coh_ab_ens[ei, pi] = abs(R_ab[p, q])
            coh_gm_ens[ei, pi] = abs(R_gm[p, q])
            ph_ab_ens[ei, pi] = R_ab[p, q] / max(abs(R_ab[p, q]), 1e-12)
            ph_gm_ens[ei, pi] = R_gm[p, q] / max(abs(R_gm[p, q]), 1e-12)

            Ra_mod = R_ab.copy()
            Ra_mod[p, q] = 0.0
            Ra_mod[q, p] = 0.0
            Ra_mod = _project_psd_unit_diag(Ra_mod)
            Sa_mod = (d_ab[:, None] * d_ab[None, :]) * Ra_mod
            rab_mod, _, _ = _score_band(K_v1[:, b_ab, :], Sa_mod, tgt_ab, idx_s, idx_d)
            drop_ab_ens[ei, pi] = rab0 - rab_mod

            Rg_mod = R_gm.copy()
            Rg_mod[p, q] = 0.0
            Rg_mod[q, p] = 0.0
            Rg_mod = _project_psd_unit_diag(Rg_mod)
            Sg_mod = (d_gm[:, None] * d_gm[None, :]) * Rg_mod
            rgm_mod, _, _ = _score_band(K_v1[:, b_gm, :], Sg_mod, tgt_gm, idx_s, idx_d)
            drop_gm_ens[ei, pi] = rgm0 - rgm_mod

    pair_audit = []
    for pi, pname in enumerate(pair_names):
        m_drop_ab = float(np.mean(drop_ab_ens[:, pi]))
        m_drop_gm = float(np.mean(drop_gm_ens[:, pi]))
        max_drop = max(m_drop_ab, m_drop_gm)
        pair_audit.append({
            "pair": pname,
            "p": pairs[pi][0],
            "q": pairs[pi][1],
            "mean_coh_ab": float(np.mean(coh_ab_ens[:, pi])),
            "mean_coh_gm": float(np.mean(coh_gm_ens[:, pi])),
            "phase_consistency_ab": float(abs(np.mean(ph_ab_ens[:, pi]))),
            "phase_consistency_gm": float(abs(np.mean(ph_gm_ens[:, pi]))),
            "mean_lopo_drop_r_ab": m_drop_ab,
            "mean_lopo_drop_r_gm40": m_drop_gm,
            "necessity": "necessary" if max_drop >= 0.03 else "optional",
        })
    pair_audit.sort(key=lambda r: max(r["mean_lopo_drop_r_ab"], r["mean_lopo_drop_r_gm40"]), reverse=True)

    # 3. Minimum covariance complexity (sparse-k off-diagonal pairs in V1)
    ab_ranked = sorted(range(len(pairs)), key=lambda i: float(np.mean(drop_ab_ens[:, i])), reverse=True)
    gm_ranked = sorted(range(len(pairs)), key=lambda i: float(np.mean(drop_gm_ens[:, i])), reverse=True)
    sparse_k: dict[str, Any] = {}
    for k_sp in (0, 1, 2, 3, 6):
        sel_ab = [pairs[i] for i in ab_ranked[:k_sp]]
        sel_gm = [pairs[i] for i in gm_ranked[:k_sp]]
        dim = 18 + 4 * k_sp
        bounds = [(-3.5, 3.5)] * 18 + [(-gamma_cap, gamma_cap)] * (4 * k_sp)

        def _unpack_sp(x: np.ndarray, s_ab=sel_ab, s_gm=sel_gm, kk=k_sp) -> tuple[np.ndarray, np.ndarray]:
            Ra = np.eye(9, dtype=np.complex128)
            Rg = np.eye(9, dtype=np.complex128)
            for idx_p, (pp, qq) in enumerate(s_ab):
                val = x[18 + 2 * idx_p] + 1j * x[18 + 2 * idx_p + 1]
                if abs(val) > gamma_cap:
                    val = val * (gamma_cap / abs(val))
                Ra[pp, qq] = val
                Ra[qq, pp] = np.conj(val)
            off_s = 18 + 2 * kk
            for idx_p, (pp, qq) in enumerate(s_gm):
                val = x[off_s + 2 * idx_p] + 1j * x[off_s + 2 * idx_p + 1]
                if abs(val) > gamma_cap:
                    val = val * (gamma_cap / abs(val))
                Rg[pp, qq] = val
                Rg[qq, pp] = np.conj(val)
            Ra = _project_psd_unit_diag(Ra)
            Rg = _project_psd_unit_diag(Rg)
            return _assemble_S(x[:9], Ra), _assemble_S(x[9:18], Rg)

        def _obj_sp(x: np.ndarray) -> float:
            Sa, Sg = _unpack_sp(x)
            rab, _, _ = _score_band(K_v1[:, b_ab, :], Sa, tgt_ab, idx_s, idx_d)
            rgm, _, _ = _score_band(K_v1[:, b_gm, :], Sg, tgt_gm, idx_s, idx_d)
            return -(rab + rgm)

        rng_sp = np.random.default_rng(seed + 500 + k_sp)
        best_v, best_x = 1e9, np.zeros(dim)
        for ri in range(3):
            x0 = np.zeros(dim) if ri == 0 else rng_sp.uniform(-0.2, 0.2, size=dim)
            res = optimize.minimize(_obj_sp, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 140})
            if float(res.fun) < best_v:
                best_v, best_x = float(res.fun), res.x.copy()
        Sa, Sg = _unpack_sp(best_x)
        rab, ds_ab, _ = _score_band(K_v1[:, b_ab, :], Sa, tgt_ab, idx_s, idx_d)
        rgm, _, sd_gm = _score_band(K_v1[:, b_gm, :], Sg, tgt_gm, idx_s, idx_d)
        da = np.real(np.diag(Sa))
        dg = np.real(np.diag(Sg))
        sparse_k[f"k_{k_sp}"] = {
            "k_offdiag": k_sp,
            "r_ab": rab,
            "r_gm40": rgm,
            "ds_ab": ds_ab,
            "sd_gm40": sd_gm,
            "src_D_over_S_ab": float(np.sum(da[6:9]) / max(float(np.sum(da[0:3])), 1e-30)),
            "src_S_over_D_gm": float(np.sum(dg[0:3]) / max(float(np.sum(dg[6:9])), 1e-30)),
        }

    # 4. Shared cross-area template across V1, V4_IT, dlPFC
    _, _, shared_info = _fit_rank_r_for_areas(
        K_bars, b_ab, b_gm, tgt_ab, tgt_gm, idx_s, idx_d,
        rank=5, gamma_cap=gamma_cap, reg_mu=0.01, n_restarts=4, seed=seed + 900,
        areas_opt=tuple(K_bars.keys()),
    )

    return {
        "gamma_cap": float(gamma_cap),
        "rank_sweep": rank_sweep,
        "v1_ensemble_summary": {
            "n_ensemble": n_ensemble,
            "r_ab_mean": float(np.mean([x[0] for x in ens_base_scores])),
            "r_ab_sd": float(np.std([x[0] for x in ens_base_scores], ddof=1)),
            "r_gm40_mean": float(np.mean([x[1] for x in ens_base_scores])),
            "r_gm40_sd": float(np.std([x[1] for x in ens_base_scores], ddof=1)),
            "n_necessary_pairs": int(sum(1 for r in pair_audit if r["necessity"] == "necessary")),
        },
        "v1_pair_necessity_top12": pair_audit[:12],
        "v1_sparse_k_complexity": sparse_k,
        "shared_cross_area_template": shared_info,
    }


def fit_linearized_dale_cortical_circuit(
    K_pop_by_area: dict[str, np.ndarray],
    channel_order: tuple[tuple[str, str], ...],
    freqs_hz: np.ndarray,
    proto_ab: np.ndarray,
    proto_gm40: np.ndarray,
    channels_mm: np.ndarray,
    allen_mask_9x9: np.ndarray,
    *,
    model_variant: str = "M0_full_dale_allen",
    stability_margin_s: float = 5.0,
    n_restarts: int = 5,
    seed: int = 20261211,
) -> dict[str, Any]:
    """Fit a Hurwitz-stable, Dale- and Allen-constrained stochastic circuit x_dot = A x + xi."""
    mask = np.asarray(allen_mask_9x9, dtype=bool).copy()
    if mask.shape != (9, 9):
        raise ValueError(f"allen_mask_9x9 must be (9, 9), got {mask.shape}")

    if model_variant == "M0_full_dale_allen":
        pop_tau_s = POP9_TAU_MS * 1e-3
        rec_tau_s = REC_TAU_MS * 1e-3
    elif model_variant == "M1_no_interlaminar":
        for i in range(9):
            for j in range(9):
                if (i // 3) != (j // 3):
                    mask[i, j] = False
        pop_tau_s = POP9_TAU_MS * 1e-3
        rec_tau_s = REC_TAU_MS * 1e-3
    elif model_variant == "M2_no_SST":
        for i in range(9):
            for j in range(9):
                if (i % 3 == 2) or (j % 3 == 2):
                    mask[i, j] = False
        pop_tau_s = POP9_TAU_MS * 1e-3
        rec_tau_s = REC_TAU_MS * 1e-3
    elif model_variant == "M3_uniform_timescales":
        pop_tau_s = np.full(9, 10.0e-3, dtype=np.float64)
        rec_tau_s = np.full(3, 5.0e-3, dtype=np.float64)
    else:
        raise ValueError(f"Unknown model_variant={model_variant!r}")

    active_edges = np.argwhere(mask)
    n_edges = int(active_edges.shape[0])

    K_bars = {a: np.mean(np.asarray(Kp, dtype=np.complex128), axis=0) for a, Kp in K_pop_by_area.items()}
    K_v1 = K_bars["V1_macaque"]
    b_ab = (freqs_hz >= 10.0) & (freqs_hz <= 30.0)
    b_gm = (freqs_hz >= 40.0) & (freqs_hz <= 100.0)
    # Use decimated frequency grids inside L-BFGS-B for speed, then evaluate full 1..150 Hz exactly
    f_ab_idx = np.flatnonzero(b_ab)[::2]
    f_gm_idx = np.flatnonzero(b_gm)[::4]
    f_opt_idx = np.concatenate([f_ab_idx, f_gm_idx])
    omega_opt = 2.0 * np.pi * freqs_hz[f_opt_idx]
    omega_full = 2.0 * np.pi * freqs_hz

    idx_s = int(np.argmin(np.abs(channels_mm - (-0.40))))
    idx_d = int(np.argmin(np.abs(channels_mm - 0.30)))
    tgt_ab = np.asarray(proto_ab, dtype=np.float64)
    tgt_gm = np.asarray(proto_gm40, dtype=np.float64)

    def _unpack(x: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        w_vals = np.exp(np.clip(x[:n_edges], -6.0, 7.5))
        W = np.zeros((9, 9), dtype=np.float64)
        W[active_edges[:, 0], active_edges[:, 1]] = w_vals
        A = np.diag(-1.0 / pop_tau_s) + W * POP9_DALE_SIGNS[None, :]
        q_diag = np.exp(np.clip(x[n_edges : n_edges + 9], -6.0, 6.0))
        q_ext = np.exp(np.clip(x[n_edges + 9 : n_edges + 12], -6.0, 6.0))
        return W, A, q_diag, q_ext

    def _compute_S_I(W: np.ndarray, A: np.ndarray, q_diag: np.ndarray, q_ext: np.ndarray, omegas: np.ndarray) -> np.ndarray:
        n_f = omegas.size
        S_I = np.zeros((n_f, 9, 9), dtype=np.complex128)
        eye9 = np.eye(9, dtype=np.complex128)
        Q_mat = np.diag(q_diag)
        H_rec = 1.0 / (1.0 + 1j * omegas[:, None] * rec_tau_s[None, :])  # [F, 3]
        # M_base[p, j]: synaptic current onto E-cell of layer l=p//3 from receptor r=p%3 and source pop j=3*l'+r
        M_base = np.zeros((9, 9), dtype=np.float64)
        for li in range(3):
            e_row = 3 * li
            for r in range(3):
                p = 3 * li + r
                for lp in range(3):
                    j = 3 * lp + r
                    M_base[p, j] = REC_SIGNS[r] * W[e_row, j]

        for fi in range(n_f):
            jw = 1j * omegas[fi]
            res = np.linalg.inv(jw * eye9 - A)
            S_x = res @ Q_mat @ res.conj().T
            M_f = M_base * H_rec[fi, np.arange(9) % 3][:, None]
            S_rec = M_f @ S_x @ M_f.conj().T
            for li in range(3):
                p_ampa = 3 * li
                S_rec[p_ampa, p_ampa] += (abs(H_rec[fi, 0]) ** 2) * q_ext[li]
            S_I[fi] = 0.5 * (S_rec + S_rec.conj().T)
        return S_I

    def _score_S_I(Kb: np.ndarray, S_I: np.ndarray, f_mask: np.ndarray, tgt: np.ndarray) -> tuple[float, float, float]:
        P_cf = np.einsum("cfp,fpq,cfq->cf", Kb[:, f_mask, :], S_I[f_mask], Kb[:, f_mask, :].conj()).real
        P_cf = np.maximum(P_cf, 0.0)
        mu = P_cf.mean(axis=0, keepdims=True)
        sd = np.maximum(P_cf.std(axis=0, keepdims=True), 1e-12)
        prof = ((P_cf - mu) / sd).mean(axis=1)
        pm = P_cf.mean(axis=1)
        return _pearson(prof, tgt), float(pm[idx_d] / max(pm[idx_s], 1e-30)), float(pm[idx_s] / max(pm[idx_d], 1e-30))

    dim = n_edges + 12
    bounds = [(-5.0, 7.2)] * n_edges + [(-5.0, 5.0)] * 12

    def _obj(x: np.ndarray) -> float:
        W, A, q_diag, q_ext = _unpack(x)
        eigs = np.linalg.eigvals(A)
        max_re = float(np.max(eigs.real))
        if max_re > -stability_margin_s:
            return 10.0 + 2.0 * (max_re + stability_margin_s) + 0.05 * ((max_re + stability_margin_s) ** 2)
        S_sub = _compute_S_I(W, A, q_diag, q_ext, omega_opt)
        n_ab_f = f_ab_idx.size
        P_ab = np.einsum("cfp,fpq,cfq->cf", K_v1[:, f_ab_idx, :], S_sub[:n_ab_f], K_v1[:, f_ab_idx, :].conj()).real
        P_gm = np.einsum("cfp,fpq,cfq->cf", K_v1[:, f_gm_idx, :], S_sub[n_ab_f:], K_v1[:, f_gm_idx, :].conj()).real
        P_ab = np.maximum(P_ab, 0.0)
        P_gm = np.maximum(P_gm, 0.0)
        rab = _pearson(((P_ab - P_ab.mean(0, keepdims=True)) / np.maximum(P_ab.std(0, keepdims=True), 1e-12)).mean(1), tgt_ab)
        rgm = _pearson(((P_gm - P_gm.mean(0, keepdims=True)) / np.maximum(P_gm.std(0, keepdims=True), 1e-12)).mean(1), tgt_gm)
        return -(rab + rgm)

    rng = np.random.default_rng(int(seed))
    best_val = 1e9
    best_x = np.concatenate([np.full(n_edges, 2.0), np.zeros(12)])
    for ri in range(n_restarts):
        x0 = np.concatenate([rng.uniform(1.0, 3.5, size=n_edges), rng.normal(0.0, 0.5, size=12)]) if ri > 0 else best_x.copy()
        res = optimize.minimize(_obj, x0, method="L-BFGS-B", bounds=bounds, options={"maxiter": 140})
        if float(res.fun) < best_val:
            best_val = float(res.fun)
            best_x = res.x.copy()

    W, A, q_diag, q_ext = _unpack(best_x)
    eigs_A = np.linalg.eigvals(A)
    max_real_eig = float(np.max(eigs_A.real))
    if max_real_eig > -stability_margin_s + 1e-6:
        raise RuntimeError(f"Linearized circuit {model_variant} failed Hurwitz margin: max_real_eig={max_real_eig}")

    S_I_full = _compute_S_I(W, A, q_diag, q_ext, omega_full)
    min_eig_SI = float(min(np.min(np.linalg.eigvalsh(S_I_full[fi])) for fi in range(omega_full.size)))

    # Verify Dale sign and Allen mask invariants
    mask_viol = int(np.sum(np.abs(W[~mask]) > 1e-12))
    A_off = A - np.diag(np.diag(A))
    dale_viol = 0
    for j in range(9):
        if POP9_DALE_SIGNS[j] > 0:
            dale_viol += int(np.sum(A_off[:, j] < -1e-12))
        else:
            dale_viol += int(np.sum(A_off[:, j] > 1e-12))

    area_scores = {}
    for a, Kb in K_bars.items():
        rab, ds_ab, _ = _score_S_I(Kb, S_I_full, b_ab, tgt_ab)
        rgm, _, sd_gm = _score_S_I(Kb, S_I_full, b_gm, tgt_gm)
        area_scores[a] = {"r_ab": rab, "r_gm40": rgm, "ds_ab": ds_ab, "sd_gm40": sd_gm}

    # Top-10 strongest synaptic pathways
    pathways = []
    for i, j in active_edges:
        pathways.append({
            "pathway": f"{POP9_NAMES[j]}->{POP9_NAMES[i]}",
            "sign": "+" if POP9_DALE_SIGNS[j] > 0 else "-",
            "weight_s_inv": float(W[i, j]),
        })
    pathways.sort(key=lambda r: r["weight_s_inv"], reverse=True)

    # Realized S_I cross-layer coherency summary in ab and gm40
    S_ab_mean = np.mean(S_I_full[b_ab], axis=0)
    S_gm_mean = np.mean(S_I_full[b_gm], axis=0)
    d_ab = np.sqrt(np.maximum(np.real(np.diag(S_ab_mean)), 1e-30))
    d_gm = np.sqrt(np.maximum(np.real(np.diag(S_gm_mean)), 1e-30))
    coh_ab = np.abs(S_ab_mean) / np.outer(d_ab, d_ab)
    coh_gm = np.abs(S_gm_mean) / np.outer(d_gm, d_gm)
    np.fill_diagonal(coh_ab, 0.0)
    np.fill_diagonal(coh_gm, 0.0)

    osc_freqs_hz = sorted({round(abs(float(ev.imag)) / (2.0 * np.pi), 2) for ev in eigs_A if abs(ev.imag) > 1e-3})
    return {
        "model_variant": model_variant,
        "n_active_edges": n_edges,
        "max_real_eig_A_s_inv": max_real_eig,
        "hurwitz_stable": bool(max_real_eig <= -stability_margin_s + 1e-6),
        "dale_sign_violations": dale_viol,
        "mask_violations": mask_viol,
        "min_eig_S_I": min_eig_SI,
        "damped_osc_freqs_hz": osc_freqs_hz,
        "area_scores": area_scores,
        "S_I_ab_src_D_over_S": float(np.sum(np.real(np.diag(S_ab_mean))[6:9]) / max(float(np.sum(np.real(np.diag(S_ab_mean))[0:3])), 1e-30)),
        "S_I_gm_src_S_over_D": float(np.sum(np.real(np.diag(S_gm_mean))[0:3]) / max(float(np.sum(np.real(np.diag(S_gm_mean))[6:9])), 1e-30)),
        "S_I_ab_max_coherency": float(np.max(coh_ab)),
        "S_I_gm_max_coherency": float(np.max(coh_gm)),
        "top10_pathways": pathways[:10],
    }
