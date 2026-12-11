#!/usr/bin/env python3
"""Zero-GPU SxMxD source-geometry factorial, macaque morphological heterogeneity, and source covariance."""
from __future__ import annotations

import gc
import json
import pathlib
import sys
import time
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
JAXFNE_REPO = pathlib.Path("/mnt/d/repos/jaxfne")
for _p in (str(ROOT), str(JAXFNE_REPO), str(ROOT / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_node0_replay as n0r  # noqa: E402
import lansa_node0c_factorial as n0c  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402
from jomission.laminar import apical_cable_plausibility as acp  # noqa: E402
from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402

FREQS = sc.F.astype(np.float64)
B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
TGT_AB = sc.PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = sc.PROTO[:, B_GM40].mean(axis=1)

IDX_S = int(np.argmin(np.abs(mf.CHANNELS - (-0.40))))
IDX_D = int(np.argmin(np.abs(mf.CHANNELS - 0.30)))

OUT_JSON = ROOT / "results" / "lansa_divergence" / "source_geometry_factorial_and_heterogeneity.json"
OUT_FIG = ROOT / "results" / "lansa_divergence" / "source_geometry_factorial_and_heterogeneity.png"


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - a.mean()
    bc = b - b.mean()
    den = float(np.sqrt(np.sum(ac ** 2) * np.sum(bc ** 2)))
    return 0.0 if den < 1e-30 else float(np.sum(ac * bc) / den)


def _score_power_map(P_raw: np.ndarray) -> tuple[float, float, float]:
    P = np.maximum(P_raw, 0.0)
    ds_ab = float(P[IDX_D, B_AB].mean() / max(P[IDX_S, B_AB].mean(), 1e-30))
    mu = P.mean(axis=0, keepdims=True)
    sd = np.maximum(P.std(axis=0, keepdims=True), 1e-12)
    R = (P - mu) / sd
    return (
        _pearson(R[:, B_AB].mean(axis=1), TGT_AB),
        _pearson(R[:, B_GM40].mean(axis=1), TGT_GM40),
        ds_ab,
    )


def _score_kernel(K: np.ndarray, S_mean: np.ndarray) -> tuple[float, float, float]:
    P = np.einsum("cfi,fij,cfj->cf", K, S_mean, K.conj()).real
    return _score_power_map(P)


def _match_layer_norms(K: np.ndarray) -> np.ndarray:
    K_out = K.copy()
    for mod in ("S", "M", "D"):
        cidx = [ci for ci, (m, _) in enumerate(ra.CHANNEL_ORDER) if m == mod]
        nrm = float(np.linalg.norm(K_out[:, :, cidx]))
        if nrm > 1e-30:
            K_out[:, :, cidx] /= nrm
    return K_out


def run_all() -> dict[str, Any]:
    sealed_ra = json.loads((ROOT / "results/lansa_nulls/forward_lfp_route_a/summary.json").read_text(encoding="utf-8"))
    prim_inv, pinned_shas = n0r.load_primary_archive_inventory()
    s2_runs = [(c, a, s, npz, js) for (c, a, s, npz, js) in prim_inv if c == "Stage2" and a == "Ref"]
    if len(s2_runs) != 10:
        raise RuntimeError(f"Expected 10 Stage2:Ref runs, found {len(s2_runs)}")

    zu_rws = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K_rws_3 = np.exp(-((mf.CHANNELS[:, None] - zu_rws[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    k_dict, _ = n0c.build_node0c_kernels()
    K_hagen = k_dict["primary_grid"][0, 1, 1, 0, 0]  # [21, 150, 9]

    # Part A: 2x2x2 Hagen_cable (0) vs Toy_0.15mm (1) in mV/pA units (1e-6/(4*pi*0.3) * 1/mm)
    z_mm = mf.CHANNELS
    r0_mm = 0.10
    pref = 1e-6 / (4.0 * np.pi * 0.30)
    k_toy_1d = {
        "S": pref * (-1.0 / np.sqrt((z_mm + 0.40) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.55) ** 2 + r0_mm ** 2)),
        "M": pref * (-1.0 / np.sqrt((z_mm - 0.00) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.15) ** 2 + r0_mm ** 2)),
        "D": pref * (-1.0 / np.sqrt((z_mm - 0.30) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm - 0.15) ** 2 + r0_mm ** 2)),
    }
    K_toy = np.zeros_like(K_hagen)
    for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
        K_toy[:, :, ci] = k_toy_1d[u][:, None]

    partA_kernels: dict[str, np.ndarray] = {}
    partA_shape_kernels: dict[str, np.ndarray] = {}
    for sb in (0, 1):
        for mb in (0, 1):
            for db in (0, 1):
                bits = {"S": sb, "M": mb, "D": db}
                K_mix = np.zeros_like(K_hagen)
                for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
                    K_mix[:, :, ci] = K_toy[:, :, ci] if bits[u] == 1 else K_hagen[:, :, ci]
                lbl = f"{sb}{mb}{db}"
                partA_kernels[lbl] = K_mix
                partA_shape_kernels[lbl] = _match_layer_norms(K_mix)

    # Layer norms in Hagen R3b (to explain S vs D amplitude asymmetry)
    hagen_layer_norms = {
        mod: float(np.linalg.norm(K_hagen[:, :, [ci for ci, (m, _) in enumerate(ra.CHANNEL_ORDER) if m == mod]]))
        for mod in ("S", "M", "D")
    }
    toy_layer_norms = {
        mod: float(np.linalg.norm(K_toy[:, :, [ci for ci, (m, _) in enumerate(ra.CHANNEL_ORDER) if m == mod]]))
        for mod in ("S", "M", "D")
    }

    # Part B: 2x2x2 Rall Cable Length Factorial: L_S in {0.20, 0.45}, L_M in {0.08, 0.20}, L_D in {0.40, 1.00}
    length_levels = {"S": (0.20, 0.45), "M": (0.08, 0.20), "D": (0.40, 1.00)}
    diam_fixed = {"S": 2.5, "M": 2.0, "D": 3.5}
    soma_fixed = {"S": 18.0, "M": 15.0, "D": 22.0}
    z_soma_fixed = {"S": -0.40, "M": 0.00, "D": 0.30}
    targeting_modes = {
        "T_biophys_split": {"AMPA": 0.15, "GABA_PV": 0.0, "GABA_SST": 0.85},
        "T_somatic_all": {"AMPA": 0.0, "GABA_PV": 0.0, "GABA_SST": 0.0},
    }

    partB_kernels: dict[str, np.ndarray] = {}
    max_kcl = 0.0
    for tname, tcfg in targeting_modes.items():
        for ref in ("unipolar_inf", "gt200"):
            ref_z = np.array([-0.80]) if ref == "gt200" else None
            for sb in (0, 1):
                for mb in (0, 1):
                    for db in (0, 1):
                        bits = {"S": sb, "M": mb, "D": db}
                        K9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
                        for ci, (u, rec) in enumerate(ra.CHANNEL_ORDER):
                            L_val = length_levels[u][bits[u]]
                            K_cf, sol = acp.build_cable_lfp_kernel(
                                z_contacts_mm=mf.CHANNELS,
                                z_soma_mm=z_soma_fixed[u],
                                length_mm=L_val,
                                diam_um=diam_fixed[u],
                                rm_kohm_cm2=20.0,
                                ra_ohm_cm=150.0,
                                cm_uf_cm2=1.0,
                                freqs_hz=FREQS,
                                x_syn_frac=tcfg[rec],
                                soma_diam_um=soma_fixed[u],
                                n_seg=32,
                                direction=-1.0,
                            )
                            max_kcl = max(max_kcl, sol["kirchhoff_err"])
                            if ref_z is not None:
                                Kr, sr = acp.build_cable_lfp_kernel(
                                    z_contacts_mm=ref_z,
                                    z_soma_mm=z_soma_fixed[u],
                                    length_mm=L_val,
                                    diam_um=diam_fixed[u],
                                    rm_kohm_cm2=20.0,
                                    ra_ohm_cm=150.0,
                                    cm_uf_cm2=1.0,
                                    freqs_hz=FREQS,
                                    x_syn_frac=tcfg[rec],
                                    soma_diam_um=soma_fixed[u],
                                    n_seg=32,
                                    direction=-1.0,
                                )
                                max_kcl = max(max_kcl, sr["kirchhoff_err"])
                                K_cf = K_cf - Kr
                            K9[:, :, ci] = K_cf
                        partB_kernels[f"{tname}__{ref}__{sb}{mb}{db}"] = K9

    # Part C: Heterogeneous Macaque Populations (M=50 per layer)
    pop_data: dict[str, dict[str, Any]] = {}
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        pd = sgf.draw_heterogeneous_macaque_population(
            area, mf.CHANNELS, FREQS, tuple(ra.CHANNEL_ORDER), n_cells=50, seed=20261210
        )
        max_kcl = max(max_kcl, pd["max_kirchhoff_err"])
        pop_data[area] = pd

    # Evaluate across n=10 Stage2:Ref archives
    r0_vals: list[float] = []
    pA_acc = {k: [] for k in partA_kernels}
    pA_sh_acc = {k: [] for k in partA_shape_kernels}
    pB_acc = {k: [] for k in partB_kernels}
    pC_coh_acc = {a: [] for a in pop_data}
    pC_inc_acc = {a: [] for a in pop_data}
    cov_acc: dict[str, list[dict[str, float]]] = {a: [] for a in pop_data}
    max_cov_closure_err = 0.0
    max_cov_rel_closure_err = 0.0

    for _c, _a, _s, npz_p, json_p in s2_runs:
        tag = npz_p.stem
        if s1.sha256_file(npz_p) != pinned_shas[tag]:
            raise RuntimeError(f"SHA mismatch on {tag}")
        rec = json.loads(json_p.read_text(encoding="utf-8"))
        dt_ms = float(rec["dt_ms"])
        with np.load(npz_p) as zf:
            g_nS = np.asarray(zf["g_nS"], dtype=np.float64)

        ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(ra.MODULES))
        _, Fa = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
        _, Fg = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
        Flm = 65.0 * Fa - 24.75 * Fg
        Slm = np.einsum("wkfu,wkfv->wfuv", Flm, Flm.conj()).mean(axis=0) / float(Flm.shape[1])
        Rlm = sc.rp_map(Slm, K_rws_3)
        r0_vals.append(_pearson(Rlm[:, B_AB].mean(axis=1), TGT_AB))

        g_9, rev_9 = ra.extract_grouped_conductances(g_nS, rec)
        _, F_g = rws.dpss_rfft(rws.bin_1ms_post_discard(g_9, dt_ms, 2.0))
        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_mean = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()).mean(axis=0) / float(I_65.shape[1])

        for k, Km in partA_kernels.items():
            pA_acc[k].append(_score_kernel(Km, S_mean))
        for k, Km in partA_shape_kernels.items():
            pA_sh_acc[k].append(_score_kernel(Km, S_mean))
        for k, Km in partB_kernels.items():
            pB_acc[k].append(_score_kernel(Km, S_mean))

        for area, pd in pop_data.items():
            Kc = pd["K_coherent_mean"]
            pC_coh_acc[area].append(_score_kernel(Kc, S_mean))
            # Incoherent population power: average power over M_cells
            P_inc = np.einsum("mcfi,fij,mcfj->cf", pd["K_pop"], S_mean, pd["K_pop"].conj()).real / float(pd["n_cells"])
            pC_inc_acc[area].append(_score_power_map(P_inc))

            dec = sgf.decompose_source_covariance(Kc, S_mean, tuple(ra.CHANNEL_ORDER))
            max_cov_closure_err = max(max_cov_closure_err, dec["closure_err"])
            max_cov_rel_closure_err = max(max_cov_rel_closure_err, dec["rel_closure_err"])
            rab_d, _, _ = _score_power_map(dec["P_diag"])
            rab_dw, _, _ = _score_power_map(dec["P_diag"] + dec["P_within"])
            rab_f, _, _ = _score_power_map(dec["P_full"])
            cov_acc[area].append({
                "r_ab_diag": rab_d,
                "r_ab_diag_within": rab_dw,
                "r_ab_full": rab_f,
            })

        del g_nS, ga, gg, Fa, Fg, Flm, Slm, g_9, F_g, I_65, S_mean
        gc.collect()

    r0_ab = float(np.mean(r0_vals))
    sealed_ab = float(sealed_ra["groups"]["Stage2:Ref"]["rws"]["Lminus_s015"]["mean_r_ab"])
    parity_rung0_err = abs(r0_ab - sealed_ab)
    if parity_rung0_err >= 1e-12:
        raise RuntimeError(f"Rung 0 parity failed: {r0_ab} vs {sealed_ab}")

    def _agg_cell(vals: list[tuple[float, float, float]]) -> dict[str, float]:
        rab = [v[0] for v in vals]
        rgm = [v[1] for v in vals]
        ds = [v[2] for v in vals]
        return {
            "r_ab_mean": float(np.mean(rab)),
            "r_ab_sd": float(np.std(rab, ddof=1)),
            "r_gm40_mean": float(np.mean(rgm)),
            "r_gm40_sd": float(np.std(rgm, ddof=1)),
            "ds_ab_mean": float(np.mean(ds)),
            "log10_ds_ab": float(np.mean(np.log10(np.maximum(ds, 1e-12)))),
        }

    def _factorial_summary(acc: dict[str, list[tuple[float, float, float]]], prefix: str = "") -> dict[str, Any]:
        cells = {lbl: _agg_cell(acc[f"{prefix}{lbl}"]) for lbl in ("000", "001", "010", "011", "100", "101", "110", "111")}
        bits_rab = {(int(k[0]), int(k[1]), int(k[2])): cells[k]["r_ab_mean"] for k in cells}
        bits_logds = {(int(k[0]), int(k[1]), int(k[2])): cells[k]["log10_ds_ab"] for k in cells}
        return {
            "cells": cells,
            "factorial_r_ab": sgf.compute_3way_factorial_and_shapley(bits_rab),
            "factorial_log10_ds": sgf.compute_3way_factorial_and_shapley(bits_logds),
        }

    partB_out: dict[str, Any] = {}
    for tname in targeting_modes:
        for ref in ("unipolar_inf", "gt200"):
            partB_out[f"{tname}__{ref}"] = _factorial_summary(pB_acc, prefix=f"{tname}__{ref}__")

    partC_out: dict[str, Any] = {}
    for area, pd in pop_data.items():
        partC_out[area] = {
            "coherent_mean_kernel": _agg_cell(pC_coh_acc[area]),
            "incoherent_cell_avg": _agg_cell(pC_inc_acc[area]),
            "covariance_decomposition": {
                k: float(np.mean([r[k] for r in cov_acc[area]]))
                for k in ("r_ab_diag", "r_ab_diag_within", "r_ab_full")
            },
            "sampled_stats": pd["sampled_stats"],
            "provenance": pd["provenance"],
        }

    return {
        "schema": "jomission.lansa_divergence.source_geometry_factorial_and_heterogeneity.v1",
        "n_seeds": len(s2_runs),
        "parity_rung0_err": parity_rung0_err,
        "max_kirchhoff_err": max_kcl,
        "max_cov_closure_err": max_cov_closure_err,
        "max_cov_rel_closure_err": max_cov_rel_closure_err,
        "partA_hagen_vs_toy_2x2x2": {
            "physical_units": _factorial_summary(pA_acc),
            "shape_only_matched_layer_norm": _factorial_summary(pA_sh_acc),
            "hagen_layer_l2_norms": hagen_layer_norms,
            "toy_layer_l2_norms": toy_layer_norms,
        },
        "partB_rall_length_2x2x2": partB_out,
        "partC_macaque_heterogeneous_populations": partC_out,
    }


def make_figure(payload: dict[str, Any]) -> None:
    plt.rcParams.update({"font.size": 8.0, "axes.titlesize": 8.8, "axes.labelsize": 8.0})
    fig, axes = plt.subplots(2, 2, figsize=(11.4, 7.6), dpi=220, constrained_layout=True)

    # Panel A: Shapley Attribution of C0 (Hagen) -> C1 (Toy 0.15 mm)
    axA = axes[0, 0]
    sh_phys = payload["partA_hagen_vs_toy_2x2x2"]["physical_units"]["factorial_r_ab"]
    sh_shape = payload["partA_hagen_vs_toy_2x2x2"]["shape_only_matched_layer_norm"]["factorial_r_ab"]
    xa = np.arange(3)
    bw = 0.34
    axA.bar(xa - bw / 2, [sh_phys["shapley_S"], sh_phys["shapley_M"], sh_phys["shapley_D"]], width=bw, color="#1565c0", label="Physical mV/pA")
    axA.bar(xa + bw / 2, [sh_shape["shapley_S"], sh_shape["shapley_M"], sh_shape["shapley_D"]], width=bw, color="#26a69a", label="Matched layer L2 (shape)")
    axA.axhline(0.0, color="#78909c", lw=0.6)
    axA.set_xticks(xa)
    axA.set_xticklabels(["Layer S\n(L2/3)", "Layer M\n(L4)", "Layer D\n(L5/6)"])
    axA.set_ylabel("Shapley contribution to Delta r_ab")
    axA.set_title("A. 2x2x2 Shapley: Hagen R3b -> Toy 0.15mm", fontweight="bold")
    axA.legend(frameon=False, fontsize=7.0)

    # Panel B: 2x2x2 Passive Rall Cable Length Main Effects
    axB = axes[0, 1]
    f_unip = payload["partB_rall_length_2x2x2"]["T_biophys_split__unipolar_inf"]["factorial_r_ab"]
    f_gt = payload["partB_rall_length_2x2x2"]["T_biophys_split__gt200"]["factorial_r_ab"]
    xb = np.arange(3)
    axB.bar(xb - bw / 2, [f_unip["main_S"], f_unip["main_M"], f_unip["main_D"]], width=bw, color="#ef6c00", label="Unipolar inf")
    axB.bar(xb + bw / 2, [f_gt["main_S"], f_gt["main_M"], f_gt["main_D"]], width=bw, color="#6a1b9a", label="gt200 (z=-0.80 mm)")
    axB.axhline(0.0, color="#78909c", lw=0.6)
    axB.set_xticks(xb)
    axB.set_xticklabels(["L_S\n(0.20->0.45)", "L_M\n(0.08->0.20)", "L_D\n(0.40->1.00)"])
    axB.set_ylabel("Main effect on r_ab")
    axB.set_title("B. 2x2x2 Passive Rall length main effects (Biophys split)", fontweight="bold")
    axB.legend(frameon=False, fontsize=7.0)

    # Panel C: Heterogeneous M=50 Macaque Populations (Coherent vs Incoherent)
    axC = axes[1, 0]
    pC = payload["partC_macaque_heterogeneous_populations"]
    areas = ["V1_macaque", "V4_IT_macaque", "dlPFC_macaque"]
    xc = np.arange(len(areas))
    axC.bar(xc - bw / 2, [pC[a]["coherent_mean_kernel"]["r_ab_mean"] for a in areas],
            yerr=[pC[a]["coherent_mean_kernel"]["r_ab_sd"] for a in areas], capsize=2.5, width=bw, color="#1565c0", label="Coherent mean kernel")
    axC.bar(xc + bw / 2, [pC[a]["incoherent_cell_avg"]["r_ab_mean"] for a in areas],
            yerr=[pC[a]["incoherent_cell_avg"]["r_ab_sd"] for a in areas], capsize=2.5, width=bw, color="#2e7d32", label="Incoherent cell avg")
    axC.axhline(0.60, color="#333333", ls="--", lw=0.8)
    axC.axhline(0.0, color="#78909c", lw=0.6)
    axC.set_xticks(xc)
    axC.set_xticklabels(["V1\n(M=50/lay)", "V4/IT\n(M=50/lay)", "dlPFC\n(M=50/lay)"])
    axC.set_ylabel("Alpha/beta r vs. PROTO")
    axC.set_title("C. Heterogeneous macaque cable populations", fontweight="bold")
    axC.legend(frameon=False, fontsize=7.0)

    # Panel D: Source Covariance Decomposition on Coherent Population Kernel
    axD = axes[1, 1]
    xd = np.arange(len(areas))
    wd = 0.25
    axD.bar(xd - wd, [pC[a]["covariance_decomposition"]["r_ab_diag"] for a in areas], width=wd, color="#78909c", label="Diag only")
    axD.bar(xd, [pC[a]["covariance_decomposition"]["r_ab_diag_within"] for a in areas], width=wd, color="#ef6c00", label="Diag + within-layer")
    axD.bar(xd + wd, [pC[a]["covariance_decomposition"]["r_ab_full"] for a in areas], width=wd, color="#1565c0", label="Full (+ cross-layer)")
    axD.axhline(0.60, color="#333333", ls="--", lw=0.8)
    axD.axhline(0.0, color="#78909c", lw=0.6)
    axD.set_xticks(xd)
    axD.set_xticklabels(["V1", "V4/IT", "dlPFC"])
    axD.set_ylabel("Alpha/beta r vs. PROTO")
    axD.set_title("D. Within- vs. cross-layer source covariance", fontweight="bold")
    axD.legend(frameon=False, fontsize=7.0)

    fig.suptitle("LANSA P0/P1: SxMxD Source-Geometry Factorial, Macaque Heterogeneity & Source Covariance", fontsize=10.4, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220)
    plt.close(fig)


def main() -> int:
    t0 = time.perf_counter()
    payload = run_all()
    payload["wall_s"] = float(time.perf_counter() - t0)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    make_figure(payload)
    print(
        f"SOURCE_GEOM_FACTORIAL_OK parity_rung0_err={payload['parity_rung0_err']:.3e} "
        f"max_kcl_err={payload['max_kirchhoff_err']:.3e} max_cov_rel_err={payload['max_cov_rel_closure_err']:.3e} "
        f"wall_s={payload['wall_s']:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
