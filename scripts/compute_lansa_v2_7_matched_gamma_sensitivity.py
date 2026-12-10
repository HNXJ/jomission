#!/usr/bin/env python3
"""Compute strictly matched-convention gamma-band sensitivity (40-100 vs 50-150 Hz) for LANSA v2.7.

Zero new spiking simulations. Reuses exact retained 0.1 ms archives, 2.0 s discard,
DPSS multitaper (rws.dpss_rfft), grouped conductances (ra.extract_grouped_conductances),
exact referencing within each comparison, and per-seed correlation averaging.
Enforces < 1e-12 parity against sealed forward_lfp_route_a and node0c_factorial summaries.
Writes results/anatomy/lansa_v2_7_matched_gamma_sensitivity.json.
"""
from __future__ import annotations

import gc
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
if str(JAXFNE_REPO) not in sys.path:
    sys.path.insert(0, str(JAXFNE_REPO))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_node0_replay as n0r  # noqa: E402
import lansa_node0c_factorial as n0c  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402

OUT_JSON = ROOT / "results" / "anatomy" / "lansa_v2_7_matched_gamma_sensitivity.json"

FREQS = sc.F.astype(np.float64)
B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM_40_100 = (FREQS >= 40.0) & (FREQS <= 100.0)
B_GM_50_150 = (FREQS >= 50.0) & (FREQS <= 150.0)
MID_SEL = (mf.CHANNELS >= -0.2) & (mf.CHANNELS <= 0.0)
TGT_AB = sc.PROTO[:, B_AB].mean(axis=1)
TGT_GM_40_100 = sc.PROTO[:, B_GM_40_100].mean(axis=1)
TGT_GM_50_150 = sc.PROTO[:, B_GM_50_150].mean(axis=1)

BANDS_40_100 = ((10.0, 30.0), (40.0, 100.0))
BANDS_50_150 = ((10.0, 30.0), (50.0, 150.0))


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - np.mean(a)
    bc = b - np.mean(b)
    den = float(np.sqrt(np.dot(ac, ac) * np.dot(bc, bc)))
    return 0.0 if den == 0.0 else float(np.dot(ac, bc) / den)


