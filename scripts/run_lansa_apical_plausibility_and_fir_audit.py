#!/usr/bin/env python3
"""Zero-GPU audit: deconfounding R3b->R5, macaque passive-cable plausibility, extrinsic afferents, and FIR dissection."""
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

FREQS = np.arange(1.0, 151.0, 1.0, dtype=np.float64)
B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
B_GM50 = (FREQS >= 50.0) & (FREQS <= 150.0)
TGT_AB = sc.PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = sc.PROTO[:, B_GM40].mean(axis=1)
TGT_GM50 = sc.PROTO[:, B_GM50].mean(axis=1)

IDX_S = int(np.argmin(np.abs(mf.CHANNELS - (-0.40))))
IDX_D = int(np.argmin(np.abs(mf.CHANNELS - 0.30)))

OUT_JSON = ROOT / "results" / "lansa_divergence" / "apical_cable_plausibility_and_fir_audit.json"
OUT_FIG = ROOT / "results" / "lansa_divergence" / "apical_cable_plausibility_and_fir_audit.png"
V2_SUMMARY = ROOT / "results" / "lansa_divergence" / "proxy_lfp_divergence_and_raglio_v2_summary.json"

LAYER_Z_SOMA_MM = {"S": -0.40, "M": 0.00, "D": 0.30}

MACAQUE_PRESETS = {
    "V1_macaque": {
        "S": {"L_mm": 0.25, "d_um": 2.0, "soma_um": 16.0},
        "M": {"L_mm": 0.10, "d_um": 1.5, "soma_um": 14.0},
        "D": {"L_mm": 0.60, "d_um": 3.0, "soma_um": 20.0},
    },
    "V4_IT_macaque": {
        "S": {"L_mm": 0.35, "d_um": 2.5, "soma_um": 18.0},
        "M": {"L_mm": 0.15, "d_um": 2.0, "soma_um": 15.0},
        "D": {"L_mm": 0.80, "d_um": 3.5, "soma_um": 22.0},
    },
    "dlPFC_macaque": {
        "S": {"L_mm": 0.45, "d_um": 2.5, "soma_um": 18.0},
        "M": {"L_mm": 0.15, "d_um": 2.0, "soma_um": 15.0},
        "D": {"L_mm": 1.00, "d_um": 4.0, "soma_um": 24.0},
    },
}

TARGETING_REGIMES = {
    "T_somatic_all": {"AMPA": 0.0, "GABA_PV": 0.0, "GABA_SST": 0.0},
    "T_biophys_split": {"AMPA": 0.15, "GABA_PV": 0.0, "GABA_SST": 0.85},
    "T_apical_excit_sst": {"AMPA": 0.80, "GABA_PV": 0.0, "GABA_SST": 0.80},
}


def _pearson(a: np.ndarray, b: np.ndarray) -> float:
    ac = a - a.mean()
    bc = b - b.mean()
    den = float(np.sqrt(np.sum(ac ** 2) * np.sum(bc ** 2)))
    return 0.0 if den < 1e-30 else float(np.sum(ac * bc) / den)


def _score_kernel_and_ds(S_mean: np.ndarray, K: np.ndarray) -> tuple[float, float, float, float]:
    P = np.einsum("cfi,fij,cfj->cf", K, S_mean, K.conj()).real
    P = np.maximum(P, 0.0)
    ds_ab = float(P[IDX_D, B_AB].mean() / max(P[IDX_S, B_AB].mean(), 1e-30))
    mu = P.mean(axis=0, keepdims=True)
    sd = np.maximum(P.std(axis=0, keepdims=True), 1e-12)
    R = (P - mu) / sd
    return (
        _pearson(R[:, B_AB].mean(axis=1), TGT_AB),
        _pearson(R[:, B_GM40].mean(axis=1), TGT_GM40),
        _pearson(R[:, B_GM50].mean(axis=1), TGT_GM50),
        ds_ab,
    )


