#!/usr/bin/env python3
"""Follow-up 1: Zero-new-simulation dynamics vs spatial expression decomposition (CL1 Tier 2)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_tier2_run as t2r  # noqa: E402
import lansa_cl1_closed_loop_2x2 as cl1  # noqa: E402
import lansa_cl1_figures as cl1f  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_node0_replay as n0r  # noqa: E402
import lansa_node0b_source_decomp as n0b  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402

OUT_SUMMARY = ROOT / "results" / "lansa_nulls" / "cl1_tier2_decomp" / "decomp_summary.json"
FIG4_PATH = ROOT / "results" / "viz" / "lansa_cl1_tier2" / "fig4_tier2_dyn_vs_expr_decomp.png"
OBS_LIST = ("r_ab", "r_gm", "r_proto", "mid_gamma", "P_D_over_P_S_ab")


def compute_shapley_and_paths(f00: np.ndarray, f10: np.ndarray, f01: np.ndarray, f11: np.ndarray) -> dict[str, dict]:
    """Compute exact 2x2 counterfactual path and Shapley decomposition with algebraic identity checks."""
    f00 = np.asarray(f00, dtype=np.float64)
    f10 = np.asarray(f10, dtype=np.float64)
    f01 = np.asarray(f01, dtype=np.float64)
    f11 = np.asarray(f11, dtype=np.float64)

    delta_tot = f11 - f00
    delta_dyn_h0 = f10 - f00
    delta_expr_i1 = f11 - f10
    delta_expr_i0 = f01 - f00
    delta_dyn_h1 = f11 - f01
    delta_dyn_sym = 0.5 * (delta_dyn_h0 + delta_dyn_h1)
    delta_expr_sym = 0.5 * (delta_expr_i0 + delta_expr_i1)
    delta_path = (f11 - f01) - (f10 - f00)

    err_p1 = float(np.max(np.abs((delta_dyn_h0 + delta_expr_i1) - delta_tot)))
    err_p2 = float(np.max(np.abs((delta_expr_i0 + delta_dyn_h1) - delta_tot)))
    err_sym = float(np.max(np.abs((delta_dyn_sym + delta_expr_sym) - delta_tot)))
    err_path = float(np.max(np.abs((delta_dyn_h1 - delta_dyn_h0) - delta_path)))
    max_alg_err = max(err_p1, err_p2, err_sym, err_path)
    if max_alg_err >= 1e-12:
        raise AssertionError(f"Shapley/path identity error {max_alg_err:.3e} >= 1e-12")

    return {
        "F_I0_H0": cl1._paired_contrast_stats(f00),
        "F_I1_H0": cl1._paired_contrast_stats(f10),
        "F_I0_H1": cl1._paired_contrast_stats(f01),
        "F_I1_H1": cl1._paired_contrast_stats(f11),
        "delta_tot": cl1._paired_contrast_stats(delta_tot),
        "path1_dyn_at_H0": cl1._paired_contrast_stats(delta_dyn_h0),
        "path1_expr_at_I1": cl1._paired_contrast_stats(delta_expr_i1),
        "path2_expr_at_I0": cl1._paired_contrast_stats(delta_expr_i0),
        "path2_dyn_at_H1": cl1._paired_contrast_stats(delta_dyn_h1),
        "shapley_dyn": cl1._paired_contrast_stats(delta_dyn_sym),
        "shapley_expr": cl1._paired_contrast_stats(delta_expr_sym),
        "delta_path_interaction": cl1._paired_contrast_stats(delta_path),
        "max_algebraic_err": max_alg_err,
    }


def _eval_kernel_metrics(S_real: np.ndarray, K: np.ndarray) -> dict[str, float]:
    b_ab = (t2r.FREQS >= 10.0) & (t2r.FREQS <= 30.0)
    sc_f = n0r.score_forward_power(S_real, K)
    blocks, _, b6_err = n0b.partition_6block_and_within(S_real.mean(axis=0), K)
    p_s_ab = float(np.sum(blocks["P_S"][:, b_ab]))
    p_d_ab = float(np.sum(blocks["P_D"][:, b_ab]))
    return {
        "r_ab": float(sc_f["r_ab"]),
        "r_gm": float(sc_f["r_gm"]),
        "r_proto": float(sc_f["r_proto"]),
        "mid_gamma": float(sc_f["mid_gamma"]),
        "P_D_over_P_S_ab": p_d_ab / max(p_s_ab, 1e-30),
        "decomp_rel_err": float(sc_f["decomp_rel_err"]),
        "block6_rel_err": float(b6_err),
    }


def _zero_inter_module_S(S: np.ndarray) -> np.ndarray:
    """Zero off-diagonal 3x3 module cross-spectra while preserving within-module receptor covariances."""
    out = np.zeros_like(S)
    for mi in range(3):
        sl = slice(3 * mi, 3 * (mi + 1))
        out[..., sl, sl] = S[..., sl, sl]
    return out


def _mask_receptors_S(S: np.ndarray, keep_rec_indices: tuple[int, ...]) -> np.ndarray:
    """Zero channels outside keep_rec_indices across all 3 modules (counterfactual sensitivity)."""
    keep = np.zeros(9, dtype=bool)
    for mi in range(3):
        for ri in keep_rec_indices:
            keep[3 * mi + ri] = True
    mask2d = np.outer(keep, keep)
    return S * mask2d


def _load_run_spectral_and_state(arm: str, seed: int) -> dict:
    tag = t2r.run_tag(arm, seed, t2r.T_S_PROD)
    npz_path = t2r.OUT_PROD / f"{tag}.npz"
    meta = json.loads((t2r.OUT_PROD / f"{tag}.json").read_text(encoding="utf-8"))
    with np.load(npz_path) as z:
        i_syn = z["i_syn_sum_pA"].astype(np.float64)
        vs_m = z["v_s_mean_mV"][20000:].astype(np.float64)
        vd_m = z["v_d_mean_mV"][20000:].astype(np.float64)
        g_m = z["g_mean_nS"][20000:].astype(np.float64)
        gv_m = z["gv_mean"][20000:].astype(np.float64)
        counts = z["counts"][20000:]
        keys = [str(k) for k in z["block_keys"]]

    i_1ms = rws.bin_1ms_post_discard(i_syn, t2r.DT_MS, t2r.DISCARD_S)
    _, F_real = rws.dpss_rfft(i_1ms)
    F_s = F_real[:, :, 1:151, :]
    S_real = np.einsum("wkfi,wkfj->wfij", F_s, F_s.conj()) / float(F_s.shape[1])

    e_rev_sst = float(meta["g_reversal_mV"][2])
    n_e_D = float(meta["sizes"]["D"]["E"])
    # D_E SST conductance & driving-force accounting
    g_d_sst = g_m[:, 2, 2]
    vs_d = vs_m[:, 2]
    vd_d = vd_m[:, 2]
    gv_d_sst = gv_m[:, 2, 2]
    # Actual SST current in the arm: T0 uses V_d, T1 uses V_s
    is_t0 = arm in ("Q00", "Q10")
    v_act = vd_d if is_t0 else vs_d
    v_alt = vs_d if is_t0 else vd_d
    i_sst_actual_per_cell = float(np.mean(g_d_sst) * (e_rev_sst - np.mean(v_act)) - (np.mean(gv_d_sst) - np.mean(g_d_sst) * np.mean(v_act)))
    i_sst_reloc_meanv_per_cell = float(np.mean(g_d_sst) * (e_rev_sst - np.mean(v_alt)))

    dur_s = 6.0
    rates = {m: float(counts[:, keys.index(f"{m}_E")].sum() / (float(meta["sizes"][m]["E"]) * dur_s)) for m in t2r.MODULES}

    # Z_sd(10 Hz) in D_E using total conductance (gL_comp=5.0 nS + mean recurrent conductances), matching lansa_cl1_tier2_run.py
    rc = t2r.T2_ARMS[arm]["receptor_comp"]
    g_s_d = 5.0 + float(sum(np.mean(g_m[:, 2, ri]) for ri in range(3) if rc[ri] == 0))
    g_d_d = 5.0 + float(sum(np.mean(g_m[:, 2, ri]) for ri in range(3) if rc[ri] == 1))
    zsd = t2r.compute_passive_zsd_band(g_s_d, g_d_d)

    return {
        "S_real": S_real,
        "rates_e_hz": rates,
        "g_d_sst_nS": float(np.mean(g_d_sst)),
        "v_s_D_mV": float(np.mean(vs_d)),
        "v_d_D_mV": float(np.mean(vd_d)),
        "i_sst_actual_pA": i_sst_actual_per_cell,
        "i_sst_reloc_meanv_pA": i_sst_reloc_meanv_per_cell,
        "zsd_10hz_MOhm": float(zsd["zsd_10hz_MOhm"]),
        "n_e_D": n_e_D,
    }


def _analyze_split_decomp(split_name: str, seeds: tuple[int, ...], runs: dict, kernels: dict) -> dict:
    b_ab = (t2r.FREQS >= 10.0) & (t2r.FREQS <= 30.0)
    b_gm = (t2r.FREQS >= 50.0) & (t2r.FREQS <= 150.0)
    max_decomp_err = 0.0
    max_block6_err = 0.0
    max_alg_err = 0.0

    # 1. Evaluate 2x2 counterfactual (I_dyn, H_expr) for D0 (Q00->Q01), D1 (Q10->Q11), and drive_avg
    evals: dict[tuple[str, str, int], dict[str, float]] = {}
    for ref_name in cl1.CL1_FIXED_REFERENCES:
        K0 = kernels["distal_apical"][ref_name]
        K1 = kernels["somatic"][ref_name]
        Kb = kernels["basal"][ref_name]
        for arm in ("Q00", "Q10", "Q01", "Q11"):
            for s in seeds:
                S_real = runs[(arm, s)]["S_real"]
                for k_lbl, K in (("H0", K0), ("H1", K1), ("Hbasal", Kb)):
                    m = _eval_kernel_metrics(S_real, K)
                    max_decomp_err = max(max_decomp_err, m["decomp_rel_err"])
                    max_block6_err = max(max_block6_err, m["block6_rel_err"])
                    evals[(ref_name, f"{arm}_{k_lbl}", s)] = m

    decomp_2x2 = {}
    for ref_name in cl1.CL1_FIXED_REFERENCES:
        decomp_2x2[ref_name] = {}
        for drive_lbl, arm0, arm1 in (("D0", "Q00", "Q01"), ("D1", "Q10", "Q11")):
            decomp_2x2[ref_name][drive_lbl] = {}
            for obs in OBS_LIST:
                f00 = [evals[(ref_name, f"{arm0}_H0", s)][obs] for s in seeds]
                f10 = [evals[(ref_name, f"{arm1}_H0", s)][obs] for s in seeds]
                f01 = [evals[(ref_name, f"{arm0}_H1", s)][obs] for s in seeds]
                f11 = [evals[(ref_name, f"{arm1}_H1", s)][obs] for s in seeds]
                res = compute_shapley_and_paths(f00, f10, f01, f11)
                max_alg_err = max(max_alg_err, res["max_algebraic_err"])
                res["companion_F_I0_Hbasal"] = cl1._paired_contrast_stats([evals[(ref_name, f"{arm0}_Hbasal", s)][obs] for s in seeds])
                res["companion_F_I1_Hbasal"] = cl1._paired_contrast_stats([evals[(ref_name, f"{arm1}_Hbasal", s)][obs] for s in seeds])
                decomp_2x2[ref_name][drive_lbl][obs] = res

        decomp_2x2[ref_name]["drive_avg"] = {}
        for obs in OBS_LIST:
            f00 = [0.5 * (evals[(ref_name, "Q00_H0", s)][obs] + evals[(ref_name, "Q10_H0", s)][obs]) for s in seeds]
            f10 = [0.5 * (evals[(ref_name, "Q01_H0", s)][obs] + evals[(ref_name, "Q11_H0", s)][obs]) for s in seeds]
            f01 = [0.5 * (evals[(ref_name, "Q00_H1", s)][obs] + evals[(ref_name, "Q10_H1", s)][obs]) for s in seeds]
            f11 = [0.5 * (evals[(ref_name, "Q01_H1", s)][obs] + evals[(ref_name, "Q11_H1", s)][obs]) for s in seeds]
            res = compute_shapley_and_paths(f00, f10, f01, f11)
            max_alg_err = max(max_alg_err, res["max_algebraic_err"])
            decomp_2x2[ref_name]["drive_avg"][obs] = res

    # 2. Within-trajectory attribution at fixed kernel (gt200)
    K0_gt = kernels["distal_apical"]["ref_guide_tube_200um"]
    K1_gt = kernels["somatic"]["ref_guide_tube_200um"]
    within_traj = {}
    for arm, k_lbl, K_fix in (("Q00", "H0", K0_gt), ("Q01", "H1", K1_gt)):
        ch_ab = np.zeros((len(seeds), 9), dtype=np.float64)
        ch_gm = np.zeros((len(seeds), 9), dtype=np.float64)
        full_rab, nox_rab, sst_rab, ap_rab = [], [], [], []
        full_rgm, nox_rgm, sst_rgm, ap_rgm = [], [], [], []
        for si, s in enumerate(seeds):
            S_real = runs[(arm, s)]["S_real"]
            S_mean = S_real.mean(axis=0)
            for ci in range(9):
                P_ci = np.einsum("cf,f,cf->cf", K_fix[:, :, ci], np.real(S_mean[:, ci, ci]), K_fix[:, :, ci].conj()).real
                ch_ab[si, ci] = float(np.sum(P_ci[:, b_ab]))
                ch_gm[si, ci] = float(np.sum(P_ci[:, b_gm]))
            ch_ab[si] /= max(ch_ab[si].sum(), 1e-30)
            ch_gm[si] /= max(ch_gm[si].sum(), 1e-30)

            m_full = _eval_kernel_metrics(S_real, K_fix)
            m_nox = _eval_kernel_metrics(_zero_inter_module_S(S_real), K_fix)
            m_sst = _eval_kernel_metrics(_mask_receptors_S(S_real, (2,)), K_fix)
            m_ap = _eval_kernel_metrics(_mask_receptors_S(S_real, (0, 1)), K_fix)
            full_rab.append(m_full["r_ab"])
            nox_rab.append(m_nox["r_ab"])
            sst_rab.append(m_sst["r_ab"])
            ap_rab.append(m_ap["r_ab"])
            full_rgm.append(m_full["r_gm"])
            nox_rgm.append(m_nox["r_gm"])
            sst_rgm.append(m_sst["r_gm"])
            ap_rgm.append(m_ap["r_gm"])

        within_traj[f"{arm}_at_{k_lbl}"] = {
            "channel_names": [f"{m}_{r}" for m, r in ra.CHANNEL_ORDER],
            "channel_power_share_ab_mean": [float(x) for x in ch_ab.mean(axis=0)],
            "channel_power_share_gm_mean": [float(x) for x in ch_gm.mean(axis=0)],
            "r_ab_full": cl1._paired_contrast_stats(full_rab),
            "r_ab_zero_inter_module": cl1._paired_contrast_stats(nox_rab),
            "r_ab_delta_inter_module": cl1._paired_contrast_stats(np.array(nox_rab) - np.array(full_rab)),
            "r_ab_counterfactual_SST_only": cl1._paired_contrast_stats(sst_rab),
            "r_ab_counterfactual_AMPA_PV_only": cl1._paired_contrast_stats(ap_rab),
            "r_gm_full": cl1._paired_contrast_stats(full_rgm),
            "r_gm_zero_inter_module": cl1._paired_contrast_stats(nox_rgm),
            "r_gm_counterfactual_SST_only": cl1._paired_contrast_stats(sst_rgm),
            "r_gm_counterfactual_AMPA_PV_only": cl1._paired_contrast_stats(ap_rgm),
        }

    # 3. Physical-validity audit (Q00 vs Q01)
    q00_runs = [runs[("Q00", s)] for s in seeds]
    q01_runs = [runs[("Q01", s)] for s in seeds]
    df_mismatch_q00 = [r["i_sst_reloc_meanv_pA"] - r["i_sst_actual_pA"] for r in q00_runs]
    df_mismatch_q01 = [r["i_sst_reloc_meanv_pA"] - r["i_sst_actual_pA"] for r in q01_runs]
    zsd_ratio = [r1["zsd_10hz_MOhm"] / r0["zsd_10hz_MOhm"] for r0, r1 in zip(q00_runs, q01_runs)]
    de_se_q00 = [r["rates_e_hz"]["D"] / r["rates_e_hz"]["S"] for r in q00_runs]
    de_se_q01 = [r["rates_e_hz"]["D"] / r["rates_e_hz"]["S"] for r in q01_runs]

    gt_d0 = decomp_2x2["ref_guide_tube_200um"]["D0"]
    path_ratios = {
        obs: abs(gt_d0[obs]["delta_path_interaction"]["mean"]) / max(abs(gt_d0[obs]["delta_tot"]["mean"]), 1e-12)
        for obs in ("r_ab", "r_gm", "P_D_over_P_S_ab")
    }

    physical_audit = {
        "path_dependence_ratio_gt200_D0": path_ratios,
        "driving_force_mismatch_Q00_to_soma_pA_per_cell": cl1._paired_contrast_stats(df_mismatch_q00),
        "driving_force_mismatch_Q01_to_dend_pA_per_cell": cl1._paired_contrast_stats(df_mismatch_q01),
        "zsd_10hz_Q00_MOhm": cl1._paired_contrast_stats([r["zsd_10hz_MOhm"] for r in q00_runs]),
        "zsd_10hz_Q01_MOhm": cl1._paired_contrast_stats([r["zsd_10hz_MOhm"] for r in q01_runs]),
        "zsd_10hz_ratio_Q01_over_Q00": cl1._paired_contrast_stats(zsd_ratio),
        "D_E_over_S_E_ratio_Q00": cl1._paired_contrast_stats(de_se_q00),
        "D_E_over_S_E_ratio_Q01": cl1._paired_contrast_stats(de_se_q01),
    }

    return {
        "split": split_name,
        "seeds": list(seeds),
        "n_paired": len(seeds),
        "inference_tier": "SECONDARY_DESCRIPTIVE",
        "decomp_2x2": decomp_2x2,
        "within_trajectory": within_traj,
        "physical_validity_audit": physical_audit,
        "gates": {
            "max_algebraic_err": max_alg_err,
            "max_decomp_rel_err": max_decomp_err,
            "max_block6_rel_err": max_block6_err,
        },
    }


def make_fig4(summary: dict, out_path: Path = FIG4_PATH) -> dict[str, int]:
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), dpi=180)
    fig.subplots_adjust(wspace=0.30, top=0.84, bottom=0.16, left=0.06, right=0.98)
    fig.suptitle(
        "CL1 Tier 2 Zero-New-Sim Decomposition: Endogenous Dynamics vs Spatial Expression (Secondary Descriptive)",
        fontsize=12.5,
        fontweight="bold",
    )

    # Panel A: Shapley Delta_dyn vs Delta_expr vs Delta_path (gt200, drive_avg)
    ax = axes[0]
    obs_labels = ["r_ab\n(gt200)", "r_gm\n(gt200)", "P_D / P_S\n(gt200)"]
    obs_keys = ["r_ab", "r_gm", "P_D_over_P_S_ab"]
    x = np.arange(len(obs_keys))
    w = 0.24
    c_disc = summary["splits"]["discovery"]["decomp_2x2"]["ref_guide_tube_200um"]["drive_avg"]
    c_conf = summary["splits"]["confirmation"]["decomp_2x2"]["ref_guide_tube_200um"]["drive_avg"]

    dyn_mean = [0.5 * (c_disc[k]["shapley_dyn"]["mean"] + c_conf[k]["shapley_dyn"]["mean"]) for k in obs_keys]
    expr_mean = [0.5 * (c_disc[k]["shapley_expr"]["mean"] + c_conf[k]["shapley_expr"]["mean"]) for k in obs_keys]
    path_mean = [0.5 * (c_disc[k]["delta_path_interaction"]["mean"] + c_conf[k]["delta_path_interaction"]["mean"]) for k in obs_keys]

    ax.bar(x - w, dyn_mean, width=w, color="#1976d2", label="Shapley Dyn (I_dyn)")
    ax.bar(x, expr_mean, width=w, color="#2e7d32", label="Shapley Expr (H_expr)")
    ax.bar(x + w, path_mean, width=w, color="#d32f2f", label="Path Gap (Delta_path)")
    ax.axhline(0.0, color="#333333", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(obs_labels, fontsize=9)
    ax.set_ylabel("Shift (T1_soma - T0_dend)", fontsize=9.5)
    ax.set_ylim(-0.21, 0.45)
    ax.set_title("A. Shapley & Path Decomposition (drive_avg)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.8, loc="upper right")
    ax.grid(axis="y", alpha=0.25)

    # Panel B: Within-trajectory fixed-kernel attribution (Confirmation)
    ax = axes[1]
    wt = summary["splits"]["confirmation"]["within_trajectory"]
    cats = ["Full", "No Inter-\nModule", "SST\nOnly", "AMPA+PV\nOnly"]
    xc = np.arange(len(cats))
    q00_vals = [
        wt["Q00_at_H0"]["r_ab_full"]["mean"],
        wt["Q00_at_H0"]["r_ab_zero_inter_module"]["mean"],
        wt["Q00_at_H0"]["r_ab_counterfactual_SST_only"]["mean"],
        wt["Q00_at_H0"]["r_ab_counterfactual_AMPA_PV_only"]["mean"],
    ]
    q01_vals = [
        wt["Q01_at_H1"]["r_ab_full"]["mean"],
        wt["Q01_at_H1"]["r_ab_zero_inter_module"]["mean"],
        wt["Q01_at_H1"]["r_ab_counterfactual_SST_only"]["mean"],
        wt["Q01_at_H1"]["r_ab_counterfactual_AMPA_PV_only"]["mean"],
    ]
    ax.bar(xc - 0.17, q00_vals, width=0.34, color="#3949ab", label="Q00 at H0 (dend SST)")
    ax.bar(xc + 0.17, q01_vals, width=0.34, color="#00897b", label="Q01 at H1 (soma SST)")
    ax.axhline(0.0, color="#333333", lw=0.8)
    ax.axhline(0.6, color="#c62828", ls="--", lw=1.0, label="Criterion 0.60")
    ax.set_xticks(xc)
    ax.set_xticklabels(cats, fontsize=8.5)
    ax.set_ylabel("r_ab (gt200)", fontsize=9.5)
    ax.set_ylim(-0.95, 0.72)
    ax.set_title("B. Fixed-Kernel Attribution (Confirmation)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.6, loc="lower right")
    ax.grid(axis="y", alpha=0.25)

    # Panel C: Physical-validity bounds (Q00 vs Q01)
    ax = axes[2]
    pa = summary["splits"]["confirmation"]["physical_validity_audit"]
    metrics = ["|Z_sd(10 Hz)|\n(MOhm)", "D_E / S_E\nRate Ratio", "Path Gap Ratio\n(r_gm | P_D/P_S)"]
    xm = np.arange(len(metrics))
    v_q00 = [
        pa["zsd_10hz_Q00_MOhm"]["mean"],
        pa["D_E_over_S_E_ratio_Q00"]["mean"],
        pa["path_dependence_ratio_gt200_D0"]["r_gm"],
    ]
    v_q01 = [
        pa["zsd_10hz_Q01_MOhm"]["mean"],
        pa["D_E_over_S_E_ratio_Q01"]["mean"],
        pa["path_dependence_ratio_gt200_D0"]["P_D_over_P_S_ab"],
    ]
    ax.bar(xm - 0.17, v_q00, width=0.34, color="#546e7a", label="Q00 (or r_gm path ratio)")
    ax.bar(xm + 0.17, v_q01, width=0.34, color="#fb8c00", label="Q01 (or P_D/P_S path ratio)")
    ax.set_xticks(xm)
    ax.set_xticklabels(metrics, fontsize=8.5)
    ax.set_ylabel("Value (MOhm / dimensionless)", fontsize=9.5)
    ax.set_title("C. Physical-Validity Bounds (Coupled State)", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.6, loc="upper right")
    ax.grid(axis="y", alpha=0.25)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180)
    ov_list = cl1f.check_text_overlaps(fig)
    plt.close(fig)
    return {"fig4_text_overlaps": len(ov_list)}


def run_decomp(out_path: Path = OUT_SUMMARY, fig_path: Path = FIG4_PATH) -> dict:
    kernels, max_kirch = t2r.build_tier2_kernels()
    runs = {}
    for arm in ("Q00", "Q10", "Q01", "Q11"):
        for s in t2r.ALL_SEEDS:
            runs[(arm, s)] = _load_run_spectral_and_state(arm, s)

    disc = _analyze_split_decomp("discovery", t2r.DISCOVERY_SEEDS, runs, kernels)
    conf = _analyze_split_decomp("confirmation", t2r.CONFIRMATION_SEEDS, runs, kernels)

    max_alg = max(disc["gates"]["max_algebraic_err"], conf["gates"]["max_algebraic_err"])
    max_dec = max(disc["gates"]["max_decomp_rel_err"], conf["gates"]["max_decomp_rel_err"])
    max_b6 = max(disc["gates"]["max_block6_rel_err"], conf["gates"]["max_block6_rel_err"])

    summary = {
        "schema": "jomission.cl1_tier2_decomp.v1",
        "source_summary": "results/lansa_nulls/cl1_tier2_2comp/summary.json",
        "frozen_primary_outcome": "CL1_T2_NULL_OR_UNREPLICATED",
        "inference_tier": "SECONDARY_DESCRIPTIVE",
        "zero_new_simulations": True,
        "physical_validity_verdict": {
            "algebraically_exact": max_alg < 1e-12,
            "physically_separable_causal_claim": False,
            "reason": (
                "Counterfactual (I_dyn, H_expr) swaps hold either the trajectory or the passive cable kernel fixed, "
                "violating closed-loop driving-force coupling (V_d vs V_s), state-dependent dendritic shunting "
                "(realized |Z_sd(10 Hz)| shifts ~2.28x between Q00 and Q01), and recurrent firing-rate attractor shifts. "
                "Results are bounded counterfactual sensitivities, not physically realizable causal partitions."
            ),
        },
        "splits": {"discovery": disc, "confirmation": conf},
        "gates": {
            "max_kirchhoff_err": max_kirch,
            "max_algebraic_err": max_alg,
            "max_decomp_rel_err": max_dec,
            "max_block6_rel_err": max_b6,
            "all_ok": (max_kirch < 1e-12) and (max_alg < 1e-12) and (max_dec < 1e-12) and (max_b6 < 1e-12),
        },
        "figure": str(fig_path.relative_to(ROOT)),
    }

    ov = make_fig4(summary, fig_path)
    summary["gates"].update(ov)
    summary["gates"]["all_ok"] = bool(summary["gates"]["all_ok"] and ov["fig4_text_overlaps"] == 0)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = run_decomp()
    print(json.dumps({"written": str(OUT_SUMMARY), "gates": res["gates"], "verdict": res["physical_validity_verdict"]}))
