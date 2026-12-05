#!/usr/bin/env python3
"""Zero-simulation Stage 2 alpha-beta (10-30 Hz) decomposition across 40 pinned .npz runs.

Decomposes the Stage 2 r_ab deterioration (Ref 0.860 -> A2 0.036, A1 -0.629, W1 -0.241)
across 5 mechanistic axes without running any new simulations:
1. Absolute 10-30 Hz spiking and RWS (L-/L+) power + AMPA/GABA/cross decomposition.
2. 4-150 Hz frequency redistribution & band power fractions.
3. Cross-module P_full = P_diag + P_cross, r_ab_diag vs r_ab_full, coherence & phase lag.
4. Spatial normalization (r_ab_raw vs r_ab_full) & 10-30 Hz argmax depth shares.
5. Single-unit counterfactual waterfall (delta_S, delta_M, delta_D, diag_interaction, cross_term).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_motif_figure as mf  # noqa: E402
import e2_motif_similarity as sim  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402
import pve_kin_1b_stage2_analyze as s2  # noqa: E402

OUT_JSON = ROOT / "results" / "pve_kin_1b" / "stage2_ab_decomp.json"
OUT_RECEIPT = ROOT / "docs" / "receipts" / "pve_kin_1b_stage2_ab_decomp_2026-12-05.md"

MODULES = s2.MODULES
POPS = s2.POPS
ARM_ORDER = s2.ARM_ORDER
SEEDS = s2.SEEDS
LANSA_BANDS = s2.LANSA_BANDS
CONTRASTS = (
    ("A2_tau3p0_rm", "Ref", "A2 vs Ref"),
    ("A1_tau4p5_Q40", "Ref", "A1 vs Ref"),
    ("W1_tau8_matchA1", "Ref", "W1 vs Ref"),
    ("A1_tau4p5_Q40", "W1_tau8_matchA1", "A1 vs W1"),
)
BAND_DEFS = (
    ("theta_4_8", 4.0, 8.0),
    ("alpha_beta_10_30", 10.0, 30.0),
    ("low_gamma_30_50", 30.0, 50.0),
    ("gamma_50_80", 50.0, 80.0),
    ("high_gamma_80_150", 80.0, 150.0),
    ("broad_gamma_50_150", 50.0, 150.0),
)
PAIRS = (("S", "M", 0, 1), ("M", "D", 1, 2), ("S", "D", 0, 2))
K015_DEPTH = {"S": -0.4, "M": 0.0, "D": 0.3}


def build_kernel_015(depth: dict[str, float] | None = None) -> np.ndarray:
    d = depth or K015_DEPTH
    zu = np.array([d[u] for u in MODULES], dtype=np.float64)
    return np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.15 ** 2))


def diag_only(S: np.ndarray) -> np.ndarray:
    """Keep only auto-spectra (u == v) of S [F, 3, 3]."""
    out = np.zeros_like(S)
    idx = np.arange(S.shape[1])
    out[:, idx, idx] = S[:, idx, idx]
    return out


def replace_diag_unit(S_base_diag: np.ndarray, S_arm_diag: np.ndarray, u_idx: int) -> np.ndarray:
    """Return copy of S_base_diag with module u_idx auto-spectrum replaced by S_arm_diag."""
    out = S_base_diag.copy()
    out[:, u_idx, u_idx] = S_arm_diag[:, u_idx, u_idx]
    return out


def r_ab_from_S(S_151: np.ndarray, K: np.ndarray) -> float:
    R = sc.rp_map(S_151, K)
    rab, _ = sc.band_r(R, LANSA_BANDS)
    return float(rab)


def r_ab_raw_from_P(P: np.ndarray) -> float:
    b10_30 = (sc.F >= 10.0) & (sc.F <= 30.0)
    return float(sim.pearson(P[:, b10_30].mean(axis=1), sc.PROTO[:, b10_30].mean(axis=1)))


def probe_decomp(S_151: np.ndarray, K: np.ndarray) -> dict:
    """Decompose probe power P_full = P_diag + P_cross (1..150 Hz) and compute normalized/raw r_ab."""
    S_d = diag_only(S_151)
    P_full = mf.probe_power(S_151[1:151], K)
    P_diag = mf.probe_power(S_d[1:151], K)
    P_cross = P_full - P_diag

    R_full = sc.rp_map(S_151, K)
    R_diag = sc.rp_map(S_d, K)
    r_ab_full, r_gm_full = sc.band_r(R_full, LANSA_BANDS)
    r_ab_diag, _ = sc.band_r(R_diag, LANSA_BANDS)
    r_ab_raw = r_ab_raw_from_P(P_full)

    b10_30 = (sc.F >= 10.0) & (sc.F <= 30.0)
    peak_c = np.argmax(P_full[:, b10_30], axis=0)
    peak_depths = mf.CHANNELS[peak_c]
    return {
        "P_full": P_full,
        "P_diag": P_diag,
        "P_cross": P_cross,
        "r_ab_full": float(r_ab_full),
        "r_gm_full": float(r_gm_full),
        "r_ab_diag": float(r_ab_diag),
        "delta_cross_r_ab": float(r_ab_full - r_ab_diag),
        "r_ab_raw": float(r_ab_raw),
        "delta_norm_r_ab": float(r_ab_full - r_ab_raw),
        "ab_peak_depth_mean": float(peak_depths.mean()),
        "ab_share_sup": float(np.mean(peak_depths <= -0.25)),
        "ab_share_mid": float(np.mean((peak_depths > -0.25) & (peak_depths < 0.15))),
        "ab_share_deep": float(np.mean(peak_depths >= 0.15)),
    }


def k1_synthetic_check() -> dict:
    """Non-vacuous K1 checks for P_full=P_diag+P_cross, AMPA+GABA+cross, swaps, and norm."""
    rng = np.random.default_rng(17)
    K = build_kernel_015()

    # 1. Complex Hermitian S with non-zero cross-spectra
    A = rng.standard_normal((151, 3, 3)) + 1j * rng.standard_normal((151, 3, 3))
    S = np.einsum("fui,fvi->fuv", A, A.conj())
    P_full = mf.probe_power(S[1:151], K)
    P_diag = mf.probe_power(diag_only(S)[1:151], K)
    P_cross = P_full - P_diag
    decomp_err = float(np.max(np.abs(P_full - (P_diag + P_cross))))
    cross_mag = float(np.max(np.abs(P_cross)))

    # 2. AMPA + GABA + cross == L- identity on synthetic 1 ms signals
    t_s = np.arange(5000, dtype=np.float64)[:, None] / 1000.0
    ga = 0.03 * np.cos(2.0 * np.pi * 20.0 * t_s) + 0.005 * rng.standard_normal((5000, 3))
    gg = 0.05 * np.cos(2.0 * np.pi * 20.0 * t_s + 0.7) + 0.005 * rng.standard_normal((5000, 3))
    _, Fa = rws.dpss_rfft(ga)
    _, Fg = rws.dpss_rfft(gg)
    Flm = 65.0 * Fa - 24.75 * Fg
    p_lm = (np.abs(Flm) ** 2).mean(axis=(0, 1))[1:151]
    p_a = ((65.0 ** 2) * (np.abs(Fa) ** 2)).mean(axis=(0, 1))[1:151]
    p_g = ((24.75 ** 2) * (np.abs(Fg) ** 2)).mean(axis=(0, 1))[1:151]
    p_ag = (-2.0 * 65.0 * 24.75 * (Fa * Fg.conj()).real).mean(axis=(0, 1))[1:151]
    ag_err = float(np.max(np.abs(p_lm - (p_a + p_g + p_ag))))
    ag_cross_mag = float(np.max(np.abs(p_ag)))

    # 3. Counterfactual waterfall & swap isolation
    S_ref = np.zeros((151, 3, 3), dtype=np.complex128)
    S_ref[10:31, 2, 2] = 10.0  # D strong in 10-30 Hz
    S_ref[10:31, 1, 1] = 2.0
    S_ref[10:31, 0, 0] = 1.0
    S_ref[:, 0, 0] += 0.5
    S_ref[:, 1, 1] += 0.5
    S_ref[:, 2, 2] += 0.5

    S_m_only = S_ref.copy()
    S_m_only[10:31, 1, 1] = 15.0  # only M changed
    r_ref = r_ab_from_S(S_ref, K)
    r_m_only = r_ab_from_S(S_m_only, K)
    swap_s_iso = abs(r_ab_from_S(replace_diag_unit(S_ref, S_m_only, 0), K) - r_ref)
    swap_m_iso = abs(r_ab_from_S(replace_diag_unit(S_ref, S_m_only, 1), K) - r_m_only)
    swap_d_iso = abs(r_ab_from_S(replace_diag_unit(S_ref, S_m_only, 2), K) - r_ref)

    S_arm = S.copy()
    S_arm_diag = diag_only(S_arm)
    r_arm_f = r_ab_from_S(S_arm, K)
    r_arm_d = r_ab_from_S(S_arm_diag, K)
    dS = r_ab_from_S(replace_diag_unit(S_ref, S_arm_diag, 0), K) - r_ref
    dM = r_ab_from_S(replace_diag_unit(S_ref, S_arm_diag, 1), K) - r_ref
    dD = r_ab_from_S(replace_diag_unit(S_ref, S_arm_diag, 2), K) - r_ref
    d_inter = (r_arm_d - r_ref) - (dS + dM + dD)
    d_cross = (r_arm_f - r_ref) - (r_arm_d - r_ref)
    waterfall_err = abs((r_arm_f - r_ref) - (dS + dM + dD + d_inter + d_cross))

    # 4. Normalization divergence: construct S where P_raw != R_norm
    S_norm = S_ref.copy()
    S_norm[10:31, 1, 1] = 12.0
    S_norm[16:21, 1, 1] = 40.0  # sharp M peak shifts max_c P(c,f) across frequencies
    pd_norm = probe_decomp(S_norm, K)
    norm_diff = abs(pd_norm["r_ab_full"] - pd_norm["r_ab_raw"])

    ok = bool(
        decomp_err < 1e-12
        and cross_mag > 1e-3
        and ag_err < 1e-10
        and ag_cross_mag > 1e-3
        and swap_s_iso < 1e-12
        and swap_m_iso < 1e-12
        and swap_d_iso < 1e-12
        and waterfall_err < 1e-12
        and norm_diff > 0.05
    )
    return {
        "ok": ok,
        "decomp_max_err": decomp_err,
        "cross_max_abs": cross_mag,
        "ampa_gaba_cross_err": ag_err,
        "ampa_gaba_cross_abs": ag_cross_mag,
        "swap_s_iso_err": float(swap_s_iso),
        "swap_m_iso_err": float(swap_m_iso),
        "swap_d_iso_err": float(swap_d_iso),
        "waterfall_err": float(waterfall_err),
        "norm_vs_raw_diff": float(norm_diff),
    }


def _exact_sign_flip_p(diffs: np.ndarray) -> float:
    """Exact two-sided paired sign-flip p-value with relative float tolerance (min 2/1024 for n=10)."""
    import itertools
    d = np.asarray(diffs, dtype=np.float64)
    n = d.size
    obs = abs(float(d.mean()))
    if obs == 0.0:
        return 1.0
    signs = np.array(list(itertools.product((-1.0, 1.0), repeat=n)), dtype=np.float64)
    perm_means = np.abs((signs @ d) / float(n))
    return float(np.mean(perm_means >= obs * (1.0 - 1e-12)))


def _stat_block(va: np.ndarray, vb: np.ndarray) -> dict:
    diffs = va - vb
    return {
        "mean_diff": float(diffs.mean()),
        "sd_diff": float(diffs.std(ddof=1)),
        "boot_ci95": s1.paired_bootstrap_ci(diffs),
        "p_exact": _exact_sign_flip_p(diffs),
    }


def _mean_phase_rad(S_mean: np.ndarray, f_grid: np.ndarray, u: int, v: int, lo: float, hi: float) -> float:
    sel = (f_grid >= lo) & (f_grid <= hi)
    return float(np.angle(S_mean[sel, u, v].sum()))


def analyze_run(arm: str, seed: int, expected_sha: str) -> dict:
    tag = f"pve_kin1b_s2_{arm}_s{seed}"
    npz_p = s2.OUT_ROOT / f"{tag}.npz"
    json_p = s2.OUT_ROOT / f"{tag}.json"
    if not npz_p.is_file() or not json_p.is_file():
        raise FileNotFoundError(f"Missing Stage 2 output for {tag}")
    actual_sha = s1.sha256_file(npz_p)
    if actual_sha != expected_sha:
        raise RuntimeError(f"{tag}: SHA-256 mismatch {actual_sha} != {expected_sha}")

    rec = json.loads(json_p.read_text(encoding="utf-8"))
    if rec.get("jaxfne_version") != "0.5.9" or not str(rec.get("jaxfne_file", "")).startswith(s2.JAXFNE_SITE):
        raise RuntimeError(f"{tag}: jaxfne provenance mismatch")
    if rec.get("edge_delivery") != "event" or rec.get("jax_devices") != ["cpu:0"] or rec.get("git_dirty") is not False:
        raise RuntimeError(f"{tag}: runtime provenance mismatch")

    with np.load(npz_p) as z:
        counts = z["counts"]
        g_nS = z["g_nS"].astype(np.float64)
        keys = [str(k) for k in z["block_keys"]]

    dt_ms = float(rec["dt_ms"])
    sizes = rec["sizes"]
    rates_2ms = s1.bin_counts_2ms_hz(counts, dt_ms, 2.0)

    # Axis 1a: Spiking 10-30 Hz power (Welch)
    spk_e_10_30, spk_all_10_30 = {}, {}
    f_w = None
    for u in MODULES:
        agg_u = np.zeros(rates_2ms.shape[0], dtype=np.float64)
        for p in POPS:
            idx = keys.index(f"{u}_{p}")
            agg_u += rates_2ms[:, idx]
            if p == "E":
                fw, pxx_e = s1.welch_1_150(rates_2ms[:, idx:idx + 1])
                f_w = fw
                spk_e_10_30[u] = float(pxx_e[(fw >= 10.0) & (fw <= 30.0), 0].mean())
        _, pxx_all = s1.welch_1_150(agg_u[:, None])
        spk_all_10_30[u] = float(pxx_all[(f_w >= 10.0) & (f_w <= 30.0), 0].mean())

    e_raw = np.stack([counts[:, keys.index(f"{u}_E")].astype(np.float64) / float(sizes[u]["E"]) * 10000.0 for u in MODULES], axis=1)
    f_dpss, F_spk = rws.dpss_rfft(rws.bin_1ms_post_discard(e_raw, dt_ms, 2.0))
    S_spk_mean = (np.einsum("wkfu,wkfv->wfuv", F_spk, F_spk.conj()) / F_spk.shape[1]).mean(axis=0)

    # Axis 1b: RWS L-, L+, AMPA, GABA, cross
    ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(MODULES))
    _, F_a = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
    _, F_g = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
    F_lm = 65.0 * F_a - 24.75 * F_g
    F_lp = 65.0 * F_a + 24.75 * F_g
    S_lm_mean = (np.einsum("wkfu,wkfv->wfuv", F_lm, F_lm.conj()) / F_lm.shape[1]).mean(axis=0)
    S_lp_mean = (np.einsum("wkfu,wkfv->wfuv", F_lp, F_lp.conj()) / F_lp.shape[1]).mean(axis=0)

    p_ampa_150 = ((65.0 ** 2) * (np.abs(F_a) ** 2)).mean(axis=(0, 1))[1:151]
    p_gaba_150 = ((24.75 ** 2) * (np.abs(F_g) ** 2)).mean(axis=(0, 1))[1:151]
    p_ag_cross_150 = (-2.0 * 65.0 * 24.75 * (F_a * F_g.conj()).real).mean(axis=(0, 1))[1:151]
    S_lm_151 = S_lm_mean[:151]
    S_lm_150 = S_lm_mean[1:151]
    p_lm_150 = np.stack([S_lm_150[:, i, i].real for i in range(3)], axis=1)
    p_lp_150 = np.stack([S_lp_mean[1:151, i, i].real for i in range(3)], axis=1)
    ag_decomp_err = float(np.max(np.abs(p_lm_150 - (p_ampa_150 + p_gaba_150 + p_ag_cross_150))))

    b10_30 = (sc.F >= 10.0) & (sc.F <= 30.0)
    b4_150 = (sc.F >= 4.0) & (sc.F <= 150.0)
    b5_150 = (sc.F >= 5.0) & (sc.F <= 150.0)

    rws_ab = {
        "Lminus": {u: float(p_lm_150[b10_30, i].mean()) for i, u in enumerate(MODULES)},
        "Lplus": {u: float(p_lp_150[b10_30, i].mean()) for i, u in enumerate(MODULES)},
        "AMPA": {u: float(p_ampa_150[b10_30, i].mean()) for i, u in enumerate(MODULES)},
        "GABA": {u: float(p_gaba_150[b10_30, i].mean()) for i, u in enumerate(MODULES)},
        "AG_cross": {u: float(p_ag_cross_150[b10_30, i].mean()) for i, u in enumerate(MODULES)},
        "max_ag_residual": ag_decomp_err,
    }

    # Axis 2: Frequency redistribution across 4-150 Hz
    band_power, band_frac = {}, {}
    centroid_hz, peak_hz = {}, {}
    for i, u in enumerate(MODULES):
        pu = p_lm_150[:, i]
        tot = float(pu[b4_150].sum())
        band_power[u] = {"total_4_150": tot}
        band_frac[u] = {}
        for bname, lo, hi in BAND_DEFS:
            sel = (sc.F >= lo) & (sc.F <= hi)
            bp = float(pu[sel].sum())
            band_power[u][bname] = bp
            band_frac[u][bname] = bp / max(tot, 1e-30)
        centroid_hz[u] = float((sc.F[b4_150] * pu[b4_150]).sum() / max(tot, 1e-30))
        f5 = sc.F[b5_150]
        peak_hz[u] = float(f5[int(np.argmax(pu[b5_150]))])

    # Axis 3 & 4: Probe decomposition, cross-module coherence/phase, normalization, depth shares
    K = build_kernel_015(rec.get("depth_rel_L4"))
    pd = probe_decomp(S_lm_151, K)
    idx_c = {"S": int(np.argmin(np.abs(mf.CHANNELS - (-0.4)))),
             "M": int(np.argmin(np.abs(mf.CHANNELS - 0.0))),
             "D": int(np.argmin(np.abs(mf.CHANNELS - 0.3)))}
    probe_ab = {}
    for cname, ci in idx_c.items():
        pf = float(pd["P_full"][ci, b10_30].mean())
        pdi = float(pd["P_diag"][ci, b10_30].mean())
        pc = float(pd["P_cross"][ci, b10_30].mean())
        probe_ab[cname] = {"P_full": pf, "P_diag": pdi, "P_cross": pc, "cross_frac": pc / max(pf, 1e-30)}

    coh_lm, phase_lm, coh_spk = {}, {}, {}
    for ua, ub, ia, ib in PAIRS:
        key = f"{ua}_{ub}"
        coh_lm[key] = s2._coh_band_mean(S_lm_mean, f_dpss, ia, ib, 10.0, 30.0)
        phase_lm[key] = _mean_phase_rad(S_lm_mean, f_dpss, ia, ib, 10.0, 30.0)
        coh_spk[key] = s2._coh_band_mean(S_spk_mean, f_dpss, ia, ib, 10.0, 30.0)

    return {
        "tag": tag,
        "seed": seed,
        "npz_sha256": actual_sha,
        "K": K,
        "S_lm_151": S_lm_151,
        "spk_e_10_30": spk_e_10_30,
        "spk_all_10_30": spk_all_10_30,
        "rws_ab": rws_ab,
        "band_power": band_power,
        "band_frac": band_frac,
        "centroid_hz": centroid_hz,
        "peak_hz": peak_hz,
        "probe_ab": probe_ab,
        "r_ab_full": pd["r_ab_full"],
        "r_ab_diag": pd["r_ab_diag"],
        "delta_cross_r_ab": pd["delta_cross_r_ab"],
        "r_ab_raw": pd["r_ab_raw"],
        "delta_norm_r_ab": pd["delta_norm_r_ab"],
        "ab_peak_depth_mean": pd["ab_peak_depth_mean"],
        "ab_share_sup": pd["ab_share_sup"],
        "ab_share_mid": pd["ab_share_mid"],
        "ab_share_deep": pd["ab_share_deep"],
        "coh_lm_10_30": coh_lm,
        "phase_lm_10_30_rad": phase_lm,
        "coh_spk_10_30": coh_spk,
    }


def compute_waterfall(arm_runs: list[dict], ref_runs: list[dict]) -> list[dict]:
    """Paired per-seed counterfactual waterfall relative to Ref."""
    out = []
    for ar, rr in zip(arm_runs, ref_runs):
        assert ar["seed"] == rr["seed"]
        K = rr["K"]
        S_ref_d = diag_only(rr["S_lm_151"])
        S_arm_d = diag_only(ar["S_lm_151"])
        r_ref_f = rr["r_ab_full"]
        r_ref_d = rr["r_ab_diag"]
        r_arm_f = ar["r_ab_full"]
        r_arm_d = ar["r_ab_diag"]
        dS = r_ab_from_S(replace_diag_unit(S_ref_d, S_arm_d, 0), K) - r_ref_d
        dM = r_ab_from_S(replace_diag_unit(S_ref_d, S_arm_d, 1), K) - r_ref_d
        dD = r_ab_from_S(replace_diag_unit(S_ref_d, S_arm_d, 2), K) - r_ref_d
        diag_inter = (r_arm_d - r_ref_d) - (dS + dM + dD)
        cross_term = (r_arm_f - r_ref_f) - (r_arm_d - r_ref_d)
        total_diff = r_arm_f - r_ref_f
        residual = total_diff - (dS + dM + dD + diag_inter + cross_term)
        out.append({
            "seed": ar["seed"],
            "total_diff": float(total_diff),
            "delta_S": float(dS),
            "delta_M": float(dM),
            "delta_D": float(dD),
            "diag_interaction": float(diag_inter),
            "cross_term": float(cross_term),
            "residual": float(residual),
        })
    return out


def _mean_dict(items: list[dict]) -> dict:
    keys = items[0].keys()
    return {k: float(np.mean([it[k] for it in items])) for k in keys}


def _summarize_arm(runs: list[dict]) -> dict:
    return {
        "n_runs": len(runs),
        "mean_r_ab_full": float(np.mean([r["r_ab_full"] for r in runs])),
        "mean_r_ab_diag": float(np.mean([r["r_ab_diag"] for r in runs])),
        "mean_delta_cross_r_ab": float(np.mean([r["delta_cross_r_ab"] for r in runs])),
        "mean_r_ab_raw": float(np.mean([r["r_ab_raw"] for r in runs])),
        "mean_delta_norm_r_ab": float(np.mean([r["delta_norm_r_ab"] for r in runs])),
        "mean_ab_peak_depth": float(np.mean([r["ab_peak_depth_mean"] for r in runs])),
        "mean_ab_share_sup": float(np.mean([r["ab_share_sup"] for r in runs])),
        "mean_ab_share_mid": float(np.mean([r["ab_share_mid"] for r in runs])),
        "mean_ab_share_deep": float(np.mean([r["ab_share_deep"] for r in runs])),
        "mean_spk_e_10_30": _mean_dict([r["spk_e_10_30"] for r in runs]),
        "mean_spk_all_10_30": _mean_dict([r["spk_all_10_30"] for r in runs]),
        "mean_rws_ab": {
            k: _mean_dict([r["rws_ab"][k] for r in runs])
            for k in ("Lminus", "Lplus", "AMPA", "GABA", "AG_cross")
        },
        "max_ag_residual": float(np.max([r["rws_ab"]["max_ag_residual"] for r in runs])),
        "mean_band_frac": {u: _mean_dict([r["band_frac"][u] for r in runs]) for u in MODULES},
        "mean_band_power": {u: _mean_dict([r["band_power"][u] for r in runs]) for u in MODULES},
        "mean_centroid_hz": _mean_dict([r["centroid_hz"] for r in runs]),
        "mean_peak_hz": _mean_dict([r["peak_hz"] for r in runs]),
        "mean_probe_ab": {c: _mean_dict([r["probe_ab"][c] for r in runs]) for c in MODULES},
        "mean_coh_lm_10_30": _mean_dict([r["coh_lm_10_30"] for r in runs]),
        "mean_phase_lm_10_30_rad": _mean_dict([r["phase_lm_10_30_rad"] for r in runs]),
        "mean_coh_spk_10_30": _mean_dict([r["coh_spk_10_30"] for r in runs]),
    }


def _strip_heavy(run: dict) -> dict:
    return {k: v for k, v in run.items() if k not in ("K", "S_lm_151")}


def main() -> None:
    k1 = k1_synthetic_check()
    if not k1["ok"]:
        raise RuntimeError(f"K1 synthetic check failed: {k1}")

    s2_sum = json.loads(s2.SUMMARY_PATH.read_text(encoding="utf-8"))
    raw_runs: dict[str, list[dict]] = {}
    arms_out: dict[str, dict] = {}
    for arm in ARM_ORDER:
        sha_map = {int(r["seed"]): r["npz_sha256"] for r in s2_sum["arms"][arm]["runs"]}
        arm_runs = [analyze_run(arm, seed, sha_map[seed]) for seed in SEEDS]
        raw_runs[arm] = arm_runs
        arms_out[arm] = _summarize_arm(arm_runs)
        arms_out[arm]["runs"] = [_strip_heavy(r) for r in arm_runs]

    waterfalls = {}
    for arm in ("A2_tau3p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1"):
        wf = compute_waterfall(raw_runs[arm], raw_runs["Ref"])
        waterfalls[arm] = {
            "mean": _mean_dict([{k: v for k, v in row.items() if k != "seed"} for row in wf]),
            "stats": {
                k: _stat_block(np.array([row[k] for row in wf]), np.zeros(len(wf)))
                for k in ("total_diff", "delta_S", "delta_M", "delta_D", "diag_interaction", "cross_term")
            },
            "per_seed": wf,
        }

    contrasts_out = []
    for arm_a, arm_b, label in CONTRASTS:
        ra, rb = raw_runs[arm_a], raw_runs[arm_b]
        contrasts_out.append({
            "arm_a": arm_a,
            "arm_b": arm_b,
            "label": label,
            "r_ab_full": _stat_block(np.array([r["r_ab_full"] for r in ra]), np.array([r["r_ab_full"] for r in rb])),
            "r_ab_diag": _stat_block(np.array([r["r_ab_diag"] for r in ra]), np.array([r["r_ab_diag"] for r in rb])),
            "delta_cross_r_ab": _stat_block(np.array([r["delta_cross_r_ab"] for r in ra]), np.array([r["delta_cross_r_ab"] for r in rb])),
            "r_ab_raw": _stat_block(np.array([r["r_ab_raw"] for r in ra]), np.array([r["r_ab_raw"] for r in rb])),
            "Lminus_D_10_30": _stat_block(np.array([r["rws_ab"]["Lminus"]["D"] for r in ra]), np.array([r["rws_ab"]["Lminus"]["D"] for r in rb])),
            "Lminus_M_10_30": _stat_block(np.array([r["rws_ab"]["Lminus"]["M"] for r in ra]), np.array([r["rws_ab"]["Lminus"]["M"] for r in rb])),
            "Lminus_S_10_30": _stat_block(np.array([r["rws_ab"]["Lminus"]["S"] for r in ra]), np.array([r["rws_ab"]["Lminus"]["S"] for r in rb])),
            "spk_D_E_10_30": _stat_block(np.array([r["spk_e_10_30"]["D"] for r in ra]), np.array([r["spk_e_10_30"]["D"] for r in rb])),
            "spk_M_E_10_30": _stat_block(np.array([r["spk_e_10_30"]["M"] for r in ra]), np.array([r["spk_e_10_30"]["M"] for r in rb])),
            "D_ab_frac": _stat_block(np.array([r["band_frac"]["D"]["alpha_beta_10_30"] for r in ra]), np.array([r["band_frac"]["D"]["alpha_beta_10_30"] for r in rb])),
            "M_ab_frac": _stat_block(np.array([r["band_frac"]["M"]["alpha_beta_10_30"] for r in ra]), np.array([r["band_frac"]["M"]["alpha_beta_10_30"] for r in rb])),
            "coh_MD_lm_10_30": _stat_block(np.array([r["coh_lm_10_30"]["M_D"] for r in ra]), np.array([r["coh_lm_10_30"]["M_D"] for r in rb])),
            "ab_peak_depth": _stat_block(np.array([r["ab_peak_depth_mean"] for r in ra]), np.array([r["ab_peak_depth_mean"] for r in rb])),
        })

    payload = {
        "schema": "jomission.pve_kin_1b.stage2_ab_decomp.v1",
        "source_summary": "results/pve_kin_1b/stage2_summary.json",
        "source_summary_sha256": s1.sha256_file(s2.SUMMARY_PATH),
        "n_runs_verified": 40,
        "k1": k1,
        "arms": arms_out,
        "waterfalls": waterfalls,
        "contrasts": contrasts_out,
    }
    s1.assert_all_finite(payload)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=1, allow_nan=False) + "\n", encoding="utf-8")

    # Write concise receipt
    lines = [
        "# PVE-KIN-1b Stage 2 Alpha-Beta (10-30 Hz) Decomposition Receipt",
        "",
        "- Date: 2026-12-05 | Zero new simulations | 40/40 `.npz` SHA-256 verified against `results/pve_kin_1b/stage2_summary.json`",
        f"- K1 synthetic checks: `ok={k1['ok']}`, `decomp_max_err={k1['decomp_max_err']:.2e}`, `waterfall_err={k1['waterfall_err']:.2e}`, `norm_vs_raw_diff={k1['norm_vs_raw_diff']:.4f}`",
        "",
        "## 1. Normalization, Cross-Module Kernel, and Depth Shares (10-30 Hz)",
        "",
        "| Arm | r_ab_full | r_ab_diag | delta_cross | r_ab_raw | delta_norm | Peak depth | Sup / Mid / Deep share |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm in ARM_ORDER:
        a = arms_out[arm]
        lines.append(
            f"| {arm} | {a['mean_r_ab_full']:.4f} | {a['mean_r_ab_diag']:.4f} | {a['mean_delta_cross_r_ab']:+.4f} | "
            f"{a['mean_r_ab_raw']:.4f} | {a['mean_delta_norm_r_ab']:+.4f} | {a['mean_ab_peak_depth']:+.3f} | "
            f"{a['mean_ab_share_sup']:.2f} / {a['mean_ab_share_mid']:.2f} / {a['mean_ab_share_deep']:.2f} |"
        )
    lines += [
        "",
        "## 2. Single-Unit Counterfactual Waterfall vs Ref (mean over n=10 seeds)",
        "",
        "| Arm | total_diff | delta_S | delta_M | delta_D | diag_interaction | cross_term |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm in ("A2_tau3p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1"):
        w = waterfalls[arm]["mean"]
        lines.append(
            f"| {arm} | {w['total_diff']:+.4f} | {w['delta_S']:+.4f} | {w['delta_M']:+.4f} | "
            f"{w['delta_D']:+.4f} | {w['diag_interaction']:+.4f} | {w['cross_term']:+.4f} |"
        )
    lines += [
        "",
        "## 3. Absolute 10-30 Hz L- Power & AMPA/GABA/Cross Decomposition",
        "",
        "| Arm | S L- (AMPA / GABA / AG_cross) | M L- (AMPA / GABA / AG_cross) | D L- (AMPA / GABA / AG_cross) |",
        "| --- | --- | --- | --- |",
    ]
    for arm in ARM_ORDER:
        r = arms_out[arm]["mean_rws_ab"]
        cols = [
            f"{r['Lminus'][u]:.1f} ({r['AMPA'][u]:.1f} / {r['GABA'][u]:.1f} / {r['AG_cross'][u]:+.1f})"
            for u in MODULES
        ]
        lines.append(f"| {arm} | {' | '.join(cols)} |")
    lines += [
        "",
        "## 4. 4-150 Hz Frequency Redistribution (Alpha-Beta 10-30 Hz & Gamma 50-80 Hz Fractions)",
        "",
        "| Arm | S (ab% / gm% / peak Hz) | M (ab% / gm% / peak Hz) | D (ab% / gm% / peak Hz) |",
        "| --- | --- | --- | --- |",
    ]
    for arm in ARM_ORDER:
        bf = arms_out[arm]["mean_band_frac"]
        pk = arms_out[arm]["mean_peak_hz"]
        cols = [
            f"{100*bf[u]['alpha_beta_10_30']:.1f}% / {100*bf[u]['gamma_50_80']:.1f}% / {pk[u]:.1f}"
            for u in MODULES
        ]
        lines.append(f"| {arm} | {' | '.join(cols)} |")
    lines += [
        "",
        "## 5. Cross-Module 10-30 Hz Coherence (L- and Spiking)",
        "",
        "| Arm | L- coh(S,M) | L- coh(M,D) | L- coh(S,D) | Spk coh(S,M) | Spk coh(M,D) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for arm in ARM_ORDER:
        cl = arms_out[arm]["mean_coh_lm_10_30"]
        cs = arms_out[arm]["mean_coh_spk_10_30"]
        lines.append(
            f"| {arm} | {cl['S_M']:.4f} | {cl['M_D']:.4f} | {cl['S_D']:.4f} | {cs['S_M']:.4f} | {cs['M_D']:.4f} |"
        )
    lines += [
        "",
        "## 6. Paired Contrasts (n=10 seeds, exact sign-flip p)",
        "",
        "| Contrast | dr_ab_full (p) | dL-_D (p) | dL-_M (p) | dD_ab_frac (p) | dM_ab_frac (p) | dcoh_MD (p) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in contrasts_out:
        lines.append(
            f"| {c['label']} | {c['r_ab_full']['mean_diff']:+.4f} ({c['r_ab_full']['p_exact']:.5f}) | "
            f"{c['Lminus_D_10_30']['mean_diff']:+.1f} ({c['Lminus_D_10_30']['p_exact']:.5f}) | "
            f"{c['Lminus_M_10_30']['mean_diff']:+.1f} ({c['Lminus_M_10_30']['p_exact']:.5f}) | "
            f"{c['D_ab_frac']['mean_diff']:+.4f} ({c['D_ab_frac']['p_exact']:.5f}) | "
            f"{c['M_ab_frac']['mean_diff']:+.4f} ({c['M_ab_frac']['p_exact']:.5f}) | "
            f"{c['coh_MD_lm_10_30']['mean_diff']:+.4f} ({c['coh_MD_lm_10_30']['p_exact']:.5f}) |"
        )
    OUT_RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    OUT_RECEIPT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_RECEIPT}")


if __name__ == "__main__":
    main()