def _build_3layer_cable_kernel(
    preset_cfg: dict[str, dict[str, float]],
    targeting: dict[str, float],
    *,
    rm_kohm_cm2: float = 20.0,
    ra_ohm_cm: float = 150.0,
    cm_uf_cm2: float = 1.0,
    ref_mode: str = "unipolar_inf",
) -> tuple[np.ndarray, dict[str, Any]]:
    K_9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
    max_kcl = 0.0
    d_meta: dict[str, Any] = {}
    ref_z = np.array([-0.80]) if ref_mode == "gt200" else (np.array([-0.60]) if ref_mode == "pia0" else None)

    for ci, (mod, rec) in enumerate(ra.CHANNEL_ORDER):
        mc = preset_cfg[mod]
        x_frac = targeting[rec]
        K_cf, sol = acp.build_cable_lfp_kernel(
            z_contacts_mm=mf.CHANNELS,
            z_soma_mm=LAYER_Z_SOMA_MM[mod],
            length_mm=mc["L_mm"],
            diam_um=mc["d_um"],
            rm_kohm_cm2=rm_kohm_cm2,
            ra_ohm_cm=ra_ohm_cm,
            cm_uf_cm2=cm_uf_cm2,
            freqs_hz=FREQS,
            x_syn_frac=x_frac,
            soma_diam_um=mc["soma_um"],
            n_seg=40,
            direction=-1.0,
        )
        max_kcl = max(max_kcl, sol["kirchhoff_err"])
        if ref_z is not None:
            K_ref, sol_ref = acp.build_cable_lfp_kernel(
                z_contacts_mm=ref_z,
                z_soma_mm=LAYER_Z_SOMA_MM[mod],
                length_mm=mc["L_mm"],
                diam_um=mc["d_um"],
                rm_kohm_cm2=rm_kohm_cm2,
                ra_ohm_cm=ra_ohm_cm,
                cm_uf_cm2=cm_uf_cm2,
                freqs_hz=FREQS,
                x_syn_frac=x_frac,
                soma_diam_um=mc["soma_um"],
                n_seg=40,
                direction=-1.0,
            )
            max_kcl = max(max_kcl, sol_ref["kirchhoff_err"])
            K_cf = K_cf - K_ref
        K_9[:, :, ci] = K_cf
        if mod == "D" and rec == "AMPA":
            d_meta = {
                "lam_dc_mm": sol["lam_dc_mm"],
                "lam_20hz_mm": sol["lam_20hz_mm"],
                "lam_70hz_mm": sol["lam_70hz_mm"],
                "tau_m_ms": sol["tau_m_ms"],
                "ret_centroid_20hz_mm": sol["ret_centroid_20hz_mm"],
                "ret_rms_spread_20hz_mm": sol["ret_rms_spread_20hz_mm"],
            }
    return K_9, {"max_kirchhoff_err": max_kcl, "D_ampa_cable": d_meta}


def _summarize_runs(vals: list[tuple[float, float, float, float]]) -> dict[str, float]:
    r_ab = [v[0] for v in vals]
    r_g4 = [v[1] for v in vals]
    r_g5 = [v[2] for v in vals]
    ds = [v[3] for v in vals]
    return {
        "r_ab_mean": float(np.mean(r_ab)),
        "r_ab_sd": float(np.std(r_ab, ddof=1)),
        "r_gm40_mean": float(np.mean(r_g4)),
        "r_gm40_sd": float(np.std(r_g4, ddof=1)),
        "r_gm50_mean": float(np.mean(r_g5)),
        "ds_ab_mean": float(np.mean(ds)),
        "ds_ab_sd": float(np.std(ds, ddof=1)),
        "pass_r_ab_060": bool(np.mean(r_ab) >= 0.60),
    }


