#!/usr/bin/env python3
"""Additive Route A diagnostic replay and figure generator (zero new spiking simulations).

Reads the 65 SHA-256-verified .npz/.json archives, asserts exact parity (< 1e-12) against
sealed results/lansa_nulls/forward_lfp_route_a/summary.json and canonical e2_motif_figure.rws,
computes 5-axis sensitivity + 3-term cross-spectral decompositions, writes
results/lansa_nulls/forward_lfp_route_a/evidence_packet_data.json, and renders 3 PNG figures
under results/lansa_nulls/forward_lfp_route_a/figures/ with text_overlaps() verification.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import e2_motif_figure as mf  # noqa: E402
import e2_motif_similarity as sim  # noqa: E402
import e2_scorer as sc  # noqa: E402
import lansa_forward_lfp_route_a as ra  # noqa: E402
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402

VIS_SCRIPTS = Path("/home/hamm/.gemini/config/skills/match-visual-style/scripts")
if VIS_SCRIPTS.is_dir():
    sys.path.insert(0, str(VIS_SCRIPTS))
    from text_overlaps import text_overlaps  # noqa: E402
else:
    text_overlaps = None

SEALED_SUMMARY = ROOT / "results" / "lansa_nulls" / "forward_lfp_route_a" / "summary.json"
OUT_DATA = ROOT / "results" / "lansa_nulls" / "forward_lfp_route_a" / "evidence_packet_data.json"
FIG_DIR = ROOT / "results" / "lansa_nulls" / "forward_lfp_route_a" / "figures"

B_AB = (sc.F >= 10.0) & (sc.F <= 30.0)
B_GM = (sc.F >= 50.0) & (sc.F <= 150.0)
MID_SEL = (mf.CHANNELS >= -0.2) & (mf.CHANNELS <= 0.0)

Z_PIA_UM = 1100.0
SIGMA_CSF = 1.65
Z_WM_UM = -750.0
SIGMA_WM = 0.15
SIGMA_E_CANON = 0.30
GAMMA_PIA = (SIGMA_E_CANON - SIGMA_CSF) / (SIGMA_E_CANON + SIGMA_CSF)
GAMMA_WM = (SIGMA_E_CANON - SIGMA_WM) / (SIGMA_E_CANON + SIGMA_WM)

EXTRA_PLACEMENTS = {
    "ampa_basal80": {
        "AMPA": np.array([0.80, 0.00, 0.20], dtype=np.float64),
        "GABA_PV": np.array([0.00, 1.00, 0.00], dtype=np.float64),
        "GABA_SST": np.array([0.00, 0.00, 1.00], dtype=np.float64),
    },
    "ampa_apical80": {
        "AMPA": np.array([0.20, 0.00, 0.80], dtype=np.float64),
        "GABA_PV": np.array([0.00, 1.00, 0.00], dtype=np.float64),
        "GABA_SST": np.array([0.00, 0.00, 1.00], dtype=np.float64),
    },
}


def build_image_transfer_kernel(
    freqs_hz: np.ndarray,
    sigma_e: float = SIGMA_E_CANON,
    gamma_pia: float = GAMMA_PIA,
    gamma_wm: float = GAMMA_WM,
    r_lat_um: float = 50.0,
    tau_m_ms: float = 20.0,
) -> np.ndarray:
    """Method-of-images transfer kernel K [21, F, 9] in mV/pA with pia-CSF and WM boundaries."""
    morph = ra.MORPHOLOGIES["M_star_pyramidal"]
    place = ra.PLACEMENTS["distal_apical_tuft"]
    K = np.zeros((ra.Z_CONTACTS_UM.size, freqs_hz.size, 9), dtype=np.complex128)
    itrans_cache = {r: ra.compute_cable_itrans(place[r], freqs_hz, tau_m_ms) for r in ra.RECEPTORS}
    for ci, (u, r) in enumerate(ra.CHANNEL_ORDER):
        zu = morph[u]
        d0 = np.sqrt((ra.Z_CONTACTS_UM[:, None] - zu[None, :]) ** 2 + r_lat_um ** 2)
        dp = np.sqrt((ra.Z_CONTACTS_UM[:, None] - (2.0 * Z_PIA_UM - zu)[None, :]) ** 2 + r_lat_um ** 2)
        dw = np.sqrt((ra.Z_CONTACTS_UM[:, None] - (2.0 * Z_WM_UM - zu)[None, :]) ** 2 + r_lat_um ** 2)
        lead = (1e-3 / (4.0 * np.pi * sigma_e)) * ((1.0 / d0) + gamma_pia / dp + gamma_wm / dw)
        K[:, :, ci] = lead @ itrans_cache[r].T
    return K


def build_aniso_transfer_kernel(
    freqs_hz: np.ndarray,
    sigma_ratio_zr: float = 2.0,
    sigma_e: float = SIGMA_E_CANON,
    r_lat_um: float = 50.0,
    tau_m_ms: float = 20.0,
) -> np.ndarray:
    """Anisotropic extracellular kernel K [21, F, 9] with dist_eff = sqrt(dz^2 + (sigma_z/sigma_r)*r_lat^2)."""
    morph = ra.MORPHOLOGIES["M_star_pyramidal"]
    place = ra.PLACEMENTS["distal_apical_tuft"]
    K = np.zeros((ra.Z_CONTACTS_UM.size, freqs_hz.size, 9), dtype=np.complex128)
    itrans_cache = {r: ra.compute_cable_itrans(place[r], freqs_hz, tau_m_ms) for r in ra.RECEPTORS}
    for ci, (u, r) in enumerate(ra.CHANNEL_ORDER):
        zu = morph[u]
        dist = np.sqrt((ra.Z_CONTACTS_UM[:, None] - zu[None, :]) ** 2 + sigma_ratio_zr * (r_lat_um ** 2))
        lead = 1e-3 / (4.0 * np.pi * sigma_e * dist)
        K[:, :, ci] = lead @ itrans_cache[r].T
    return K


def build_custom_placement_kernel(
    freqs_hz: np.ndarray,
    placement_dict: dict[str, np.ndarray],
    sigma_e: float = SIGMA_E_CANON,
    r_lat_um: float = 50.0,
    tau_m_ms: float = 20.0,
) -> np.ndarray:
    """Transfer kernel [21, F, 9] for a custom placement dictionary on M_star_pyramidal."""
    morph = ra.MORPHOLOGIES["M_star_pyramidal"]
    K = np.zeros((ra.Z_CONTACTS_UM.size, freqs_hz.size, 9), dtype=np.complex128)
    itrans_cache = {r: ra.compute_cable_itrans(placement_dict[r], freqs_hz, tau_m_ms) for r in ra.RECEPTORS}
    for ci, (u, r) in enumerate(ra.CHANNEL_ORDER):
        zu = morph[u]
        dist = np.sqrt((ra.Z_CONTACTS_UM[:, None] - zu[None, :]) ** 2 + r_lat_um ** 2)
        lead = 1e-3 / (4.0 * np.pi * sigma_e * dist)
        K[:, :, ci] = lead @ itrans_cache[r].T
    return K


def _stats(vals: list[float]) -> dict[str, float]:
    a = np.asarray(vals, dtype=np.float64)
    n = a.size
    sd = float(np.std(a, ddof=1)) if n > 1 else 0.0
    return {
        "mean": float(np.mean(a)),
        "sd": sd,
        "sem": float(sd / np.sqrt(n)) if n > 0 else 0.0,
        "min": float(np.min(a)),
        "max": float(np.max(a)),
    }


def _profile_stats(arrs: list[np.ndarray]) -> dict[str, list[float]]:
    mat = np.stack(arrs, axis=0)  # [N, 21]
    n = mat.shape[0]
    sd = np.std(mat, axis=0, ddof=1) if n > 1 else np.zeros(mat.shape[1], dtype=np.float64)
    return {
        "mean": np.mean(mat, axis=0).tolist(),
        "sd": sd.tolist(),
        "sem": (sd / np.sqrt(n)).tolist(),
    }


def _rws_maps(g_nS: np.ndarray, dt_ms: float, rec: dict, K015: np.ndarray, K020: np.ndarray) -> dict:
    ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(ra.MODULES))
    _, F_a = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
    _, F_g = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
    F_lm = 65.0 * F_a - 24.75 * F_g
    F_lp = 65.0 * F_a + 24.75 * F_g
    S_lm = np.einsum("wkfu,wkfv->wfuv", F_lm, F_lm.conj()).mean(axis=0) / float(F_lm.shape[1])
    S_lp = np.einsum("wkfu,wkfv->wfuv", F_lp, F_lp.conj()).mean(axis=0) / float(F_lp.shape[1])
    out = {}
    for lname, S_m in (("Lminus", S_lm), ("Lplus", S_lp)):
        for sname, K_m in (("015", K015), ("020", K020)):
            R = sc.rp_map(S_m, K_m)
            rab, rgm = sc.band_r(R, ra.LANSA_BANDS)
            out[f"{lname}_s{sname}"] = {
                "R": R,
                "r_ab": float(rab),
                "r_gm": float(rgm),
                "r_proto": float(sc.r_proto(R)),
                "mid_gamma": float(R[np.ix_(MID_SEL, B_GM)].mean()),
            }
    return out


def _seq_decomp_metrics(fd: dict) -> dict:
    """Compute band-mean profiles and sequential metrics for P_diag, P_diag+P_within, P_full."""
    P_d = fd["P_diag"]
    P_dw = P_d + fd["P_cross_within"]
    P_f = fd["P_full"]
    out = {}
    for name, P in (("diag", P_d), ("diag_within", P_dw), ("full", P_f)):
        R = P / np.maximum(P.max(axis=0, keepdims=True), 1e-30)
        rab, rgm = sc.band_r(R, ra.LANSA_BANDS)
        out[name] = {
            "r_ab": float(rab),
            "r_gm": float(rgm),
            "mid_gamma": float(R[np.ix_(MID_SEL, B_GM)].mean()),
        }
    ab_full_max = float(np.maximum(P_f[:, B_AB].mean(axis=1).max(), 1e-30))
    gm_full_max = float(np.maximum(P_f[:, B_GM].mean(axis=1).max(), 1e-30))
    out["profiles_norm_by_full_peak"] = {
        "ab_diag": (P_d[:, B_AB].mean(axis=1) / ab_full_max).tolist(),
        "ab_cross_within": (fd["P_cross_within"][:, B_AB].mean(axis=1) / ab_full_max).tolist(),
        "ab_cross_inter": (fd["P_cross_inter"][:, B_AB].mean(axis=1) / ab_full_max).tolist(),
        "ab_full": (P_f[:, B_AB].mean(axis=1) / ab_full_max).tolist(),
        "gm_diag": (P_d[:, B_GM].mean(axis=1) / gm_full_max).tolist(),
        "gm_cross_within": (fd["P_cross_within"][:, B_GM].mean(axis=1) / gm_full_max).tolist(),
        "gm_cross_inter": (fd["P_cross_inter"][:, B_GM].mean(axis=1) / gm_full_max).tolist(),
        "gm_full": (P_f[:, B_GM].mean(axis=1) / gm_full_max).tolist(),
    }
    return out


def compute_packet_data() -> dict:
    sealed = json.loads(SEALED_SUMMARY.read_text(encoding="utf-8"))
    pinned_shas = ra.load_pinned_sha256_map()

    zu = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    K020 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.20 ** 2))

    K_configs = {
        "canonical": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 50.0, 20.0),
        "M_stellate": ra.build_transfer_kernel(sc.F, "M_stellate", "distal_apical_tuft", 0.3, 50.0, 20.0),
        "eph1_planes": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "eph1_planes", 0.3, 50.0, 20.0),
        "rlat_100": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 100.0, 20.0),
        "tau_eff_3p4": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 50.0, 3.4),
        "sigma_e_0p2": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.2, 50.0, 20.0),
        "sigma_e_0p5": ra.build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.5, 50.0, 20.0),
        "ampa_basal80": build_custom_placement_kernel(sc.F, EXTRA_PLACEMENTS["ampa_basal80"]),
        "ampa_apical80": build_custom_placement_kernel(sc.F, EXTRA_PLACEMENTS["ampa_apical80"]),
        "pia_csf_wm_images": build_image_transfer_kernel(sc.F),
        "aniso_sz_sr_2": build_aniso_transfer_kernel(sc.F, sigma_ratio_zr=2.0),
    }

    profile_groups = {"Stage2:Ref", "Stage2:A2_tau3p0_rm", "Stage2:A1_tau4p5_Q40", "Stage2:W1_tau8_matchA1", "T8B:ref"}
    run_list = ra.collect_runs()
    per_group: dict[str, list[dict]] = {}
    rws_parity_err = None

    for cohort, arm, npz_p, json_p in run_list:
        tag = npz_p.stem
        sha = s1.sha256_file(npz_p)
        if tag not in pinned_shas or sha != pinned_shas[tag]:
            raise RuntimeError(f"K2 SHA-256 mismatch for {tag}")
        rec = json.loads(json_p.read_text(encoding="utf-8"))
        with np.load(npz_p) as z:
            g_nS = z["g_nS"].astype(np.float64)
        dt_ms = float(rec["dt_ms"])
        g_9, rev_9 = ra.extract_grouped_conductances(g_nS, rec)
        g_1ms = rws.bin_1ms_post_discard(g_9, dt_ms, 2.0)
        _, F_g = rws.dpss_rfft(g_1ms)

        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_65 = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()) / float(I_65.shape[1])

        gk = f"{cohort}:{arm}"
        if tag == "t8b_ref_n4000_s1_T8":
            x_mf = mf.rws(g_nS, dt_ms, rec, list(ra.MODULES))[int(round(2.0 * 1000.0 / dt_ms)):]
            k_bin = int(round(1.0 / dt_ms))
            x_mf = x_mf[: (x_mf.shape[0] // k_bin) * k_bin].reshape(-1, k_bin, 3).mean(axis=1)
            _, S_mf = mf.cross_spectra(x_mf, 1000.0, 1000)
            R_mf = sc.rp_map(S_mf.mean(axis=0), K015)
            rab_mf, rgm_mf = sc.band_r(R_mf, ra.LANSA_BANDS)
            rws_m_first = _rws_maps(g_nS, dt_ms, rec, K015, K020)["Lminus_s015"]
            rws_parity_err = float(max(
                abs(rab_mf - rws_m_first["r_ab"]),
                abs(rgm_mf - rws_m_first["r_gm"]),
                np.max(np.abs(R_mf - rws_m_first["R"])),
            ))
            if rws_parity_err >= 1e-12:
                raise RuntimeError(f"L- s015 vs canonical mf.rws mismatch: {rws_parity_err}")

        rws_res = _rws_maps(g_nS, dt_ms, rec, K015, K020)

        cfg_res = {}
        canon_fd = None
        for cname, K in K_configs.items():
            fd = ra.forward_power_decomp(S_65, K)
            if cname == "canonical":
                canon_fd = fd
            cfg_res[cname] = {
                "r_ab": fd["r_ab"],
                "r_gm": fd["r_gm"],
                "r_proto": fd["r_proto"],
                "mid_gamma": fd["mid_gamma"],
                "r_ab_diag": fd["r_ab_diag"],
                "r_gm_diag": fd["r_gm_diag"],
                "crossing_2se": fd["crossing_2se"],
                "halves_agree": fd["halves_agree"],
            }
            if cname in ("canonical", "sigma_e_0p2", "sigma_e_0p5"):
                cfg_res[cname]["mean_abs_power"] = float(fd["P_full"].mean())

        vref_res = {}
        for vref in (-70.0, -60.0, -55.0):
            I_v = F_g[:, :, 1:151, :] * (rev_9 - vref)[None, None, None, :]
            S_v = np.einsum("wkfi,wkfj->wfij", I_v, I_v.conj()) / float(I_v.shape[1])
            fd_v = ra.forward_power_decomp(S_v, K_configs["canonical"])
            vref_res[f"vref_{int(vref)}"] = {
                "r_ab": fd_v["r_ab"],
                "r_gm": fd_v["r_gm"],
                "r_proto": fd_v["r_proto"],
                "mid_gamma": fd_v["mid_gamma"],
            }

        row_entry = {
            "tag": tag,
            "configs": cfg_res,
            "vref": vref_res,
            "rws": {
                k: {m: v[m] for m in ("r_ab", "r_gm", "r_proto", "mid_gamma")}
                for k, v in rws_res.items()
            },
        }
        if gk in profile_groups:
            R_can = canon_fd["P_full"] / np.maximum(canon_fd["P_full"].max(axis=0, keepdims=True), 1e-30)
            R_diag = canon_fd["P_diag"] / np.maximum(canon_fd["P_diag"].max(axis=0, keepdims=True), 1e-30)
            row_entry["maps"] = {
                "RouteA_canonical": R_can,
                "RouteA_diag": R_diag,
                "Lminus_s015": rws_res["Lminus_s015"]["R"],
                "Lplus_s015": rws_res["Lplus_s015"]["R"],
            }
            row_entry["decomp"] = _seq_decomp_metrics(canon_fd)
            if gk == "Stage2:Ref":
                S_diag_mean = np.diagonal(S_65.mean(axis=0), axis1=1, axis2=2).real  # [150, 9]
                K_abs2 = np.abs(K_configs["canonical"]) ** 2  # [21, 150, 9]
                P_ch_20 = np.einsum("ci,i->i", K_abs2[:, 19, :], S_diag_mean[19, :])
                P_ch_80 = np.einsum("ci,i->i", K_abs2[:, 79, :], S_diag_mean[79, :])
                ampa_idx = [i for i, (_, r) in enumerate(ra.CHANNEL_ORDER) if r == "AMPA"]
                row_entry["gaba_share_20hz"] = float(1.0 - P_ch_20[ampa_idx].sum() / P_ch_20.sum())
                row_entry["gaba_share_80hz"] = float(1.0 - P_ch_80[ampa_idx].sum() / P_ch_80.sum())
        per_group.setdefault(gk, []).append(row_entry)

    # Parity check against sealed summary.json
    max_parity_err = 0.0
    for gk, grp in per_group.items():
        sg = sealed["groups"][gk]["configs"]["canonical"]
        for m in ("r_ab", "r_gm", "r_proto", "mid_gamma", "r_ab_diag", "r_gm_diag"):
            val = float(np.mean([r["configs"]["canonical"][m] for r in grp]))
            max_parity_err = max(max_parity_err, abs(val - sg[f"mean_{m}"]))
    if max_parity_err >= 1e-12:
        raise RuntimeError(f"Canonical Route A parity mismatch vs summary.json: {max_parity_err}")

    condition_agreement = {}
    for gk, grp in per_group.items():
        n = len(grp)
        entry = {
            "n": n,
            "RouteA_canonical": {
                m: _stats([r["configs"]["canonical"][m] for r in grp])
                for m in ("r_ab", "r_gm", "r_proto", "mid_gamma", "r_ab_diag", "r_gm_diag")
            },
            "RouteA_counts": {
                "crossing_count": int(sum(1 for r in grp if r["configs"]["canonical"]["crossing_2se"])),
                "halves_count": int(sum(1 for r in grp if r["configs"]["canonical"]["halves_agree"])),
            },
        }
        for rk in ("Lminus_s015", "Lplus_s015", "Lminus_s020", "Lplus_s020"):
            entry[rk] = {m: _stats([r["rws"][rk][m] for r in grp]) for m in ("r_ab", "r_gm", "r_proto", "mid_gamma")}
        condition_agreement[gk] = entry

    profiles = {}
    decomp_summary = {}
    for gk in sorted(profile_groups):
        grp = per_group[gk]
        prof_g = {}
        for mname in ("RouteA_canonical", "RouteA_diag", "Lminus_s015", "Lplus_s015"):
            maps = [r["maps"][mname] for r in grp]
            mean_map = np.mean(np.stack(maps, axis=0), axis=0)
            prof_g[mname] = {
                "mean_map_21x150": mean_map.tolist(),
                "ab_profile": _profile_stats([m[:, B_AB].mean(axis=1) for m in maps]),
                "gm_profile": _profile_stats([m[:, B_GM].mean(axis=1) for m in maps]),
            }
        profiles[gk] = prof_g

        d_entry = {}
        for seq_k in ("diag", "diag_within", "full"):
            d_entry[seq_k] = {
                m: _stats([r["decomp"][seq_k][m] for r in grp]) for m in ("r_ab", "r_gm", "mid_gamma")
            }
        p_keys = grp[0]["decomp"]["profiles_norm_by_full_peak"].keys()
        d_entry["profiles_norm_by_full_peak"] = {
            pk: np.mean(np.stack([np.asarray(r["decomp"]["profiles_norm_by_full_peak"][pk]) for r in grp], axis=0), axis=0).tolist()
            for pk in p_keys
        }
        decomp_summary[gk] = d_entry

    sensitivity = {}
    for gk, grp in per_group.items():
        s_entry = {
            "sealed_axes": {},
            "post_seal_diagnostic_axes": {},
        }
        for cname in ("canonical", "M_stellate", "eph1_planes", "rlat_100", "tau_eff_3p4", "sigma_e_0p2", "sigma_e_0p5"):
            s_entry["sealed_axes"][cname] = {
                m: _stats([r["configs"][cname][m] for r in grp]) for m in ("r_ab", "r_gm", "r_proto", "mid_gamma")
            }
        for vk in ("vref_-70", "vref_-60", "vref_-55"):
            s_entry["sealed_axes"][vk] = {
                m: _stats([r["vref"][vk][m] for r in grp]) for m in ("r_ab", "r_gm", "r_proto", "mid_gamma")
            }
        for cname in ("ampa_basal80", "ampa_apical80", "pia_csf_wm_images", "aniso_sz_sr_2"):
            s_entry["post_seal_diagnostic_axes"][cname] = {
                m: _stats([r["configs"][cname][m] for r in grp]) for m in ("r_ab", "r_gm", "r_proto", "mid_gamma")
            }
        if gk == "Stage2:Ref":
            p_c = np.mean([r["configs"]["canonical"]["mean_abs_power"] for r in grp])
            p_02 = np.mean([r["configs"]["sigma_e_0p2"]["mean_abs_power"] for r in grp])
            p_05 = np.mean([r["configs"]["sigma_e_0p5"]["mean_abs_power"] for r in grp])
            s_entry["sigma_e_scaling_check"] = {
                "power_ratio_0p2_over_0p3": float(p_02 / p_c),
                "expected_0p3_over_0p2_sq": float((0.3 / 0.2) ** 2),
                "power_ratio_0p5_over_0p3": float(p_05 / p_c),
                "expected_0p3_over_0p5_sq": float((0.3 / 0.5) ** 2),
                "gaba_diag_share_20hz": _stats([r["gaba_share_20hz"] for r in grp]),
                "gaba_diag_share_80hz": _stats([r["gaba_share_80hz"] for r in grp]),
            }
        sensitivity[gk] = s_entry

    # Kernel geometry at 20 Hz (index 19): pure geometric |K_i(z, 20Hz)|^2 (unit-current)
    K20 = K_configs["canonical"][:, 19, :]  # [21, 9]
    K20_sq = np.abs(K20) ** 2  # [21, 9]
    d_pv_peak = float(K20_sq[:, 7].max())
    kernel_items = {"S_PV": 1, "M_PV": 4, "D_AMPA": 6, "D_PV": 7, "D_SST": 8}
    kernel_geometry = {}
    proto_ab = sc.PROTO[:, B_AB].mean(axis=1)
    proto_gm = sc.PROTO[:, B_GM].mean(axis=1)
    for kname, ci in kernel_items.items():
        prof = K20_sq[:, ci]
        kernel_geometry[kname] = {
            "norm_by_D_PV_peak": (prof / d_pv_peak).tolist(),
            "norm_by_own_peak": (prof / np.maximum(prof.max(), 1e-30)).tolist(),
            "integral_over_contacts": float(prof.sum()),
            "r_vs_proto_ab": float(sim.pearson(prof, proto_ab)),
            "r_vs_proto_gm": float(sim.pearson(prof, proto_gm)),
        }

    payload = {
        "schema": "jomission.route_a_evidence_packet.v1",
        "sealed_summary": "results/lansa_nulls/forward_lfp_route_a/summary.json",
        "parity_checks": {
            "max_abs_diff_vs_sealed_summary": float(max_parity_err),
            "max_abs_diff_Lminus_s015_vs_canonical_mf_rws": float(rws_parity_err),
            "n_runs_verified": sum(len(v) for v in per_group.values()),
        },
        "depths": mf.CHANNELS.tolist(),
        "freqs_hz": sc.F.tolist(),
        "proto": {
            "mean_map_21x150": sc.PROTO.tolist(),
            "ab_profile": proto_ab.tolist(),
            "gm_profile": proto_gm.tolist(),
        },
        "profiles": profiles,
        "condition_agreement": condition_agreement,
        "sensitivity": sensitivity,
        "cross_spectral_decomp": decomp_summary,
        "kernel_geometry_20hz": kernel_geometry,
    }
    s1.assert_all_finite(payload)
    OUT_DATA.parent.mkdir(parents=True, exist_ok=True)
    OUT_DATA.write_text(json.dumps(payload, indent=1, allow_nan=False) + "\n", encoding="utf-8")
    return payload


def _setup_style() -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 8.0,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8.0,
        "xtick.labelsize": 7.0,
        "ytick.labelsize": 7.0,
        "legend.fontsize": 6.8,
        "axes.linewidth": 0.65,
        "xtick.major.width": 0.65,
        "ytick.major.width": 0.65,
        "lines.linewidth": 1.4,
        "pdf.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def _check_overlaps(fig: plt.Figure, name: str) -> None:
    fig.canvas.draw()
    if text_overlaps is not None:
        findings = text_overlaps(fig, pad_pct=0.5)
        if findings:
            print(f"[WARN] text_overlaps in {name}: {findings}")


def render_figures(data: dict) -> list[Path]:
    _setup_style()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    depths = np.asarray(data["depths"], dtype=np.float64)
    freqs = np.asarray(data["freqs_hz"], dtype=np.float64)
    ref_p = data["profiles"]["Stage2:Ref"]
    ref_ag = data["condition_agreement"]["Stage2:Ref"]

    # --- Figure 1: Spectrolaminar Maps & Band Profiles (Stage2:Ref n=10) ---
    fig1 = plt.figure(figsize=(7.2, 5.2), constrained_layout=True)
    gs1 = fig1.add_gridspec(2, 4, height_ratios=[1.05, 1.15])
    map_specs = [
        ("A", "PROTO (11 areas)", np.asarray(data["proto"]["mean_map_21x150"])),
        ("B", "RWS (L-, s=0.15)", np.asarray(ref_p["Lminus_s015"]["mean_map_21x150"])),
        ("C", "L+ (s=0.15)", np.asarray(ref_p["Lplus_s015"]["mean_map_21x150"])),
        ("D", "Route A (dipole)", np.asarray(ref_p["RouteA_canonical"]["mean_map_21x150"])),
    ]
    im = None
    for idx, (letter, title, m21) in enumerate(map_specs):
        ax = fig1.add_subplot(gs1[0, idx])
        im = ax.imshow(
            m21,
            aspect="auto",
            origin="upper",
            extent=[freqs[0], freqs[-1], depths[-1], depths[0]],
            cmap="viridis",
            vmin=0.0,
            vmax=1.0,
        )
        ax.axhline(0.0, color="white", ls="--", lw=0.7, alpha=0.85)
        ax.set_title(title, fontsize=7.8, pad=4)
        ax.set_xlabel("Frequency (Hz)")
        ax.set_xticks([10, 50, 100, 150])
        if idx == 0:
            ax.set_ylabel("Depth rel. L4 (mm-norm)")
        else:
            ax.set_yticklabels([])
        ax.text(-0.02, 1.14, letter, transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="bottom")
    fig1.colorbar(im, ax=fig1.axes[:4], fraction=0.018, pad=0.02, label="Rel. power (P / max_z P)")

    ax_ab = fig1.add_subplot(gs1[1, 0:2])
    ax_gm = fig1.add_subplot(gs1[1, 2:4])
    series = [
        ("Empirical PROTO", "k", "-", np.asarray(data["proto"]["ab_profile"]), None, np.asarray(data["proto"]["gm_profile"]), None),
        (
            f"RWS L- (r={ref_ag['Lminus_s015']['r_ab']['mean']:.2f}/{ref_ag['Lminus_s015']['r_gm']['mean']:.2f})",
            "#1565c0", "-",
            np.asarray(ref_p["Lminus_s015"]["ab_profile"]["mean"]), np.asarray(ref_p["Lminus_s015"]["ab_profile"]["sem"]),
            np.asarray(ref_p["Lminus_s015"]["gm_profile"]["mean"]), np.asarray(ref_p["Lminus_s015"]["gm_profile"]["sem"]),
        ),
        (
            f"L+ s015 (r={ref_ag['Lplus_s015']['r_ab']['mean']:.2f}/{ref_ag['Lplus_s015']['r_gm']['mean']:.2f})",
            "#00acc1", "--",
            np.asarray(ref_p["Lplus_s015"]["ab_profile"]["mean"]), np.asarray(ref_p["Lplus_s015"]["ab_profile"]["sem"]),
            np.asarray(ref_p["Lplus_s015"]["gm_profile"]["mean"]), np.asarray(ref_p["Lplus_s015"]["gm_profile"]["sem"]),
        ),
        (
            f"Route A full (r={ref_ag['RouteA_canonical']['r_ab']['mean']:.2f}/{ref_ag['RouteA_canonical']['r_gm']['mean']:.2f})",
            "#e53935", "-",
            np.asarray(ref_p["RouteA_canonical"]["ab_profile"]["mean"]), np.asarray(ref_p["RouteA_canonical"]["ab_profile"]["sem"]),
            np.asarray(ref_p["RouteA_canonical"]["gm_profile"]["mean"]), np.asarray(ref_p["RouteA_canonical"]["gm_profile"]["sem"]),
        ),
        (
            f"Route A diag (r={ref_ag['RouteA_canonical']['r_ab_diag']['mean']:.2f}/{ref_ag['RouteA_canonical']['r_gm_diag']['mean']:.2f})",
            "#ff9800", ":",
            np.asarray(ref_p["RouteA_diag"]["ab_profile"]["mean"]), np.asarray(ref_p["RouteA_diag"]["ab_profile"]["sem"]),
            np.asarray(ref_p["RouteA_diag"]["gm_profile"]["mean"]), np.asarray(ref_p["RouteA_diag"]["gm_profile"]["sem"]),
        ),
    ]
    for label, col, ls, ab_m, ab_s, gm_m, gm_s in series:
        ax_ab.plot(ab_m, depths, color=col, ls=ls, label=label)
        ax_gm.plot(gm_m, depths, color=col, ls=ls)
        if ab_s is not None:
            ax_ab.fill_betweenx(depths, ab_m - ab_s, ab_m + ab_s, color=col, alpha=0.14)
            ax_gm.fill_betweenx(depths, gm_m - gm_s, gm_m + gm_s, color=col, alpha=0.14)

    for ax, letter, ttl in ((ax_ab, "E", "Alpha-beta (10-30 Hz) mean +/- SEM, n=10"), (ax_gm, "F", "Gamma (50-150 Hz) mean +/- SEM, n=10")):
        ax.invert_yaxis()
        ax.axhline(0.0, color="0.5", ls="--", lw=0.7)
        ax.set_xlim(0.0, 1.04)
        ax.set_xlabel("Relative power (P / max_z P)")
        ax.set_title(ttl, pad=4)
        ax.text(-0.02, 1.11, letter, transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="bottom")
    ax_ab.set_ylabel("Depth rel. L4 (pia top)")
    ax_ab.annotate("D apical (-0.10)", xy=(0.74, -0.10), xytext=(0.42, -0.31),
                   arrowprops=dict(arrowstyle="->", lw=0.7, color="#e53935"), fontsize=6.8, color="#e53935")
    ax_gm.annotate("zero-cross (+0.10)", xy=(0.02, 0.10), xytext=(0.07, 0.21),
                   arrowprops=dict(arrowstyle="->", lw=0.7, color="#e53935"), fontsize=6.8, color="#e53935")
    handles_1, labels_1 = ax_ab.get_legend_handles_labels()
    fig1.legend(handles_1, labels_1, loc="outside lower center", ncol=3, frameon=False, fontsize=6.7)

    p1 = FIG_DIR / "fig1_route_a_spectrolaminar_profiles.png"
    _check_overlaps(fig1, p1.name)
    fig1.savefig(p1, dpi=300)
    plt.close(fig1)

    # --- Figure 2: Condition Agreement Across All 10 Groups ---
    groups_order = [
        "T8B:ref", "T8B:dflat", "T8B:drev", "T8B:rflat", "T8B:rrev",
        "Stage2:Ref", "Stage2:A2_tau3p0_rm", "Stage2:A1_tau4p5_Q40", "Stage2:W1_tau8_matchA1", "EPH1_off:off",
    ]
    short_labels = [
        "T8B:ref\n(n=3)", "dflat\n(n=3)", "drev\n(n=3)", "rflat\n(n=3)", "rrev\n(n=3)",
        "S2:Ref\n(n=10)", "S2:A2\n(n=10)", "S2:A1\n(n=10)", "S2:W1\n(n=10)", "EPH1_off\n(n=10)",
    ]
    x = np.arange(len(groups_order))
    w = 0.26
    fig2, axes2 = plt.subplots(3, 1, figsize=(7.2, 5.8), sharex=True, constrained_layout=True)
    panels2 = [
        ("A", "r_ab", "Alpha-beta correlation (r_ab, mean +/- SD)"),
        ("B", "r_gm", "Gamma correlation (r_gm, mean +/- SD)"),
        ("C", "mid_gamma", "Middle-depth gamma ([-0.2, 0.0], 50-150 Hz, mean +/- SD)"),
    ]
    models2 = [
        ("Lminus_s015", "RWS L- (s=0.15)", "#1565c0", -w),
        ("Lplus_s015", "True-sign L+ (s=0.15)", "#00acc1", 0.0),
        ("RouteA_canonical", "Route A (canonical)", "#e53935", w),
    ]
    for ax, (letter, metric, ttl) in zip(axes2, panels2):
        for mkey, mlabel, col, dx in models2:
            means = [data["condition_agreement"][g][mkey][metric]["mean"] for g in groups_order]
            sds = [data["condition_agreement"][g][mkey][metric]["sd"] for g in groups_order]
            ax.bar(x + dx, means, width=w, color=col, alpha=0.88, label=mlabel if letter == "A" else None)
            ax.errorbar(x + dx, means, yerr=sds, fmt="none", ecolor="0.15", elinewidth=0.75, capsize=1.5)
        ax.axhline(0.0, color="0.4", lw=0.7)
        if metric == "r_ab":
            ax.axhline(0.6, color="0.3", ls="--", lw=0.8)
            ax.set_ylim(-1.05, 1.32)
        elif metric == "r_gm":
            ax.axhline(0.6, color="0.3", ls="--", lw=0.8)
            ax.set_ylim(-1.05, 1.05)
        else:
            ax.axhline(0.335, color="#e53935", ls=":", lw=0.85, label="Route A pure-M ceiling (~0.335)")
            ax.set_ylim(0.0, 0.78)
        ax.axvline(4.5, color="0.75", ls="--", lw=0.7)
        ax.axvline(8.5, color="0.75", ls="--", lw=0.7)
        ax.set_title(ttl, pad=3)
        ax.set_ylabel(metric)
        ax.text(-0.04, 1.04, letter, transform=ax.transAxes, fontsize=9.5, fontweight="bold", va="bottom")
    axes2[0].legend(frameon=False, ncol=3, loc="upper right", fontsize=6.8)
    axes2[2].legend(frameon=False, loc="upper right", fontsize=6.8)
    axes2[2].set_xticks(x)
    axes2[2].set_xticklabels(short_labels, fontsize=6.8)

    p2 = FIG_DIR / "fig2_route_a_condition_agreement.png"
    _check_overlaps(fig2, p2.name)
    fig2.savefig(p2, dpi=300)
    plt.close(fig2)

    # --- Figure 3: 5-Axis Sensitivity, Cross-Spectral Decomposition & Kernel Geometry ---
    fig3 = plt.figure(figsize=(7.2, 5.2), constrained_layout=True)
    gs3 = fig3.add_gridspec(1, 3, width_ratios=[1.25, 1.0, 1.0])
    ax_s = fig3.add_subplot(gs3[0, 0])
    ax_c = fig3.add_subplot(gs3[0, 1])
    ax_k = fig3.add_subplot(gs3[0, 2])

    s_ref = data["sensitivity"]["Stage2:Ref"]
    axis_rows = [
        ("Canonical", s_ref["sealed_axes"]["canonical"]),
        ("M_stellate (morph)", s_ref["sealed_axes"]["M_stellate"]),
        ("eph1_planes (place)", s_ref["sealed_axes"]["eph1_planes"]),
        ("AMPA [0.8,0,0.2] *", s_ref["post_seal_diagnostic_axes"]["ampa_basal80"]),
        ("AMPA [0.2,0,0.8] *", s_ref["post_seal_diagnostic_axes"]["ampa_apical80"]),
        ("V_ref -70 mV", s_ref["sealed_axes"]["vref_-70"]),
        ("V_ref -55 mV", s_ref["sealed_axes"]["vref_-55"]),
        ("tau_eff 3.4 ms", s_ref["sealed_axes"]["tau_eff_3p4"]),
        ("r_lat 100 um", s_ref["sealed_axes"]["rlat_100"]),
        ("sigma_e 0.2/0.5", s_ref["sealed_axes"]["sigma_e_0p2"]),
        ("pia-CSF/WM img *", s_ref["post_seal_diagnostic_axes"]["pia_csf_wm_images"]),
        ("aniso sz/sr=2 *", s_ref["post_seal_diagnostic_axes"]["aniso_sz_sr_2"]),
    ]
    y_pos = np.arange(len(axis_rows))
    rab_vals = [r[1]["r_ab"]["mean"] for r in axis_rows]
    rgm_vals = [r[1]["r_gm"]["mean"] for r in axis_rows]
    ax_s.axvline(0.0, color="0.5", lw=0.7)
    ax_s.scatter(rab_vals, y_pos - 0.14, color="#1565c0", s=24, label="r_ab", zorder=3)
    ax_s.scatter(rgm_vals, y_pos + 0.14, color="#e53935", marker="s", s=22, label="r_gm", zorder=3)
    for yp, ra_v, rg_v in zip(y_pos, rab_vals, rgm_vals):
        ax_s.plot([0, ra_v], [yp - 0.14, yp - 0.14], color="#1565c0", lw=0.8, alpha=0.5)
        ax_s.plot([0, rg_v], [yp + 0.14, yp + 0.14], color="#e53935", lw=0.8, alpha=0.5)
    ax_s.set_yticks(y_pos)
    ax_s.set_yticklabels([r[0] for r in axis_rows], fontsize=6.7)
    ax_s.invert_yaxis()
    ax_s.set_xlim(-0.15, 0.42)
    ax_s.set_xlabel("Correlation vs PROTO (* post-seal diag.)")
    ax_s.set_title("Stage2:Ref 5-axis sensitivity", pad=4)
    ax_s.legend(frameon=False, loc="lower right", fontsize=6.5)
    ax_s.text(-0.08, 1.04, "A", transform=ax_s.transAxes, fontsize=9.5, fontweight="bold", va="bottom")

    cd = data["cross_spectral_decomp"]["Stage2:Ref"]
    cp = cd["profiles_norm_by_full_peak"]
    ax_c.plot(cp["ab_diag"], depths, color="#ff9800", ls="--", label=f"diag (r={cd['diag']['r_ab']['mean']:.2f})")
    ax_c.plot(cp["ab_cross_within"], depths, color="#00acc1", ls="-.", label="cross_within")
    ax_c.plot(cp["ab_cross_inter"], depths, color="#8e24aa", ls=":", label="cross_inter")
    ax_c.plot(cp["ab_full"], depths, color="#1565c0", lw=1.6, label=f"full (r={cd['full']['r_ab']['mean']:.2f})")
    ax_c.axvline(0.0, color="0.5", lw=0.6)
    ax_c.axhline(0.0, color="0.6", ls="--", lw=0.6)
    ax_c.invert_yaxis()
    ax_c.set_xlim(-0.35, 1.05)
    ax_c.set_xlabel("10-30 Hz power / max_z P_full")
    ax_c.set_ylabel("Depth rel. L4")
    ax_c.set_title("Cross-spectral decomp (Ref)", pad=4)
    ax_c.legend(frameon=False, loc="lower left", fontsize=6.3)
    ax_c.text(-0.06, 1.04, "B", transform=ax_c.transAxes, fontsize=9.5, fontweight="bold", va="bottom")

    kg = data["kernel_geometry_20hz"]
    k_lines = [
        ("S_PV", "#ff9800", "--", f"S_PV"),
        ("M_PV", "#00acc1", "-.", f"M_PV"),
        ("D_PV", "#1565c0", "-", f"D_PV (r={kg['D_PV']['r_vs_proto_ab']:.2f})"),
        ("D_SST", "#e53935", "-", f"D_SST (r={kg['D_SST']['r_vs_proto_ab']:.2f})"),
        ("D_AMPA", "k", ":", f"D_AMPA (11.7x wk)"),
    ]
    for kkey, col, ls, lbl in k_lines:
        ax_k.plot(kg[kkey]["norm_by_D_PV_peak"], depths, color=col, ls=ls, label=lbl)
    ax_k.axhline(0.0, color="0.6", ls="--", lw=0.6)
    ax_k.invert_yaxis()
    ax_k.set_xlim(-0.02, 1.18)
    ax_k.set_xlabel("|K_i(z, 20Hz)|^2 / D_PV pk")
    ax_k.set_title("20 Hz kernel footprint", pad=4)
    ax_k.legend(frameon=False, loc="upper right", fontsize=6.2)
    ax_k.text(-0.06, 1.04, "C", transform=ax_k.transAxes, fontsize=9.5, fontweight="bold", va="bottom")

    p3 = FIG_DIR / "fig3_route_a_sensitivity_and_cross_decomp.png"
    _check_overlaps(fig3, p3.name)
    fig3.savefig(p3, dpi=300)
    plt.close(fig3)
    return [p1, p2, p3]


def main() -> None:
    data = compute_packet_data()
    figs = render_figures(data)
    print(f"Wrote {OUT_DATA} and {len(figs)} figures: {[f.name for f in figs]}")


if __name__ == "__main__":
    main()