def _score_grid_dual_gamma(
    S_mean: np.ndarray, K_batch: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Score K_batch [N, 21, F, 9] against S_mean [F, 9, 9] for both gamma windows."""
    P = np.einsum("ncfi,fij,ncfj->ncf", K_batch, S_mean, K_batch.conj()).real
    R = P / np.maximum(P.max(axis=1, keepdims=True), 1e-30)
    prof_ab = R[:, :, B_AB].mean(axis=2)
    prof_gm_40 = R[:, :, B_GM_40_100].mean(axis=2)
    prof_gm_50 = R[:, :, B_GM_50_150].mean(axis=2)

    def _pbatch(X: np.ndarray, y: np.ndarray) -> np.ndarray:
        xc = X - X.mean(axis=1, keepdims=True)
        yc = y - y.mean()
        den = np.sqrt((xc ** 2).sum(axis=1) * float((yc ** 2).sum()))
        return np.where(den > 0.0, (xc * yc[None, :]).sum(axis=1) / np.maximum(den, 1e-30), 0.0)

    r_ab = _pbatch(prof_ab, TGT_AB)
    r_gm_40 = _pbatch(prof_gm_40, TGT_GM_40_100)
    r_gm_50 = _pbatch(prof_gm_50, TGT_GM_50_150)
    mid_40 = R[:, MID_SEL, :][:, :, B_GM_40_100].mean(axis=(1, 2))
    mid_50 = R[:, MID_SEL, :][:, :, B_GM_50_150].mean(axis=(1, 2))
    return r_ab, r_gm_40, r_gm_50, mid_40, mid_50


def _evaluate_band_falsifier(
    prim_groups: dict[str, dict[str, np.ndarray]],
    o38s_groups: dict[str, dict[str, np.ndarray]],
    gm_key: str,
    mid_key: str,
) -> dict:
    """Evaluate band-only and band+ordering criteria on 324 dendritic & 108 somatic configs."""
    s2_ref_ab = prim_groups["Stage2:Ref"]["r_ab"]
    s2_ref_gm = prim_groups["Stage2:Ref"][gm_key]
    s2_ref_mid = prim_groups["Stage2:Ref"][mid_key]
    s2_a1_ab = prim_groups["Stage2:A1_tau4p5_Q40"]["r_ab"]
    s2_a2_mid = prim_groups["Stage2:A2_tau3p0_rm"][mid_key]

    t_ref_gm = prim_groups["T8B:ref"][gm_key]
    t_dflat_gm = prim_groups["T8B:dflat"][gm_key]
    t_drev_gm = prim_groups["T8B:drev"][gm_key]
    t_ref_ab = prim_groups["T8B:ref"]["r_ab"]
    t_rflat_ab = prim_groups["T8B:rflat"]["r_ab"]
    t_rrev_ab = prim_groups["T8B:rrev"]["r_ab"]

    o_pc_ab = o38s_groups["pc_ref"]["r_ab"]
    o_pc_gm = o38s_groups["pc_ref"][gm_key]
    o_others_ab = np.stack([o38s_groups[a]["r_ab"] for a in n0r.O38S_ARMS if a != "pc_ref"], axis=0)
    o_others_gm = np.stack([o38s_groups[a][gm_key] for a in n0r.O38S_ARMS if a != "pc_ref"], axis=0)

    pass_ab_060 = s2_ref_ab >= 0.60
    pass_gm_060 = s2_ref_gm >= 0.60
    pass_inv1 = s2_ref_ab > s2_a1_ab
    pass_inv2 = (t_ref_gm > t_dflat_gm) & (t_ref_gm > t_drev_gm)
    pass_inv3 = (t_ref_ab > t_rflat_ab) & (t_ref_ab > t_rrev_ab)
    pass_a2 = s2_a2_mid > s2_ref_mid
    pass_o38s_ab = np.all(o_pc_ab[None, ...] > o_others_ab, axis=0)
    pass_o38s_gm = np.all(o_pc_gm[None, ...] > o_others_gm, axis=0)
    pass_ord = pass_inv1 & pass_inv2 & pass_inv3 & pass_a2 & pass_o38s_ab & pass_o38s_gm

    adm_mask = np.ones(s2_ref_ab.shape, dtype=bool)
    adm_mask[n0c.T_LEVELS.index("somatic"), :, :, :, :] = False
    som_mask = ~adm_mask

    band_only = adm_mask & pass_ab_060 & pass_gm_060
    band_and_ord = band_only & pass_ord

    best_idx = (0, 0, 0, 2, 2)  # (distal_apical, 8.0, 75.0, L5E_oi15rpy4, ref_pia_0um)
    return {
        "n_admissible_dendritic": int(np.sum(adm_mask)),
        "n_pass_ab_060": int(np.sum(adm_mask & pass_ab_060)),
        "n_pass_band_only": int(np.sum(band_only)),
        "n_pass_band_only_unipolar_or_gt200": int(np.sum(band_only[:, :, :, :, :2])),
        "n_pass_band_only_pia0": int(np.sum(band_only[:, :, :, :, 2])),
        "n_pass_band_and_ord": int(np.sum(band_and_ord)),
        "n_somatic_band_only": int(np.sum(som_mask & pass_ab_060 & pass_gm_060)),
        "median_r_gm_324": float(np.median(s2_ref_gm[adm_mask])),
        "max_r_gm_324": float(np.max(s2_ref_gm[adm_mask])),
        "counterexample_cell": {
            "levels": [
                n0c.T_LEVELS[best_idx[0]],
                n0c.K_LEVELS[best_idx[1]],
                n0c.G_LEVELS[best_idx[2]],
                n0c.M_LEVELS[best_idx[3]],
                n0c.R_LEVELS[best_idx[4]],
            ],
            "r_ab": float(s2_ref_ab[best_idx]),
            "r_gm": float(s2_ref_gm[best_idx]),
            "s2_ref_mid": float(s2_ref_mid[best_idx]),
            "s2_a2_mid": float(s2_a2_mid[best_idx]),
            "ordering_checks": {
                "pass_inv1_ab_gt_a1": bool(pass_inv1[best_idx]),
                "pass_inv2_t8b_gm_gt_dflat_drev": bool(pass_inv2[best_idx]),
                "pass_inv3_t8b_ab_gt_rflat_rrev": bool(pass_inv3[best_idx]),
                "pass_a2_mid_gt_ref": bool(pass_a2[best_idx]),
                "pass_o38s_ab": bool(pass_o38s_ab[best_idx]),
                "pass_o38s_gm": bool(pass_o38s_gm[best_idx]),
                "pass_ord_all6": bool(pass_ord[best_idx]),
            },
        },
    }


def main() -> None:
    t0 = time.perf_counter()

    sealed_ra = json.loads((ROOT / "results/lansa_nulls/forward_lfp_route_a/summary.json").read_text(encoding="utf-8"))
    sealed_n0c = json.loads((ROOT / "results/lansa_nulls/node0c_factorial/summary.json").read_text(encoding="utf-8"))
    v26_hann = json.loads((ROOT / "results/anatomy/lansa_v2_6_gamma_band_sensitivity.json").read_text(encoding="utf-8"))

    k_dict, _ = n0c.build_node0c_kernels()
    K_prim_flat = k_dict["primary_grid"].reshape(-1, 21, FREQS.size, 9)

    # Route A & RWS kernels for Stage2:Ref n=10
    K_ra = ra.build_transfer_kernel(sc.F)
    zu = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.15 ** 2))

    # Counterexample cell flat index in primary_grid (4, 3, 3, 4, 3)
    ce_idx = np.ravel_multi_index((0, 0, 0, 2, 2), (4, 3, 3, 4, 3))
    K_ce = K_prim_flat[ce_idx]  # [21, 150, 9]

    prim_inv, pinned_shas = n0r.load_primary_archive_inventory()
    o38s_inv, _ = n0r.load_o38s_inventory()

    # Keep only groups needed for Route A (Stage2:Ref) and node0c falsifier evaluation
    needed_prim_groups = {
        "Stage2:Ref",
        "Stage2:A1_tau4p5_Q40",
        "Stage2:A2_tau3p0_rm",
        "T8B:ref",
        "T8B:dflat",
        "T8B:drev",
        "T8B:rflat",
        "T8B:rrev",
    }

    rws_s2_ab: list[float] = []
    rws_s2_gm40: list[float] = []
    rws_s2_gm50: list[float] = []
    ra_s2_ab: list[float] = []
    ra_s2_gm40: list[float] = []
    ra_s2_gm50: list[float] = []

    ce_maps_ref: list[np.ndarray] = []
    ce_maps_a2: list[np.ndarray] = []

    prim_acc: dict[str, dict[str, list[np.ndarray]]] = {}
    for cohort, arm, _seed, npz_p, json_p in prim_inv:
        gk = f"{cohort}:{arm}"
        if gk not in needed_prim_groups:
            continue
        tag = npz_p.stem
        if s1.sha256_file(npz_p) != pinned_shas[tag]:
            raise RuntimeError(f"SHA mismatch on {npz_p.name}")
        rec = json.loads(json_p.read_text(encoding="utf-8"))
        dt_ms = float(rec["dt_ms"])
        with np.load(npz_p) as zf:
            g_nS = np.asarray(zf["g_nS"], dtype=np.float64)

        g_9, rev_9 = ra.extract_grouped_conductances(g_nS, rec)
        g_1ms = rws.bin_1ms_post_discard(g_9, dt_ms, 2.0)
        _, F_g = rws.dpss_rfft(g_1ms)
        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_65 = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()) / float(I_65.shape[1])
        S_mean = S_65.mean(axis=0)

        r_ab, r_gm40, r_gm50, mid40, mid50 = _score_grid_dual_gamma(S_mean, K_prim_flat)
        grp = prim_acc.setdefault(gk, {"r_ab": [], "r_gm40": [], "r_gm50": [], "mid40": [], "mid50": []})
        grp["r_ab"].append(r_ab.reshape(4, 3, 3, 4, 3))
        grp["r_gm40"].append(r_gm40.reshape(4, 3, 3, 4, 3))
        grp["r_gm50"].append(r_gm50.reshape(4, 3, 3, 4, 3))
        grp["mid40"].append(mid40.reshape(4, 3, 3, 4, 3))
        grp["mid50"].append(mid50.reshape(4, 3, 3, 4, 3))

        if gk in ("Stage2:Ref", "Stage2:A2_tau3p0_rm"):
            P_ce = np.einsum("cfi,fij,cfj->cf", K_ce, S_mean, K_ce.conj()).real
            R_ce = P_ce / np.maximum(P_ce.max(axis=0, keepdims=True), 1e-30)
            if gk == "Stage2:Ref":
                ce_maps_ref.append(R_ce)
            else:
                ce_maps_a2.append(R_ce)

        if gk == "Stage2:Ref":
            # Exact Route A canonical forward LFP
            fd = ra.forward_power_decomp(S_65, K_ra)
            R_ra = fd["P_full"] / np.maximum(fd["P_full"].max(axis=0, keepdims=True), 1e-30)
            ab40, gm40 = sc.band_r(R_ra, BANDS_40_100)
            ab50, gm50 = sc.band_r(R_ra, BANDS_50_150)
            ra_s2_ab.append(float(ab50))
            ra_s2_gm40.append(float(gm40))
            ra_s2_gm50.append(float(gm50))

            # Exact RWS Lminus_s015
            ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(ra.MODULES))
            _, Fa = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
            _, Fg = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
            F_lm = 65.0 * Fa - 24.75 * Fg
            S_lm = np.einsum("wkfu,wkfv->wfuv", F_lm, F_lm.conj()).mean(axis=0) / float(F_lm.shape[1])
            R_lm = sc.rp_map(S_lm, K015)
            lm_ab40, lm_gm40 = sc.band_r(R_lm, BANDS_40_100)
            lm_ab50, lm_gm50 = sc.band_r(R_lm, BANDS_50_150)
            rws_s2_ab.append(float(lm_ab50))
            rws_s2_gm40.append(float(lm_gm40))
            rws_s2_gm50.append(float(lm_gm50))
            del ga, gg, Fa, Fg, F_lm, S_lm

        del g_nS, g_9, g_1ms, F_g, I_65, S_65, S_mean
        gc.collect()

    o38s_acc: dict[str, dict[str, list[np.ndarray]]] = {}
    for arm, _seed, npz_p, json_p, sha_exp in o38s_inv:
        if s1.sha256_file(npz_p) != sha_exp:
            raise RuntimeError(f"SHA mismatch on {npz_p.name}")
        rec = json.loads(json_p.read_text(encoding="utf-8"))
        dt_ms = float(rec["dt_ms"])
        with np.load(npz_p) as zf:
            g_nS = np.asarray(zf["g_nS"], dtype=np.float64)
        g_9, rev_9 = ra.extract_grouped_conductances(g_nS, rec)
        g_1ms = rws.bin_1ms_post_discard(g_9, dt_ms, 2.0)
        _, F_g = rws.dpss_rfft(g_1ms)
        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_65 = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()) / float(I_65.shape[1])
        S_mean = S_65.mean(axis=0)

        r_ab, r_gm40, r_gm50, mid40, mid50 = _score_grid_dual_gamma(S_mean, K_prim_flat)
        grp = o38s_acc.setdefault(arm, {"r_ab": [], "r_gm40": [], "r_gm50": [], "mid40": [], "mid50": []})
        grp["r_ab"].append(r_ab.reshape(4, 3, 3, 4, 3))
        grp["r_gm40"].append(r_gm40.reshape(4, 3, 3, 4, 3))
        grp["r_gm50"].append(r_gm50.reshape(4, 3, 3, 4, 3))
        grp["mid40"].append(mid40.reshape(4, 3, 3, 4, 3))
        grp["mid50"].append(mid50.reshape(4, 3, 3, 4, 3))
        del g_nS, g_9, g_1ms, F_g, I_65, S_65, S_mean
        gc.collect()

    prim_groups = {gk: {k: np.mean(np.stack(v, axis=0), axis=0) for k, v in grp.items()} for gk, grp in prim_acc.items()}
    o38s_groups = {arm: {k: np.mean(np.stack(v, axis=0), axis=0) for k, v in grp.items()} for arm, grp in o38s_acc.items()}

    # Hard < 1e-12 parity assertions against sealed baselines
    sealed_s2_rws = sealed_ra["groups"]["Stage2:Ref"]["rws"]["Lminus_s015"]
    sealed_s2_ra = sealed_ra["groups"]["Stage2:Ref"]["configs"]["canonical"]
    err_rws_ab = abs(float(np.mean(rws_s2_ab)) - sealed_s2_rws["mean_r_ab"])
    err_rws_gm = abs(float(np.mean(rws_s2_gm50)) - sealed_s2_rws["mean_r_gm"])
    err_ra_ab = abs(float(np.mean(ra_s2_ab)) - sealed_s2_ra["mean_r_ab"])
    err_ra_gm = abs(float(np.mean(ra_s2_gm50)) - sealed_s2_ra["mean_r_gm"])
    err_n0c_ab = float(np.max(np.abs(prim_groups["Stage2:Ref"]["r_ab"] - np.asarray(sealed_n0c["primary_groups"]["Stage2:Ref"]["r_ab_mean_5d"]))))
    err_n0c_gm = float(np.max(np.abs(prim_groups["Stage2:Ref"]["r_gm50"] - np.asarray(sealed_n0c["primary_groups"]["Stage2:Ref"]["r_gm_mean_5d"]))))
    parity_max_err = max(err_rws_ab, err_rws_gm, err_ra_ab, err_ra_gm, err_n0c_ab, err_n0c_gm)
    if parity_max_err >= 1e-12:
        raise RuntimeError(f"Parity check failed: max_err={parity_max_err:.3e}")

    f40 = _evaluate_band_falsifier(prim_groups, o38s_groups, "r_gm40", "mid40")
    f50 = _evaluate_band_falsifier(prim_groups, o38s_groups, "r_gm50", "mid50")

    def _mk_canon_row(ref_idx: int) -> dict:
        rab = float(prim_groups["Stage2:Ref"]["r_ab"][0, 1, 1, 0, ref_idx])
        g40 = float(prim_groups["Stage2:Ref"]["r_gm40"][0, 1, 1, 0, ref_idx])
        g50 = float(prim_groups["Stage2:Ref"]["r_gm50"][0, 1, 1, 0, ref_idx])
        return {
            "r_ab_40_100": rab,
            "r_ab_50_150": rab,
            "r_gm_40_100": g40,
            "r_gm_50_150": g50,
            "diff_gm_50_minus_40": g50 - g40,
        }

    ce_map_ref_mean = np.mean(np.stack(ce_maps_ref, axis=0), axis=0)
    ce_map_a2_mean = np.mean(np.stack(ce_maps_a2, axis=0), axis=0)

    out = {
        "schema": "jomission.lansa_v2_7.matched_gamma_sensitivity.v1",
        "convention": {
            "cohort": "Stage2:Ref (n=10) + full node0c primary & O38s cohorts",
            "transient_discard_s": 2.0,
            "spectral_estimator": "DPSS multitaper (rws.dpss_rfft)",
            "aggregation": "Mean of per-seed correlations",
            "referencing": "Identical within each row",
            "zero_new_simulations": True,
        },
        "parity_checks": {
            "err_rws_ab": err_rws_ab,
            "err_rws_gm": err_rws_gm,
            "err_ra_ab": err_ra_ab,
            "err_ra_gm": err_ra_gm,
            "err_n0c_ab_5d": err_n0c_ab,
            "err_n0c_gm_5d": err_n0c_gm,
            "parity_max_err": parity_max_err,
        },
        "empirical_lfp_proto": v26_hann["empirical_lfp_proto"],
        "models_matched_dpss_2s_per_seed": {
            "synaptic_proxy_Lminus_s015": {
                "r_ab_40_100": float(np.mean(rws_s2_ab)),
                "r_ab_50_150": float(np.mean(rws_s2_ab)),
                "r_gm_40_100": float(np.mean(rws_s2_gm40)),
                "r_gm_50_150": float(np.mean(rws_s2_gm50)),
                "diff_gm_50_minus_40": float(np.mean(rws_s2_gm50) - np.mean(rws_s2_gm40)),
            },
            "direct_forward_lfp_canonical": {
                "r_ab_40_100": float(np.mean(ra_s2_ab)),
                "r_ab_50_150": float(np.mean(ra_s2_ab)),
                "r_gm_40_100": float(np.mean(ra_s2_gm40)),
                "r_gm_50_150": float(np.mean(ra_s2_gm50)),
                "diff_gm_50_minus_40": float(np.mean(ra_s2_gm50) - np.mean(ra_s2_gm40)),
            },
            "multi_kernel_canon_unipolar_inf": _mk_canon_row(0),
            "multi_kernel_canon_guide_tube_200um": _mk_canon_row(1),
            "multi_kernel_canon_pia_0um": _mk_canon_row(2),
        },
        "factorial_324_dendritic_matched": {
            "40_100_Hz": f40,
            "50_150_Hz": f50,
        },
        "counterexample_pia_band_matching": {
            "levels": f50["counterexample_cell"]["levels"],
            "depths_mm": mf.CHANNELS.tolist(),
            "freqs_hz": FREQS.tolist(),
            "ref_mean_norm_map_21x150": ce_map_ref_mean.tolist(),
            "a2_mean_norm_map_21x150": ce_map_a2_mean.tolist(),
            "ref_prof_ab": ce_map_ref_mean[:, B_AB].mean(axis=1).tolist(),
            "ref_prof_gm40": ce_map_ref_mean[:, B_GM_40_100].mean(axis=1).tolist(),
            "ref_prof_gm50": ce_map_ref_mean[:, B_GM_50_150].mean(axis=1).tolist(),
            "ref_prof_mid50": ce_map_ref_mean[:, B_GM_50_150].mean(axis=1).tolist(),
            "a2_prof_gm50": ce_map_a2_mean[:, B_GM_50_150].mean(axis=1).tolist(),
        },
        "estimator_sensitivity_3seed_hann": {
            "source_json": "results/anatomy/lansa_v2_6_gamma_band_sensitivity.json",
            "note": "3-seed T8B:ref archive, 1.0 s discard, Hann CSD, seed-averaged cross-spectra before Pearson r.",
            "synaptic_proxy_t8b_hann": v26_hann["synaptic_proxy_t8b_ref"],
            "direct_forward_lfp_t8b_hann": v26_hann["direct_forward_lfp_t8b_ref"],
            "multi_kernel_canon_distal_200um_hann": v26_hann["multi_kernel_canon_distal_200um"],
            "multi_kernel_canon_distal_unipolar_hann": v26_hann["multi_kernel_canon_distal_unipolar"],
            "multi_kernel_canon_distal_pia0um_hann": v26_hann["multi_kernel_canon_distal_pia0um"],
            "factorial_324_dendritic_hann": v26_hann["factorial_324_dendritic"],
        },
        "wall_s": float(time.perf_counter() - t0),
    }

    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"MATCHED_GAMMA_SENSITIVITY_OK parity_max_err={parity_max_err:.3e} wall_s={out['wall_s']:.2f}")


if __name__ == "__main__":
    main()