def run_audit() -> dict[str, Any]:
    sealed_ra = json.loads((ROOT / "results/lansa_nulls/forward_lfp_route_a/summary.json").read_text(encoding="utf-8"))
    prim_inv, pinned_shas = n0r.load_primary_archive_inventory()
    s2_runs = [(c, a, s, npz, js) for (c, a, s, npz, js) in prim_inv if c == "Stage2" and a == "Ref"]
    if len(s2_runs) != 10:
        raise RuntimeError(f"Expected 10 Stage2:Ref runs, found {len(s2_runs)}")

    # RWS R0 parity check + R3b Hagen baseline
    zu_rws = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K_rws_3 = np.exp(-((mf.CHANNELS[:, None] - zu_rws[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    k_dict, _ = n0c.build_node0c_kernels()
    K_ap_uni = k_dict["primary_grid"][0, 1, 1, 0, 0]

    # Part 1 kernels: Deconfounding R3b -> R5
    z_mm = mf.CHANNELS
    r0_mm = 0.10
    k_s_015 = -1.0 / np.sqrt((z_mm + 0.40) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.55) ** 2 + r0_mm ** 2)
    k_m_015 = -1.0 / np.sqrt((z_mm - 0.00) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm + 0.15) ** 2 + r0_mm ** 2)
    k_d_015 = -1.0 / np.sqrt((z_mm - 0.30) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm - 0.15) ** 2 + r0_mm ** 2)
    k_d_pt030 = -1.0 / np.sqrt((z_mm - 0.30) ** 2 + r0_mm ** 2) + 1.0 / np.sqrt((z_mm - 0.00) ** 2 + r0_mm ** 2)
    k_d_uni030 = (-1.0 / np.sqrt((z_mm - 0.30) ** 2 + r0_mm ** 2)) + (
        1.0 / 0.30 * (np.arcsinh((0.30 - z_mm) / r0_mm) - np.arcsinh((0.00 - z_mm) / r0_mm))
    )

    def _expand_1d(ks, km, kd) -> np.ndarray:
        K9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
        for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
            K9[:, :, ci] = (ks if u == "S" else (km if u == "M" else kd))[:, None]
        return K9

    part1_kernels: dict[str, np.ndarray] = {
        "C0_R3b_hagen_cable": K_ap_uni,
        "C1_toy_compact_all015": _expand_1d(k_s_015, k_m_015, k_d_015),
        "C2_toy_D_point_030": _expand_1d(k_s_015, k_m_015, k_d_pt030),
        "C3_R5_D_uniform_030": _expand_1d(k_s_015, k_m_015, k_d_uni030),
    }
    part1_cable_meta: dict[str, Any] = {}
    for lap_mm in (0.30, 0.50, 0.70, 0.90):
        kd_cf, sol_d = acp.build_cable_lfp_kernel(
            z_contacts_mm=z_mm, z_soma_mm=0.30, length_mm=lap_mm, diam_um=3.0,
            rm_kohm_cm2=20.0, ra_ohm_cm=150.0, cm_uf_cm2=1.0, freqs_hz=FREQS,
            x_syn_frac=0.0, soma_diam_um=20.0, n_seg=40, direction=-1.0,
        )
        # Scale 1D kernel to match 1/(4*pi*sigma) units used in C1..C3 (since normalized profile & D/S cancel constant)
        K9 = np.zeros((21, FREQS.size, 9), dtype=np.complex128)
        for ci, (u, _) in enumerate(ra.CHANNEL_ORDER):
            K9[:, :, ci] = (k_s_015[:, None] / (4.0 * np.pi * 0.30)) if u == "S" else (
                (k_m_015[:, None] / (4.0 * np.pi * 0.30)) if u == "M" else kd_cf
            )
        lbl = f"C4_D_rall_cable_L{int(round(lap_mm * 100)):03d}_matched_SM"
        part1_kernels[lbl] = K9
        part1_cable_meta[lbl] = {
            "kirchhoff_err": sol_d["kirchhoff_err"],
            "lam_dc_mm": sol_d["lam_dc_mm"],
            "lam_20hz_mm": sol_d["lam_20hz_mm"],
            "lam_70hz_mm": sol_d["lam_70hz_mm"],
        }

    # Part 2 kernels: Full 3-layer macaque passive cables
    part2_kernels: dict[str, np.ndarray] = {}
    part2_meta: dict[str, Any] = {}
    for pname, pcfg in MACAQUE_PRESETS.items():
        for tname, tcfg in TARGETING_REGIMES.items():
            key = f"{pname}__{tname}__unipolar_inf"
            K9, meta = _build_3layer_cable_kernel(pcfg, tcfg, ref_mode="unipolar_inf")
            part2_kernels[key] = K9
            part2_meta[key] = meta

    # Sensitivity grid around V4_IT_macaque (T_somatic_all & T_biophys_split)
    v4_cfg = MACAQUE_PRESETS["V4_IT_macaque"]
    for tname in ("T_somatic_all", "T_biophys_split"):
        tcfg = TARGETING_REGIMES[tname]
        for ref in ("gt200", "pia0"):
            key = f"V4_IT_macaque__{tname}__{ref}"
            K9, meta = _build_3layer_cable_kernel(v4_cfg, tcfg, ref_mode=ref)
            part2_kernels[key] = K9
            part2_meta[key] = meta
        for rm in (10.0, 40.0):
            key = f"V4_IT_sens__{tname}__Rm{int(rm)}"
            K9, meta = _build_3layer_cable_kernel(v4_cfg, tcfg, rm_kohm_cm2=rm)
            part2_kernels[key] = K9
            part2_meta[key] = meta
        for ra_val in (75.0, 300.0):
            key = f"V4_IT_sens__{tname}__Ra{int(ra_val)}"
            K9, meta = _build_3layer_cable_kernel(v4_cfg, tcfg, ra_ohm_cm=ra_val)
            part2_kernels[key] = K9
            part2_meta[key] = meta
        for d_d in (2.0, 5.0):
            mod_cfg = {
                "S": v4_cfg["S"],
                "M": v4_cfg["M"],
                "D": {**v4_cfg["D"], "d_um": d_d},
            }
            key = f"V4_IT_sens__{tname}__dD{int(d_d)}"
            K9, meta = _build_3layer_cable_kernel(mod_cfg, tcfg)
            part2_kernels[key] = K9
            part2_meta[key] = meta

    # Part 3 kernels: Extrinsic afferent onto V4_IT_macaque L5/6 cable
    K_v4_split, _ = _build_3layer_cable_kernel(v4_cfg, TARGETING_REGIMES["T_biophys_split"], ref_mode="unipolar_inf")
    K_ext_thal, _ = acp.build_cable_lfp_kernel(
        z_contacts_mm=mf.CHANNELS, z_soma_mm=0.30, length_mm=v4_cfg["D"]["L_mm"], diam_um=v4_cfg["D"]["d_um"],
        rm_kohm_cm2=20.0, ra_ohm_cm=150.0, cm_uf_cm2=1.0, freqs_hz=FREQS,
        x_syn_frac=0.15, soma_diam_um=v4_cfg["D"]["soma_um"], n_seg=40, direction=-1.0,
    )
    K_ext_fb, _ = acp.build_cable_lfp_kernel(
        z_contacts_mm=mf.CHANNELS, z_soma_mm=0.30, length_mm=v4_cfg["D"]["L_mm"], diam_um=v4_cfg["D"]["d_um"],
        rm_kohm_cm2=20.0, ra_ohm_cm=150.0, cm_uf_cm2=1.0, freqs_hz=FREQS,
        x_syn_frac=0.90, soma_diam_um=v4_cfg["D"]["soma_um"], n_seg=40, direction=-1.0,
    )

    p1_acc = {k: [] for k in part1_kernels}
    p2_acc = {k: [] for k in part2_kernels}
    p3_alphas = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)
    p3_xis = (-0.4, 0.0, 0.4)
    p3_acc: dict[str, dict[str, dict[str, list[tuple[float, float, float, float]]]]] = {
        "Ext_Thal_L4_L56": {f"xi_{xi:+.1f}": {str(a): [] for a in p3_alphas} for xi in p3_xis},
        "Ext_FB_L1_tuft": {f"xi_{xi:+.1f}": {str(a): [] for a in p3_alphas} for xi in p3_xis},
    }
    r0_vals: list[float] = []

    idx_d_ampa = ra.CHANNEL_ORDER.index(("D", "AMPA"))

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

        for kname, Km in part1_kernels.items():
            p1_acc[kname].append(_score_kernel_and_ds(S_mean, Km))
        for kname, Km in part2_kernels.items():
            p2_acc[kname].append(_score_kernel_and_ds(S_mean, Km))

        # Part 3: Extrinsic afferent PSD added to L5/6 channel (scaled to D AMPA 10-30 Hz power)
        p_d_ampa = np.maximum(S_mean[:, idx_d_ampa, idx_d_ampa].real, 0.0)
        for ext_name, K_ext in (("Ext_Thal_L4_L56", K_ext_thal), ("Ext_FB_L1_tuft", K_ext_fb)):
            K_10 = np.concatenate([K_v4_split, K_ext[:, :, None]], axis=2)
            for xi in p3_xis:
                xi_key = f"xi_{xi:+.1f}"
                for alpha in p3_alphas:
                    S_10 = np.zeros((FREQS.size, 10, 10), dtype=np.complex128)
                    S_10[:, :9, :9] = S_mean
                    S_10[:, 9, 9] = alpha * p_d_ampa
                    if alpha > 0.0 and xi != 0.0:
                        cross = xi * np.sqrt(alpha) * p_d_ampa
                        S_10[:, 9, idx_d_ampa] = cross
                        S_10[:, idx_d_ampa, 9] = cross
                    p3_acc[ext_name][xi_key][str(alpha)].append(_score_kernel_and_ds(S_10, K_10))

        del g_nS, ga, gg, Fa, Fg, Flm, Slm, g_9, F_g, I_65, S_mean
        gc.collect()

    r0_ab = float(np.mean(r0_vals))
    sealed_ab = float(sealed_ra["groups"]["Stage2:Ref"]["rws"]["Lminus_s015"]["mean_r_ab"])
    parity_rung0_err = abs(r0_ab - sealed_ab)
    if parity_rung0_err >= 1e-12:
        raise RuntimeError(f"Rung 0 parity failed: {r0_ab} vs {sealed_ab}")

    part1_out = {k: _summarize_runs(v) for k, v in p1_acc.items()}
    part2_out = {k: _summarize_runs(v) for k, v in p2_acc.items()}
    part3_out = {
        ext_name: {
            xi_key: {a_key: _summarize_runs(vals) for a_key, vals in adict.items()}
            for xi_key, adict in xdict.items()
        }
        for ext_name, xdict in p3_acc.items()
    }

    part4_out = {
        "fir_24_cell_dissection": acp.dissect_raglio_fir_predictors(V2_SUMMARY),
        "synthetic_identity_control": acp.run_synthetic_identity_control(),
    }

    max_kcl_err = max(
        [m["kirchhoff_err"] for m in part1_cable_meta.values()]
        + [m["max_kirchhoff_err"] for m in part2_meta.values()]
    )

    payload = {
        "schema": "jomission.lansa_divergence.apical_cable_plausibility_and_fir_audit.v1",
        "n_seeds": len(s2_runs),
        "parity_rung0_err": parity_rung0_err,
        "max_cable_kirchhoff_err": max_kcl_err,
        "part1_deconfound_r3b_to_r5": {
            "results": part1_out,
            "cable_metadata": part1_cable_meta,
        },
        "part2_macaque_3layer_passive_cables": {
            "results": part2_out,
            "cable_metadata": part2_meta,
        },
        "part3_extrinsic_afferents_v4_cable": part3_out,
        "part4_fir_predictor_dissection": part4_out,
    }
    return payload


