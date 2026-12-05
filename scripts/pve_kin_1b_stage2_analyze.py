#!/usr/bin/env python3
"""PVE-KIN-1b Stage 2 multi-tier analyzer and receipt generator (SEAL_PVE_KIN_1B_STAGE2.md).

Evaluates all 6 Sol §6 analytical distinctions across 40 full-column runs (4 arms x s11..s20):
1. Absolute vs. normalized gamma power (P_raw, P_excess, M_mod, Poisson ratio, rel S/M/D, 21-ch R)
2. Spiking (Tier 1a/1b) vs. unit RWS (Tier 2 L-/L+) vs. kernel-K (Tier 3, sigma in {0.15, 0.20})
3. Local M vs. cross-module propagation (S/M/D power + (S,M) and (M,D) coherence)
4. Gamma recovery vs. deep alpha-beta preservation (e2_scorer joint motif criteria + r_ab)
5. Kinetics, Q = w*tau, and all 9 population firing rates ({S,M,D}_{E,PV,SOM})
6. RWS sign (L- vs L+) and kernel width (0.15 vs 0.20) sensitivity across 50-150 & 50-80 Hz
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402

OUT_ROOT = ROOT / "outputs" / "pve_kin_1b_stage2"
CALIB_PATH = OUT_ROOT / "pilot" / "calibration.json"
SUMMARY_PATH = ROOT / "results" / "pve_kin_1b" / "stage2_summary.json"
RECEIPT_PATH = ROOT / "docs" / "receipts" / "pve_kin_1b_stage2_2026-12-05.md"

JAXFNE_SITE = "/mnt/d/repos/_work/_temp_jaxfne_351f6048"
MODULES = ("S", "M", "D")
POPS = ("E", "PV", "SOM")
ARM_ORDER = ("Ref", "A2_tau3p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1")
SEEDS = tuple(range(11, 21))
PRIMARY_CONTRASTS = (
    ("A2_tau3p0_rm", "Ref", "A2_tau3p0_rm vs Ref"),
    ("A1_tau4p5_Q40", "W1_tau8_matchA1", "A1_tau4p5_Q40 vs W1_tau8_matchA1"),
    ("A1_tau4p5_Q40", "Ref", "A1_tau4p5_Q40 vs Ref"),
)
LANSA_BANDS = ((10.0, 30.0), (50.0, 150.0))
HERRERA_BANDS = ((15.0, 35.0), (50.0, 80.0))


def _coh_band_mean(S_mean: np.ndarray, f_grid: np.ndarray, u: int, v: int, lo: float, hi: float) -> float:
    """Mean magnitude-squared coherence |S_uv|^2 / (S_uu * S_vv) over [lo, hi] Hz."""
    sel = (f_grid >= lo) & (f_grid <= hi)
    num = np.abs(S_mean[sel, u, v]) ** 2
    den = np.maximum(S_mean[sel, u, u].real * S_mean[sel, v, v].real, 1e-30)
    return float(np.mean(num / den))


def _cross_module_norm(p_150: np.ndarray) -> np.ndarray:
    return p_150 / np.maximum(p_150.max(axis=1, keepdims=True), 1e-30)


def _tier_ordering(vals: dict[str, float]) -> str:
    return ">".join(sorted(MODULES, key=lambda u: vals[u], reverse=True))


def _kernel_tier3(S: np.ndarray, K: np.ndarray, sigma: float) -> dict:
    S_mean = S.mean(axis=0)
    R = sc.rp_map(S_mean, K)
    rab_l, rgm_l = sc.band_r(R, LANSA_BANDS)
    rab_h, rgm_h = sc.band_r(R, HERRERA_BANDS)
    mid_sel = (mf.CHANNELS >= -0.2) & (mf.CHANNELS <= 0.0)
    b50_150 = (sc.F >= 50.0) & (sc.F <= 150.0)
    b50_80 = (sc.F >= 50.0) & (sc.F <= 80.0)
    return {
        "sigma": sigma,
        "R": R,
        "r_proto": sc.r_proto(R),
        "r_ab_150": rab_l,
        "r_gm_150": rgm_l,
        "r_ab_80": rab_h,
        "r_gm_80": rgm_h,
        "mid_gamma_150": float(R[np.ix_(mid_sel, b50_150)].mean()),
        "mid_gamma_80": float(R[np.ix_(mid_sel, b50_80)].mean()),
    }


def _stat_block(va: np.ndarray, vb: np.ndarray) -> dict:
    diffs = va - vb
    return {
        "per_seed_diff": diffs.tolist(),
        "mean_diff": float(diffs.mean()),
        "sd_diff": float(diffs.std(ddof=1)),
        "boot_ci95": s1.paired_bootstrap_ci(diffs),
        "p_exact": s1.exact_paired_sign_flip_p(diffs),
    }


def classify_stage2_outcome(contrasts: list[dict], arms_out: dict, all_stable: bool) -> dict:
    """Classify Stage 2 outcome under SEAL_PVE_KIN_1B_STAGE2.md rules."""
    if not all_stable:
        return {"classification": "STOP_UNSTABLE", "reason": "One or more module E rates fell outside [0.1, 100] Hz."}
    c_a2 = next(c for c in contrasts if c["arm_a"] == "A2_tau3p0_rm" and c["arm_b"] == "Ref")
    c_a1_w1 = next(c for c in contrasts if c["arm_a"] == "A1_tau4p5_Q40" and c["arm_b"] == "W1_tau8_matchA1")
    c_a1_ref = next(c for c in contrasts if c["arm_a"] == "A1_tau4p5_Q40" and c["arm_b"] == "Ref")

    gamma_rec = any(
        c["r_gm_150_Lminus_s015"]["mean_diff"] >= 0.15 and c["r_gm_150_Lminus_s015"]["p_holm"] < 0.05
        for c in (c_a2, c_a1_w1, c_a1_ref)
    )
    ab_ok = all(
        arms_out[a]["tier3_Lminus_s015"]["mean_r_ab_150"] >= 0.6
        for a in ("A2_tau3p0_rm", "A1_tau4p5_Q40")
    ) and not any(
        c["r_gm_150_Lminus_s015"]["mean_diff"] >= 0.15
        and c["r_gm_150_Lminus_s015"]["p_holm"] < 0.05
        and c["r_ab_150_Lminus_s015"]["mean_diff"] <= -0.10
        for c in (c_a2, c_a1_w1, c_a1_ref)
    )
    spiking_rec = any(
        c["m_mod_50_80_db"]["mean_diff"] >= 1.0 and c["m_mod_50_80_db"]["p_holm"] < 0.05
        for c in (c_a2, c_a1_w1, c_a1_ref)
    )

    if gamma_rec:
        if not ab_ok:
            return {
                "classification": "GAMMA_RECOVERED_AB_DETERIORATED",
                "reason": "Tier 3 r_gm improved significantly (>= +0.15, p_Holm < 0.05) while r_ab dropped below 0.6.",
            }
        if (
            c_a1_ref["r_gm_150_Lminus_s015"]["mean_diff"] >= 0.15
            and c_a1_w1["r_gm_150_Lminus_s015"]["mean_diff"] < 0.05
            and c_a2["r_gm_150_Lminus_s015"]["mean_diff"] < 0.15
        ):
            return {
                "classification": "STRENGTH_ARTIFACT",
                "reason": "W1_tau8_matchA1 reproduced A1_tau4p5_Q40 Tier 3 r_gm without kinetic advantage.",
            }
        return {
            "classification": "MOTIF_RECOVERED",
            "reason": "Tier 3 r_gm improved significantly (>= +0.15, p_Holm < 0.05) while preserving alpha-beta (r_ab >= 0.6).",
        }
    if spiking_rec:
        return {
            "classification": "CIRCUIT_READOUT_DISSOCIATION",
            "reason": "Tier 1 M spiking gamma modulation increased significantly (>= +1.0 dB, p_Holm < 0.05) without Tier 3 r_gm recovery (< +0.15).",
        }
    return {
        "classification": "COUPLED_NULL",
        "reason": "Neither Tier 1 M spiking gamma modulation nor Tier 3 r_gm improved significantly in the coupled 3-unit column.",
    }


def k1_synthetic_check() -> dict:
    """Non-vacuous K1 checks: L- vs L+ readout separation, PROTO vs inverted r_gm, m=3 Holm, outcome rules."""
    rng = np.random.default_rng(7)
    depth = {"S": -0.4, "M": 0.0, "D": 0.3}
    zu = np.array([depth[u] for u in MODULES])
    K = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * 0.15 ** 2))
    # Planted spectrum matching PROTO (S gamma > M > D; D alpha-beta > M > S) vs inverted (D gamma > M > S)
    S_good = np.zeros((4, 151, 3, 3), dtype=np.float64)
    S_bad = np.zeros((4, 151, 3, 3), dtype=np.float64)
    for w in range(4):
        jitter = 1.0 + 0.02 * rng.standard_normal((151, 3))
        S_good[w, 10:31, 2, 2] = 10.0 * jitter[10:31, 2]
        S_good[w, 10:31, 1, 1] = 4.0 * jitter[10:31, 1]
        S_good[w, 50:151, 0, 0] = 10.0 * jitter[50:151, 0]
        S_good[w, 50:151, 1, 1] = 5.0 * jitter[50:151, 1]
        S_good[w, 1:, 0, 0] += 0.5 * jitter[1:, 0]
        S_good[w, 1:, 1, 1] += 0.5 * jitter[1:, 1]
        S_good[w, 1:, 2, 2] += 0.5 * jitter[1:, 2]

        S_bad[w, 10:31, 0, 0] = 10.0 * jitter[10:31, 0]
        S_bad[w, 50:151, 2, 2] = 10.0 * jitter[50:151, 2]
        S_bad[w, 1:, 0, 0] += 0.5 * jitter[1:, 0]
        S_bad[w, 1:, 1, 1] += 0.5 * jitter[1:, 1]
        S_bad[w, 1:, 2, 2] += 0.5 * jitter[1:, 2]

    t3_good = _kernel_tier3(S_good, K, 0.15)
    t3_bad = _kernel_tier3(S_bad, K, 0.15)
    holm_m3 = s1.holm_bonferroni([2.0 / 1024.0, 0.03, 0.5])

    # Non-vacuous L- vs L+ readout separation: in-phase AMPA & GABA at 80 Hz -> L+ amplifies (~4x), L- cancels (~0)
    t_ms = np.arange(5000, dtype=np.float64)[:, None] / 1000.0
    ga_1ms = (1.0 / 65.0) * np.cos(2.0 * np.pi * 80.0 * t_ms)
    gg_1ms = (1.0 / 24.75) * np.cos(2.0 * np.pi * 80.0 * t_ms)
    _, Fa_k = rws.dpss_rfft(ga_1ms)
    _, Fg_k = rws.dpss_rfft(gg_1ms)
    p_lm_80 = float((np.abs(65.0 * Fa_k - 24.75 * Fg_k) ** 2).sum())
    p_lp_80 = float((np.abs(65.0 * Fa_k + 24.75 * Fg_k) ** 2).sum())

    # Outcome classifier checks
    dummy_arms = {a: {"tier3_Lminus_s015": {"mean_r_ab_150": 0.75}} for a in ARM_ORDER}
    c_dissoc = [
        {"arm_a": "A2_tau3p0_rm", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.02, "p_holm": 0.8}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 5.0, "p_holm": 0.006}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "W1_tau8_matchA1", "r_gm_150_Lminus_s015": {"mean_diff": 0.01, "p_holm": 0.8}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 3.0, "p_holm": 0.006}},
        {"arm_a": "A1_tau4p5_Q40", "arm_b": "Ref", "r_gm_150_Lminus_s015": {"mean_diff": 0.02, "p_holm": 0.8}, "r_ab_150_Lminus_s015": {"mean_diff": 0.0}, "m_mod_50_80_db": {"mean_diff": 4.0, "p_holm": 0.006}},
    ]
    out_dissoc = classify_stage2_outcome(c_dissoc, dummy_arms, True)["classification"]

    ok = (
        t3_good["r_gm_150"] > t3_bad["r_gm_150"] + 0.5
        and t3_good["r_ab_150"] > t3_bad["r_ab_150"] + 0.5
        and p_lp_80 > 1e4 and p_lm_80 < 1e-12
        and abs(holm_m3[0] - 6.0 / 1024.0) < 1e-12
        and out_dissoc == "CIRCUIT_READOUT_DISSOCIATION"
    )
    return {
        "ok": ok,
        "planted_good_r_gm": t3_good["r_gm_150"],
        "planted_bad_r_gm": t3_bad["r_gm_150"],
        "lplus_80_power": p_lp_80,
        "lminus_80_power": p_lm_80,
        "holm_m3_first": holm_m3[0],
        "dissoc_class": out_dissoc,
    }


def analyze_run(arm: str, seed: int, smooth_p95_s015: float) -> tuple[dict, np.ndarray]:
    tag = f"pve_kin1b_s2_{arm}_s{seed}"
    npz_p = OUT_ROOT / f"{tag}.npz"
    json_p = OUT_ROOT / f"{tag}.json"
    rec = json.loads(json_p.read_text(encoding="utf-8"))
    if rec.get("jaxfne_version") != "0.5.9":
        raise RuntimeError(f"{tag}: jaxfne_version={rec.get('jaxfne_version')} != 0.5.9")
    if not str(rec.get("jaxfne_file", "")).startswith(JAXFNE_SITE):
        raise RuntimeError(f"{tag}: jaxfne_file={rec.get('jaxfne_file')} not under {JAXFNE_SITE}")
    if rec.get("edge_delivery") != "event":
        raise RuntimeError(f"{tag}: edge_delivery={rec.get('edge_delivery')} != event")
    if rec.get("jax_devices") != ["cpu:0"]:
        raise RuntimeError(f"{tag}: jax_devices={rec.get('jax_devices')} != ['cpu:0']")
    if rec.get("git_dirty") is not False:
        raise RuntimeError(f"{tag}: git_dirty={rec.get('git_dirty')} != False")
    if rec.get("triple_drive") is not None:
        raise RuntimeError(f"{tag}: triple_drive={rec.get('triple_drive')} != None")

    with np.load(npz_p) as z:
        counts = z["counts"]
        g_nS = z["g_nS"].astype(np.float64)
        keys = [str(k) for k in z["block_keys"]]

    dt_ms = float(rec["dt_ms"])
    sizes = rec["sizes"]
    rates_2ms = s1.bin_counts_2ms_hz(counts, dt_ms, 2.0)

    # All 9 block firing rates + Tier 1a/1b module E & aggregate spectra
    block_rates_hz: dict[str, float] = {}
    mod_e_rates_2ms = {}
    p_e_raw = {}
    p_all_raw = {}
    m_e_metrics = {}
    for u in MODULES:
        agg_u = np.zeros(rates_2ms.shape[0], dtype=np.float64)
        for p in POPS:
            idx = keys.index(f"{u}_{p}")
            n_p = int(sizes[u][p])
            r_up = rates_2ms[:, idx] / float(n_p)
            block_rates_hz[f"{u}_{p}"] = float(r_up.mean())
            agg_u += rates_2ms[:, idx]
            if p == "E":
                mod_e_rates_2ms[u] = r_up
                m_e_metrics[u] = s1.compute_m_mod_metrics(r_up, n_p)
                _, pxx_e = s1.welch_1_150(rates_2ms[:, idx:idx + 1])
                p_e_raw[u] = pxx_e[:, 0]
        _, pxx_all = s1.welch_1_150(agg_u[:, None])
        p_all_raw[u] = pxx_all[:, 0]

    stable = all(0.1 <= block_rates_hz[f"{u}_E"] <= 100.0 for u in MODULES)
    f_w = m_e_metrics["M"]["freqs_hz"]
    b10_30 = (f_w >= 10.0) & (f_w <= 30.0)
    b50_80 = (f_w >= 50.0) & (f_w <= 80.0)
    b50_150 = (f_w >= 50.0) & (f_w <= 150.0)

    p_agg_mat = np.stack([p_all_raw[u] for u in MODULES], axis=1)
    sl_t1a = _cross_module_norm(p_agg_mat)
    t1a_rel_50_80 = {u: float(sl_t1a[b50_80, i].mean()) for i, u in enumerate(MODULES)}
    t1a_rel_50_150 = {u: float(sl_t1a[b50_150, i].mean()) for i, u in enumerate(MODULES)}

    # Spiking cross-module coherence on 1 ms E rates (DPSS)
    e_raw = np.stack([
        counts[:, keys.index(f"{u}_E")].astype(np.float64) / float(sizes[u]["E"]) * 10000.0
        for u in MODULES
    ], axis=1)
    e_1ms = rws.bin_1ms_post_discard(e_raw, dt_ms, 2.0)
    f_dpss, F_spk = rws.dpss_rfft(e_1ms)
    S_spk_mean = (np.einsum("wkfu,wkfv->wfuv", F_spk, F_spk.conj()) / F_spk.shape[1]).mean(axis=0)

    # Tier 2 (Unit RWS L- and L+) & Tier 3 (Kernel K at sigma=0.15, 0.20)
    ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(MODULES))
    ga_1 = rws.bin_1ms_post_discard(ga, dt_ms, 2.0)
    gg_1 = rws.bin_1ms_post_discard(gg, dt_ms, 2.0)
    _, F_a = rws.dpss_rfft(ga_1)
    _, F_g = rws.dpss_rfft(gg_1)
    F_lm = 65.0 * F_a - 24.75 * F_g
    F_lp = 65.0 * F_a + 24.75 * F_g
    S_lm = np.einsum("wkfu,wkfv->wfuv", F_lm, F_lm.conj()) / F_lm.shape[1]
    S_lp = np.einsum("wkfu,wkfv->wfuv", F_lp, F_lp.conj()) / F_lp.shape[1]
    S_lm_mean = S_lm.mean(axis=0)
    S_lp_mean = S_lp.mean(axis=0)

    p_lm = np.stack([S_lm_mean[1:151, i, i].real for i in range(3)], axis=1)
    p_lp = np.stack([S_lp_mean[1:151, i, i].real for i in range(3)], axis=1)
    sl_lm = _cross_module_norm(p_lm)
    sl_lp = _cross_module_norm(p_lp)
    lm_rel_50_80 = {u: float(sl_lm[b50_80, i].mean()) for i, u in enumerate(MODULES)}
    lm_rel_50_150 = {u: float(sl_lm[b50_150, i].mean()) for i, u in enumerate(MODULES)}
    lp_rel_50_80 = {u: float(sl_lp[b50_80, i].mean()) for i, u in enumerate(MODULES)}
    lp_rel_50_150 = {u: float(sl_lp[b50_150, i].mean()) for i, u in enumerate(MODULES)}

    depth = rec.get("depth_rel_L4") or mf.cs.layout("e2_3unit")[3]
    zu = np.array([depth[u] for u in MODULES])
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * 0.15 ** 2))
    K020 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * 0.20 ** 2))

    t3_lm_015 = _kernel_tier3(S_lm, K015, 0.15)
    t3_lm_020 = _kernel_tier3(S_lm, K020, 0.20)
    t3_lp_015 = _kernel_tier3(S_lp, K015, 0.15)
    t3_lp_020 = _kernel_tier3(S_lp, K020, 0.20)

    # Full e2_scorer joint criteria at canonical L-, sigma=0.15
    crossing = rws.crossing_from_S(f_dpss, S_lm, K015)
    rank = sc.permutation_rank(S_lm_mean, K015)
    ctrl = sc.identical_unit_control(S_lm_mean, K015)
    hv = sc.halves(S_lm, K015)
    motif_pass = bool(
        crossing
        and t3_lm_015["r_ab_150"] >= sc.R_MIN
        and t3_lm_015["r_gm_150"] >= sc.R_MIN
        and rank == 1
        and t3_lm_015["r_proto"] > max(smooth_p95_s015, ctrl)
        and hv["agree"]
    )

    row = {
        "tag": tag,
        "seed": seed,
        "layout": rec["layout"],
        "npz_sha256": s1.sha256_file(npz_p),
        "stable": stable,
        "block_rates_hz": block_rates_hz,
        "tier1_M_E_m_mod_50_80_db": m_e_metrics["M"]["m_mod_50_80_db"],
        "tier1_M_E_m_mod_50_150_db": m_e_metrics["M"]["m_mod_50_150_db"],
        "tier1_M_E_poisson_ratio_50_80": m_e_metrics["M"]["poisson_ratio_50_80_mean"],
        "tier1_M_E_raw_50_80": float(p_e_raw["M"][b50_80].mean()),
        "tier1_M_E_dom_freq_hz": m_e_metrics["M"]["dom_freq_hz"],
        "tier1_D_E_raw_10_30": float(p_e_raw["D"][b10_30].mean()),
        "tier1a_rel_50_80": t1a_rel_50_80,
        "tier1a_rel_50_150": t1a_rel_50_150,
        "tier1a_order_50_80": _tier_ordering(t1a_rel_50_80),
        "tier1a_M_is_max_50_80": t1a_rel_50_80["M"] >= max(t1a_rel_50_80.values()) - 1e-12,
        "tier1_coh_SM_50_80": _coh_band_mean(S_spk_mean, f_dpss, 0, 1, 50.0, 80.0),
        "tier1_coh_MD_50_80": _coh_band_mean(S_spk_mean, f_dpss, 1, 2, 50.0, 80.0),
        "tier1_coh_MD_10_30": _coh_band_mean(S_spk_mean, f_dpss, 1, 2, 10.0, 30.0),
        "tier2_Lminus_rel_50_80": lm_rel_50_80,
        "tier2_Lminus_rel_50_150": lm_rel_50_150,
        "tier2_Lminus_order_50_80": _tier_ordering(lm_rel_50_80),
        "tier2_Lplus_rel_50_80": lp_rel_50_80,
        "tier2_Lplus_rel_50_150": lp_rel_50_150,
        "tier2_Lplus_order_50_80": _tier_ordering(lp_rel_50_80),
        "tier2_Lminus_coh_SM_50_80": _coh_band_mean(S_lm_mean, f_dpss, 0, 1, 50.0, 80.0),
        "tier2_Lminus_coh_MD_50_80": _coh_band_mean(S_lm_mean, f_dpss, 1, 2, 50.0, 80.0),
        "tier3_Lminus_s015": {k: v for k, v in t3_lm_015.items() if k != "R"} | {
            "crossing_2se": crossing, "perm_rank": rank, "identical_control": ctrl,
            "smooth_p95": smooth_p95_s015, "halves_agree": hv["agree"], "motif_pass": motif_pass,
        },
        "tier3_Lminus_s020": {k: v for k, v in t3_lm_020.items() if k != "R"},
        "tier3_Lplus_s015": {k: v for k, v in t3_lp_015.items() if k != "R"},
        "tier3_Lplus_s020": {k: v for k, v in t3_lp_020.items() if k != "R"},
    }
    return row, t3_lm_015["R"]


def main() -> int:
    k1 = k1_synthetic_check()
    if not k1["ok"]:
        raise RuntimeError(f"K1 failed: {k1}")

    cal = json.loads(CALIB_PATH.read_text(encoding="utf-8"))
    depth = mf.cs.layout("e2_3unit")[3]
    zu = np.array([depth[u] for u in MODULES])
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * 0.15 ** 2))
    smooth_p95_s015, _ = sc.smooth_null(K015, n_draw=1000, seed=0, grid_size=1)

    arms_out: dict[str, dict] = {}
    all_stable = True
    for arm in ARM_ORDER:
        runs = []
        R_list = []
        for s in SEEDS:
            r, R = analyze_run(arm, s, smooth_p95_s015)
            runs.append(r)
            R_list.append(R)
            if not r["stable"]:
                all_stable = False

        def _t3_agg(key: str) -> dict:
            return {
                "mean_r_proto": float(np.mean([r[key]["r_proto"] for r in runs])),
                "mean_r_ab_150": float(np.mean([r[key]["r_ab_150"] for r in runs])),
                "mean_r_gm_150": float(np.mean([r[key]["r_gm_150"] for r in runs])),
                "mean_r_ab_80": float(np.mean([r[key]["r_ab_80"] for r in runs])),
                "mean_r_gm_80": float(np.mean([r[key]["r_gm_80"] for r in runs])),
                "mean_mid_gamma_150": float(np.mean([r[key]["mid_gamma_150"] for r in runs])),
                "mean_mid_gamma_80": float(np.mean([r[key]["mid_gamma_80"] for r in runs])),
            }

        wpe = float(cal["arms"][arm]["wpeM"])
        tau_pve = 3.0 if arm == "A2_tau3p0_rm" else (4.5 if arm == "A1_tau4p5_Q40" else 8.0)
        q_pve = 40.0 * wpe
        arms_out[arm] = {
            "wpeM": wpe,
            "tau_pve_ms": tau_pve,
            "Q_pve_nS_ms": q_pve,
            "mean_block_rates_hz": {
                f"{u}_{p}": float(np.mean([r["block_rates_hz"][f"{u}_{p}"] for r in runs]))
                for u in MODULES for p in POPS
            },
            "mean_tier1_M_E_m_mod_50_80_db": float(np.mean([r["tier1_M_E_m_mod_50_80_db"] for r in runs])),
            "mean_tier1_M_E_m_mod_50_150_db": float(np.mean([r["tier1_M_E_m_mod_50_150_db"] for r in runs])),
            "mean_tier1_M_E_raw_50_80": float(np.mean([r["tier1_M_E_raw_50_80"] for r in runs])),
            "mean_tier1_D_E_raw_10_30": float(np.mean([r["tier1_D_E_raw_10_30"] for r in runs])),
            "tier1a_M_rel_50_80_mean": float(np.mean([r["tier1a_rel_50_80"]["M"] for r in runs])),
            "tier1a_M_is_max_count": sum(1 for r in runs if r["tier1a_M_is_max_50_80"]),
            "tier2_Lminus_M_rel_50_80_mean": float(np.mean([r["tier2_Lminus_rel_50_80"]["M"] for r in runs])),
            "tier2_Lplus_M_rel_50_80_mean": float(np.mean([r["tier2_Lplus_rel_50_80"]["M"] for r in runs])),
            "mean_coh_SM_50_80_spk": float(np.mean([r["tier1_coh_SM_50_80"] for r in runs])),
            "mean_coh_MD_50_80_spk": float(np.mean([r["tier1_coh_MD_50_80"] for r in runs])),
            "mean_coh_MD_10_30_spk": float(np.mean([r["tier1_coh_MD_10_30"] for r in runs])),
            "tier3_Lminus_s015": _t3_agg("tier3_Lminus_s015") | {
                "motif_pass_count": sum(1 for r in runs if r["tier3_Lminus_s015"]["motif_pass"]),
                "crossing_count": sum(1 for r in runs if r["tier3_Lminus_s015"]["crossing_2se"]),
                "perm_rank1_count": sum(1 for r in runs if r["tier3_Lminus_s015"]["perm_rank"] == 1),
            },
            "tier3_Lminus_s020": _t3_agg("tier3_Lminus_s020"),
            "tier3_Lplus_s015": _t3_agg("tier3_Lplus_s015"),
            "tier3_Lplus_s020": _t3_agg("tier3_Lplus_s020"),
            "mean_R_Lminus_s015": np.mean(R_list, axis=0).tolist(),
            "runs": runs,
        }

    # Build m=3 contrasts across all key metrics
    contrasts = []
    metric_specs = (
        ("m_mod_50_80_db", lambda r: r["tier1_M_E_m_mod_50_80_db"]),
        ("r_gm_150_Lminus_s015", lambda r: r["tier3_Lminus_s015"]["r_gm_150"]),
        ("r_gm_80_Lminus_s015", lambda r: r["tier3_Lminus_s015"]["r_gm_80"]),
        ("r_ab_150_Lminus_s015", lambda r: r["tier3_Lminus_s015"]["r_ab_150"]),
        ("mid_gamma_150_Lminus_s015", lambda r: r["tier3_Lminus_s015"]["mid_gamma_150"]),
        ("r_proto_Lminus_s015", lambda r: r["tier3_Lminus_s015"]["r_proto"]),
    )
    for arm_a, arm_b, label in PRIMARY_CONTRASTS:
        c_entry = {"arm_a": arm_a, "arm_b": arm_b, "label": label}
        for mkey, getter in metric_specs:
            va = np.array([getter(r) for r in arms_out[arm_a]["runs"]], dtype=np.float64)
            vb = np.array([getter(r) for r in arms_out[arm_b]["runs"]], dtype=np.float64)
            c_entry[mkey] = _stat_block(va, vb)
        contrasts.append(c_entry)

    for mkey, _ in metric_specs:
        ps = [c[mkey]["p_exact"] for c in contrasts]
        for c, ph in zip(contrasts, s1.holm_bonferroni(ps)):
            c[mkey]["p_holm"] = ph

    outcome = classify_stage2_outcome(contrasts, arms_out, all_stable)
    summary = {
        "schema": "jomission.pve_kin_1b.stage2.v1",
        "seal": "docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE2.md",
        "n_seeds": len(SEEDS),
        "seeds": list(SEEDS),
        "k1": k1,
        "provenance": {
            "jaxfne_version": "0.5.9",
            "jaxfne_site": JAXFNE_SITE,
            "edge_delivery": "event",
            "device": "cpu:0",
            "n_runs_verified": len(ARM_ORDER) * len(SEEDS),
        },
        "visualization": {
            "V0": "results/viz/pve_kin_1b_stage2/jaxfne_network_hspice.png",
            "V1": "results/viz/pve_kin_1b_stage2/raster_initial_1000ms.png",
            "V2": "results/viz/pve_kin_1b_stage2/raster_final.png",
            "V3": "results/viz/pve_kin_1b_stage2/atlas/index.html",
        },
        "pilot_calibration": cal,
        "smooth_p95_s015": float(smooth_p95_s015),
        "arms": arms_out,
        "contrasts": contrasts,
        "outcome": outcome,
    }
    s1.assert_all_finite(summary)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=1, allow_nan=False) + "\n", encoding="utf-8")

    lines = [
        "# Receipt: `PVE-KIN-1b` Stage 2 — Coupled 3-Unit Column `S-M-D` & Readout Discrimination (2026-12-05)",
        "",
        "- **Seal:** `docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE2.md` (Stage 1 preserved separately at `60d0d2a`)",
        f"- **Stage 2 Outcome:** **`{outcome['classification']}`** — {outcome['reason']}",
        f"- **Provenance:** `jaxfne 0.5.9` (`351f6048`, `{JAXFNE_SITE}`), `cpu:0`, `edge_delivery=event`, `40/40` runs verified (`git_dirty=False`, `triple_drive=None`, all finite, `all_stable={all_stable}`).",
        f"- **K1 Synthetic Check:** PASS (`planted_good_r_gm={k1['planted_good_r_gm']:.3f}`, `planted_bad_r_gm={k1['planted_bad_r_gm']:.3f}`, `holm_m3_first={k1['holm_m3_first']:.6f}`).",
        "- **Visualization Contract (`V0–V3`):**",
        "  - `V0`: `results/viz/pve_kin_1b_stage2/jaxfne_network_hspice.png`",
        "  - `V1`: `results/viz/pve_kin_1b_stage2/raster_initial_1000ms.png`",
        "  - `V2`: `results/viz/pve_kin_1b_stage2/raster_final.png`",
        "  - `V3`: `results/viz/pve_kin_1b_stage2/atlas/index.html` (`results/viz/pve_kin_1b_stage2/atlas/stage2_slm_and_tiers.png`)",
        "",
        "## 1. Pilot Calibration (`s901, s902`) & Held-Out `s11..s20` 9-Block Firing Rates (Hz)",
        "",
        "| Arm | `wpeM` | $Q$ (nS·ms) | `S` (`E`/`PV`/`SOM`) | `M` (`E`/`PV`/`SOM`) | `D` (`E`/`PV`/`SOM`) |",
        "|---|---|---|---|---|---|",
    ]
    for arm in ARM_ORDER:
        a = arms_out[arm]
        br = a["mean_block_rates_hz"]
        lines.append(
            f"| `{arm}` | `{a['wpeM']}` | `{a['Q_pve_nS_ms']:.2f}` | "
            f"`{br['S_E']:.2f}/{br['S_PV']:.1f}/{br['S_SOM']:.1f}` | "
            f"`{br['M_E']:.3f}/{br['M_PV']:.1f}/{br['M_SOM']:.1f}` | "
            f"`{br['D_E']:.2f}/{br['D_PV']:.1f}/{br['D_SOM']:.1f}` |"
        )

    lines += [
        "",
        "## 2. Multi-Tier Readouts: Absolute/Normalized Spiking vs. RWS ($L_-/L_+$) vs. Kernel-$K$ ($\\sigma = 0.15, 0.20$)",
        "",
        "| Arm | Tier 1 `M_E` $M_{\\text{mod}}$ (50–80 dB) / $P_{\\text{raw}}$ | Tier 1a `M` rel / `M=max` | Tier 2 $L_-$ / $L_+$ `M` rel | Tier 3 $L_-$ ($\\sigma=0.15$) $r_{gm}$ / $r_{ab}$ / `mid_gm` / `pass` | Tier 3 $L_+$ ($\\sigma=0.15$) $r_{gm}$ |",
        "|---|---|---|---|---|---|",
    ]
    for arm in ARM_ORDER:
        a = arms_out[arm]
        t3m = a["tier3_Lminus_s015"]
        t3p = a["tier3_Lplus_s015"]
        lines.append(
            f"| `{arm}` | `{a['mean_tier1_M_E_m_mod_50_80_db']:+.2f}` / `{a['mean_tier1_M_E_raw_50_80']:.2f}` | "
            f"`{a['tier1a_M_rel_50_80_mean']:.3f}` / `{a['tier1a_M_is_max_count']}/10` | "
            f"`{a['tier2_Lminus_M_rel_50_80_mean']:.3f}` / `{a['tier2_Lplus_M_rel_50_80_mean']:.3f}` | "
            f"`{t3m['mean_r_gm_150']:.3f}` / `{t3m['mean_r_ab_150']:.3f}` / `{t3m['mean_mid_gamma_150']:.3f}` / `{t3m['motif_pass_count']}/10` | "
            f"`{t3p['mean_r_gm_150']:.3f}` |"
        )

    lines += [
        "",
        "## 3. Primary Contrasts ($m = 3$ Exact Sign-Flip & Holm–Bonferroni)",
        "",
        "| Contrast | Tier 1 $\\Delta M_{\\text{mod}}(50\\text{--}80)$ ($p_H$) | Tier 3 $\\Delta r_{gm}$ 50–150 ($p_H$) | Tier 3 $\\Delta r_{gm}$ 50–80 ($p_H$) | Tier 3 $\\Delta r_{ab}$ ($p_H$) | Tier 3 $\\Delta\\text{mid\\_gm}$ ($p_H$) |",
        "|---|---|---|---|---|---|",
    ]
    for c in contrasts:
        lines.append(
            f"| `{c['label']}` | "
            f"`{c['m_mod_50_80_db']['mean_diff']:+.3f}` (`{c['m_mod_50_80_db']['p_holm']:.4f}`) | "
            f"`{c['r_gm_150_Lminus_s015']['mean_diff']:+.4f}` (`{c['r_gm_150_Lminus_s015']['p_holm']:.4f}`) | "
            f"`{c['r_gm_80_Lminus_s015']['mean_diff']:+.4f}` (`{c['r_gm_80_Lminus_s015']['p_holm']:.4f}`) | "
            f"`{c['r_ab_150_Lminus_s015']['mean_diff']:+.4f}` (`{c['r_ab_150_Lminus_s015']['p_holm']:.4f}`) | "
            f"`{c['mid_gamma_150_Lminus_s015']['mean_diff']:+.4f}` (`{c['mid_gamma_150_Lminus_s015']['p_holm']:.4f}`) |"
        )

    lines += [
        "",
        "## 4. Cross-Module Coherence & RWS/Kernel Sensitivity ($\\sigma = 0.15$ vs $0.20$)",
        "",
        "| Arm | Spk Coh (50–80) `S-M` / `M-D` | Spk Coh (10–30) `M-D` | `D_E` 10–30 $P_{\\text{raw}}$ | $L_-$ ($\\sigma=0.20$) $r_{gm}$ | $L_+$ ($\\sigma=0.20$) $r_{gm}$ |",
        "|---|---|---|---|---|---|",
    ]
    for arm in ARM_ORDER:
        a = arms_out[arm]
        lines.append(
            f"| `{arm}` | `{a['mean_coh_SM_50_80_spk']:.3f}` / `{a['mean_coh_MD_50_80_spk']:.3f}` | "
            f"`{a['mean_coh_MD_10_30_spk']:.3f}` | `{a['mean_tier1_D_E_raw_10_30']:.2f}` | "
            f"`{a['tier3_Lminus_s020']['mean_r_gm_150']:.3f}` | `{a['tier3_Lplus_s020']['mean_r_gm_150']:.3f}` |"
        )

    RECEIPT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PVE_KIN_1B_STAGE2_ANALYZED: outcome={outcome['classification']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