def make_figure(payload: dict[str, Any]) -> None:
    plt.rcParams.update({"font.size": 8.0, "axes.titlesize": 8.8, "axes.labelsize": 8.0})
    fig, axes = plt.subplots(2, 2, figsize=(11.2, 7.6), dpi=220, constrained_layout=True)

    # Panel A: Deconfounding R3b -> R5
    axA = axes[0, 0]
    p1 = payload["part1_deconfound_r3b_to_r5"]["results"]
    p1_keys = [
        ("C0_R3b_hagen_cable", "R3b\nHagen"),
        ("C1_toy_compact_all015", "C1: 1D\n0.15mm"),
        ("C2_toy_D_point_030", "C2: D pt\n0.30mm"),
        ("C3_R5_D_uniform_030", "R5: D unif\n0.30mm"),
        ("C4_D_rall_cable_L030_matched_SM", "Rall\n0.30mm"),
        ("C4_D_rall_cable_L070_matched_SM", "Rall\n0.70mm"),
    ]
    xa = np.arange(len(p1_keys))
    ra_m = [p1[k]["r_ab_mean"] for k, _ in p1_keys]
    ra_s = [p1[k]["r_ab_sd"] for k, _ in p1_keys]
    ds_m = [p1[k]["ds_ab_mean"] for k, _ in p1_keys]
    bars = axA.bar(xa, ra_m, yerr=ra_s, capsize=2.5, width=0.58, color=["#c62828", "#78909c", "#546e7a", "#2e7d32", "#1565c0", "#0d47a1"])
    axA.axhline(0.60, color="#333333", ls="--", lw=0.8)
    axA.axhline(0.0, color="#78909c", lw=0.6)
    for b, ds in zip(bars, ds_m):
        y_txt = b.get_height() + (0.08 if b.get_height() >= 0 else -0.14)
        axA.text(b.get_x() + b.get_width() / 2.0, y_txt, f"D/S={ds:.2f}", ha="center", va="bottom", fontsize=6.4)
    axA.set_xticks(xa)
    axA.set_xticklabels([lbl for _, lbl in p1_keys], fontsize=7.0)
    axA.set_ylim(-0.85, 0.80)
    axA.set_ylabel("Alpha/beta r vs. PROTO")
    axA.set_title("A. Deconfounding R3b->R5 (S/M compact vs. D geometry)", fontweight="bold")

    # Panel B: Full 3-layer macaque passive cables (unipolar)
    axB = axes[0, 1]
    p2 = payload["part2_macaque_3layer_passive_cables"]["results"]
    presets = ["V1_macaque", "V4_IT_macaque", "dlPFC_macaque"]
    targets = ["T_somatic_all", "T_biophys_split", "T_apical_excit_sst"]
    xb = np.arange(len(presets))
    bw = 0.25
    colors_b = ["#1565c0", "#ef6c00", "#6a1b9a"]
    labels_b = ["Somatic all", "Biophys split", "Apical AMPA+SST"]
    for ti, (tname, col, lbl) in enumerate(zip(targets, colors_b, labels_b)):
        ym = [p2[f"{pr}__{tname}__unipolar_inf"]["r_ab_mean"] for pr in presets]
        ys = [p2[f"{pr}__{tname}__unipolar_inf"]["r_ab_sd"] for pr in presets]
        axB.bar(xb + (ti - 1) * bw, ym, yerr=ys, capsize=2.0, width=bw, color=col, label=lbl)
    axB.axhline(0.60, color="#333333", ls="--", lw=0.8)
    axB.axhline(0.0, color="#78909c", lw=0.6)
    axB.set_xticks(xb)
    axB.set_xticklabels(["V1\n(0.25/0.10/0.60)", "V4/IT\n(0.35/0.15/0.80)", "dlPFC\n(0.45/0.15/1.00)"], fontsize=7.2)
    axB.set_ylim(-0.85, 0.75)
    axB.set_ylabel("Alpha/beta r vs. PROTO")
    axB.set_title("B. Full 3-layer macaque passive cables (unipolar)", fontweight="bold")
    axB.legend(frameon=False, fontsize=6.8, loc="upper left")

    # Panel C: Extrinsic afferent sweep on V4_IT_macaque (T_biophys_split)
    axC = axes[1, 0]
    p3 = payload["part3_extrinsic_afferents_v4_cable"]
    alphas = [0.0, 0.25, 0.5, 1.0, 2.0, 4.0]
    for ext_name, col, mk, lbl in (
        ("Ext_Thal_L4_L56", "#2e7d32", "o", "Thalamic L5/6 basal (xi=0)"),
        ("Ext_FB_L1_tuft", "#c62828", "s", "Feedback L1 tuft (xi=0)"),
    ):
        ym = [p3[ext_name]["xi_+0.0"][str(a)]["r_ab_mean"] for a in alphas]
        ys = [p3[ext_name]["xi_+0.0"][str(a)]["r_ab_sd"] for a in alphas]
        axC.errorbar(alphas, ym, yerr=ys, marker=mk, color=col, lw=1.6, capsize=2.5, label=lbl)
    axC.axhline(0.60, color="#333333", ls="--", lw=0.8, label="r = 0.60 threshold")
    axC.axhline(0.0, color="#78909c", lw=0.6)
    axC.set_xlabel("Extrinsic / L5/6 intrinsic 10-30 Hz power ratio")
    axC.set_ylabel("Alpha/beta r vs. PROTO")
    axC.set_title("C. Extrinsic afferents on V4/IT passive cable", fontweight="bold")
    axC.legend(frameon=False, fontsize=6.8, loc="lower right")

    # Panel D: FIR predictor regime dissection (all 24 cells)
    axD = axes[1, 1]
    cells = payload["part4_fir_predictor_dissection"]["fir_24_cell_dissection"]["cells"]
    tgts = ["base_rws_k0", "base_rws_k1", "base_syn_lfp_k0", "base_syn_lfp_k1", "elev_syn_lfp_k0", "elev_syn_lfp_k1"]
    xd = np.arange(len(tgts))
    bwd = 0.25
    by_tp = {(c["target"], c["predictor"]): c["r2_test"] for c in cells}
    axD.bar(xd - bwd, [by_tp[(t, "rates_only")] for t in tgts], width=bwd, color="#455a64", label="Spike-only (rates)")
    axD.bar(xd, [by_tp[(t, "rates_plus_syn")] for t in tgts], width=bwd, color="#1565c0", label="+Syn (k0=recon, k1=causal)")
    axD.bar(xd + bwd, [by_tp[(t, "rates_plus_adapt")] for t in tgts], width=bwd, color="#26a69a", label="+Adapt (delta <= 0.011)")
    axD.set_xticks(xd)
    axD.set_xticklabels(["RWS\nk0", "RWS\nk1", "SynLFP\nk0", "SynLFP\nk1", "1.5x\nk0", "1.5x\nk1"], fontsize=7.0)
    axD.set_ylim(0.0, 1.12)
    axD.set_ylabel("Out-of-sample R2_test")
    axD.set_title("D. FIR predictor dissection (k0 constituent vs. k1 causal)", fontweight="bold")
    axD.legend(frameon=False, fontsize=6.8, loc="upper right")

    fig.suptitle("LANSA Post-v2.9 Audit: Passive-Cable Apical Plausibility & FIR Predictor Dissection", fontsize=10.5, fontweight="bold")
    fig.savefig(OUT_FIG, dpi=220)
    plt.close(fig)


def main() -> int:
    t0 = time.perf_counter()
    payload = run_audit()
    payload["wall_s"] = float(time.perf_counter() - t0)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    make_figure(payload)
    print(
        f"APICAL_PLAUSIBILITY_AUDIT_OK parity_rung0_err={payload['parity_rung0_err']:.3e} "
        f"max_kcl_err={payload['max_cable_kirchhoff_err']:.3e} wall_s={payload['wall_s']:.2f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
