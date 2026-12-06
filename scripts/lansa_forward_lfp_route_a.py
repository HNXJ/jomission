#!/usr/bin/env python3
"""Forward-LFP Population-Kernel Replay (Route A, SEAL_FORWARD_LFP_ROUTE_A.md).

Zero new spiking simulations. Reads 65 pinned 0.1 ms .npz/.json archives (15 T8B, 40 Stage 2,
10 EPH-1 off), verifies K2 SHA-256s against canonical pinned hashes, preserves the full 9x9
cross-spectral matrix across 3 modules x 3 receptors (grouping gaba + gaba_pve in 12-column
Stage 2 A1/A2 runs), projects through exact 3-compartment Kirchhoff-conserving passive RC
pyramidal cables + quasi-static volume conduction, compares side-by-side against L- and L+
(sigma = 0.15, 0.20), and decomposes sensitivity across V_ref, morphology, placement, and projection.
"""
from __future__ import annotations

import json
import re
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

OUT_JSON = ROOT / "results" / "lansa_nulls" / "forward_lfp_route_a" / "summary.json"
OUT_RECEIPT = ROOT / "docs" / "receipts" / "forward_lfp_route_a_2026-12-06.md"

MODULES = ("S", "M", "D")
RECEPTORS = ("AMPA", "GABA_PV", "GABA_SST")
CHANNEL_ORDER = tuple((u, r) for u in MODULES for r in RECEPTORS)
LANSA_BANDS = ((10.0, 30.0), (50.0, 150.0))
T_UM = 1750.0
Z_CONTACTS_UM = -mf.CHANNELS * T_UM  # pia-positive um, matching eph1.py convention
K015_DEPTH = {"S": -0.4, "M": 0.0, "D": 0.3}

# 3-compartment passive RC pyramidal cable parameters
C_TOT_PF = 200.0
COMP_FRAC = np.array([0.35, 0.25, 0.40], dtype=np.float64)  # basal, soma, apical
G_AX_NS = 50.0

MORPHOLOGIES = {
    "M_star_pyramidal": {
        "S": np.array([660.0, 700.0, 860.0], dtype=np.float64),
        "M": np.array([-40.0, 0.0, 180.0], dtype=np.float64),
        "D": np.array([-575.0, -525.0, 150.0], dtype=np.float64),
    },
    "M_stellate": {
        "S": np.array([660.0, 700.0, 860.0], dtype=np.float64),
        "M": np.array([-20.0, 0.0, 27.0], dtype=np.float64),
        "D": np.array([-575.0, -525.0, 150.0], dtype=np.float64),
    },
}

PLACEMENTS = {
    "distal_apical_tuft": {
        "AMPA": np.array([0.50, 0.00, 0.50], dtype=np.float64),
        "GABA_PV": np.array([0.00, 1.00, 0.00], dtype=np.float64),
        "GABA_SST": np.array([0.00, 0.00, 1.00], dtype=np.float64),
    },
    "eph1_planes": {
        "AMPA": np.array([0.70, 0.00, 0.30], dtype=np.float64),
        "GABA_PV": np.array([0.88, 0.12, 0.00], dtype=np.float64),
        "GABA_SST": np.array([0.50, 0.00, 0.50], dtype=np.float64),
    },
}


def compute_cable_itrans(w_syn: np.ndarray, freqs_hz: np.ndarray, tau_m_ms: float) -> np.ndarray:
    """Solve 3-compartment passive RC cable Kirchhoff currents [F, 3] for unit input w_syn.

    Units: C_comp in pF, tau_m in ms -> g_comp = C_comp / tau_m in nS;
    omega in rad/ms -> omega * C_comp_pF in nS (1e-12 * 1e3 = 1e-9 S = nS).
    """
    c_comp_pF = C_TOT_PF * COMP_FRAC  # pF
    g_comp_nS = c_comp_pF / tau_m_ms  # nS
    omega_rad_ms = 2.0 * np.pi * freqs_hz * 1e-3

    out = np.zeros((freqs_hz.size, 3), dtype=np.complex128)
    for fi, om in enumerate(omega_rad_ms):
        y_m = g_comp_nS + 1j * om * c_comp_pF  # nS
        Y = np.array([
            [y_m[0] + G_AX_NS, -G_AX_NS, 0.0],
            [-G_AX_NS, y_m[1] + 2.0 * G_AX_NS, -G_AX_NS],
            [0.0, -G_AX_NS, y_m[2] + G_AX_NS],
        ], dtype=np.complex128)
        V = np.linalg.solve(Y, w_syn.astype(np.complex128))
        out[fi] = y_m * V - w_syn
    return out


def build_transfer_kernel(
    freqs_hz: np.ndarray,
    morphology: str = "M_star_pyramidal",
    placement: str = "distal_apical_tuft",
    sigma_e: float = 0.3,
    r_lat_um: float = 50.0,
    tau_m_ms: float = 20.0,
) -> np.ndarray:
    """Return complex transfer kernel K [21, F, 9] in mV / pA."""
    morph = MORPHOLOGIES[morphology]
    place = PLACEMENTS[placement]
    K = np.zeros((Z_CONTACTS_UM.size, freqs_hz.size, 9), dtype=np.complex128)
    itrans_cache = {r: compute_cable_itrans(place[r], freqs_hz, tau_m_ms) for r in RECEPTORS}
    for ci, (u, r) in enumerate(CHANNEL_ORDER):
        zu = morph[u]  # [3] um
        dist_um = np.sqrt((Z_CONTACTS_UM[:, None] - zu[None, :]) ** 2 + r_lat_um ** 2)  # [21, 3]
        # 1 pA / (S/m * um) = 1e-6 V = 1e-3 mV
        lead_mV_per_pA = 1e-3 / (4.0 * np.pi * sigma_e * dist_um)
        K[:, :, ci] = lead_mV_per_pA @ itrans_cache[r].T  # [21, F]
    return K


def extract_grouped_conductances(g_nS: np.ndarray, rec: dict) -> tuple[np.ndarray, np.ndarray]:
    """Dynamically parse 9- or 12-col g_columns and group gaba+gaba_pve into 9 channels."""
    cols = rec["g_columns"]
    rev = np.asarray(rec["g_reversal_mV"], dtype=np.float64)
    if g_nS.ndim != 2 or g_nS.shape[1] != len(cols) or rev.size != len(cols):
        raise RuntimeError(f"g_nS shape {g_nS.shape} mismatches g_columns ({len(cols)}) or rev ({rev.size})")
    g_out = np.zeros((g_nS.shape[0], 9), dtype=np.float64)
    rev_out = np.zeros(9, dtype=np.float64)
    for ci, (u, r) in enumerate(CHANNEL_ORDER):
        if r == "AMPA":
            idxs = [i for i, (cu, cr) in enumerate(cols) if cu == u and cr == "ampa"]
            rev_out[ci] = 0.0
        elif r == "GABA_PV":
            idxs = [i for i, (cu, cr) in enumerate(cols) if cu == u and cr in ("gaba", "gaba_pve")]
            rev_out[ci] = -80.0
        else:
            idxs = [i for i, (cu, cr) in enumerate(cols) if cu == u and cr == "gaba_sst"]
            rev_out[ci] = -80.0
        if not idxs:
            raise RuntimeError(f"Missing columns for ({u}, {r}) in {cols}")
        for idx in idxs:
            if abs(rev[idx] - rev_out[ci]) > 1e-9:
                raise RuntimeError(f"Reversal mismatch for {cols[idx]}: {rev[idx]} vs {rev_out[ci]}")
        g_out[:, ci] = g_nS[:, idxs].sum(axis=1)
    return g_out, rev_out


def forward_power_decomp(S_9: np.ndarray, K: np.ndarray) -> dict:
    """S_9 [W, 150, 9, 9], K [21, 150, 9] -> P_full = P_diag + P_cross_within + P_cross_inter."""
    W = S_9.shape[0]
    P_win = np.einsum("cfi,wfij,cfj->wcf", K, S_9, K.conj()).real  # [W, 21, 150]
    S_mean = S_9.mean(axis=0)  # [150, 9, 9]
    P_full = P_win.mean(axis=0)  # [21, 150]

    idx9 = np.arange(9)
    S_diag = np.zeros_like(S_mean)
    S_diag[:, idx9, idx9] = S_mean[:, idx9, idx9]
    P_diag = np.einsum("cfi,fij,cfj->cf", K, S_diag, K.conj()).real

    within_mask = np.zeros((9, 9), dtype=bool)
    for b in range(3):
        sl = slice(3 * b, 3 * (b + 1))
        within_mask[sl, sl] = True
    within_mask[idx9, idx9] = False
    S_within = S_mean * within_mask[None, :, :]
    P_cross_within = np.einsum("cfi,fij,cfj->cf", K, S_within, K.conj()).real

    inter_mask = ~within_mask
    inter_mask[idx9, idx9] = False
    S_inter = S_mean * inter_mask[None, :, :]
    P_cross_inter = np.einsum("cfi,fij,cfj->cf", K, S_inter, K.conj()).real

    R_full = P_full / np.maximum(P_full.max(axis=0, keepdims=True), 1e-30)
    R_diag = P_diag / np.maximum(P_diag.max(axis=0, keepdims=True), 1e-30)
    r_ab, r_gm = sc.band_r(R_full, LANSA_BANDS)
    r_ab_diag, r_gm_diag = sc.band_r(R_diag, LANSA_BANDS)
    r_proto = sc.r_proto(R_full)

    b10_30 = (sc.F >= 10.0) & (sc.F <= 30.0)
    b50_150 = (sc.F >= 50.0) & (sc.F <= 150.0)
    r_ab_raw = float(sim.pearson(P_full[:, b10_30].mean(axis=1), sc.PROTO[:, b10_30].mean(axis=1)))
    r_gm_raw = float(sim.pearson(P_full[:, b50_150].mean(axis=1), sc.PROTO[:, b50_150].mean(axis=1)))
    mid_sel = (mf.CHANNELS >= -0.2) & (mf.CHANNELS <= 0.0)
    mid_gamma = float(R_full[np.ix_(mid_sel, b50_150)].mean())

    # LOO jackknife SE for crossing_2se (matching e2_motif_figure.py:115-118)
    P_loo = (P_win.sum(axis=0, keepdims=True) - P_win) / float(W - 1)
    R_loo = P_loo / np.maximum(P_loo.max(axis=1, keepdims=True), 1e-30)
    diff_loo = R_loo[:, :, b10_30].mean(axis=2) - R_loo[:, :, b50_150].mean(axis=2)  # [W, 21]
    diff_full = R_full[:, b10_30].mean(axis=1) - R_full[:, b50_150].mean(axis=1)
    se = np.sqrt((W - 1) / float(W) * ((diff_loo - diff_loo.mean(axis=0, keepdims=True)) ** 2).sum(axis=0))
    crossing_2se = bool(diff_full[0] < -2.0 * se[0] and diff_full[-1] > 2.0 * se[-1])

    # Halves agreement (W//2 vs W - W//2, LOO jackknife SE on r_proto matching e2_scorer.py:145-163)
    def _half_r_se(Ph: np.ndarray) -> tuple[float, float]:
        nw = Ph.shape[0]
        Pm = Ph.mean(axis=0)
        Rh = Pm / np.maximum(Pm.max(axis=0, keepdims=True), 1e-30)
        rp = sc.r_proto(Rh)
        Pl = (Ph.sum(axis=0, keepdims=True) - Ph) / float(nw - 1)
        Rl = Pl / np.maximum(Pl.max(axis=1, keepdims=True), 1e-30)
        rps = np.array([sc.r_proto(Rl[i]) for i in range(nw)], dtype=np.float64)
        se_h = float(np.sqrt((nw - 1) / float(nw) * ((rps - rps.mean()) ** 2).sum()))
        return float(rp), se_h

    r1, se1 = _half_r_se(P_win[: W // 2])
    r2, se2 = _half_r_se(P_win[W // 2 :])
    halves_agree = bool(abs(r1 - r2) <= 2.0 * np.sqrt(se1 ** 2 + se2 ** 2))

    return {
        "P_full": P_full,
        "P_diag": P_diag,
        "P_cross_within": P_cross_within,
        "P_cross_inter": P_cross_inter,
        "r_ab": float(r_ab),
        "r_gm": float(r_gm),
        "r_proto": float(r_proto),
        "mid_gamma": mid_gamma,
        "r_ab_raw": r_ab_raw,
        "r_gm_raw": r_gm_raw,
        "r_ab_diag": float(r_ab_diag),
        "r_gm_diag": float(r_gm_diag),
        "crossing_2se": crossing_2se,
        "halves_agree": halves_agree,
    }


def _rws_metrics(g_nS: np.ndarray, dt_ms: float, rec: dict, K015: np.ndarray, K020: np.ndarray) -> dict:
    """Compute canonical 6-ms-shifted L- and L+ metrics at sigma=0.15 and 0.20."""
    ga, gg = rws.extract_ampa_gaba(g_nS, dt_ms, rec, list(MODULES))
    _, F_a = rws.dpss_rfft(rws.bin_1ms_post_discard(ga, dt_ms, 2.0))
    _, F_g = rws.dpss_rfft(rws.bin_1ms_post_discard(gg, dt_ms, 2.0))
    F_lm = 65.0 * F_a - 24.75 * F_g
    F_lp = 65.0 * F_a + 24.75 * F_g
    S_lm = np.einsum("wkfu,wkfv->wfuv", F_lm, F_lm.conj()).mean(axis=0) / float(F_lm.shape[1])
    S_lp = np.einsum("wkfu,wkfv->wfuv", F_lp, F_lp.conj()).mean(axis=0) / float(F_lp.shape[1])

    out = {}
    mid_sel = (mf.CHANNELS >= -0.2) & (mf.CHANNELS <= 0.0)
    b50_150 = (sc.F >= 50.0) & (sc.F <= 150.0)
    for lname, S_m in (("Lminus", S_lm), ("Lplus", S_lp)):
        for sname, K_m in (("015", K015), ("020", K020)):
            R = sc.rp_map(S_m, K_m)
            rab, rgm = sc.band_r(R, LANSA_BANDS)
            out[f"{lname}_s{sname}"] = {
                "r_ab": float(rab),
                "r_gm": float(rgm),
                "r_proto": float(sc.r_proto(R)),
                "mid_gamma": float(R[np.ix_(mid_sel, b50_150)].mean()),
            }
    return out


def k1_synthetic_checks() -> dict:
    """Non-vacuous K1a-K1d controls including 12-col grouping & capacitive rolloff."""
    K = build_transfer_kernel(sc.F)
    # K1a: apical sink / somatic source polarity
    it_ap = compute_cable_itrans(np.array([0.0, 0.0, 1.0]), np.array([20.0]), 20.0)[0]
    k_ap = (1e-3 / (4.0 * np.pi * 0.3 * np.sqrt((Z_CONTACTS_UM[:, None] - MORPHOLOGIES["M_star_pyramidal"]["M"][None, :]) ** 2 + 50.0 ** 2))) @ it_ap
    k1a_ok = bool(k_ap[0].real < 0.0 and k_ap[-1].real > 0.0)

    # K1b: zero-offset monopole null
    z_zero = np.array([0.0, 0.0, 0.0])
    lead_zero = 1e-3 / (4.0 * np.pi * 0.3 * np.sqrt((Z_CONTACTS_UM[:, None] - z_zero[None, :]) ** 2 + 50.0 ** 2))
    k1b_err = float(np.max(np.abs(lead_zero @ it_ap)))

    # K1c & K1d: phase-shuffle cross null & exact algebraic identity on complex Hermitian S_9x9
    rng = np.random.default_rng(2026)
    A = rng.standard_normal((6, 150, 9, 9)) + 1j * rng.standard_normal((6, 150, 9, 9))
    S = np.einsum("wfui,wfvi->wfuv", A, A.conj())
    fd = forward_power_decomp(S, K)
    decomp_err = float(np.max(np.abs(fd["P_full"] - (fd["P_diag"] + fd["P_cross_within"] + fd["P_cross_inter"]))))
    cross_mag = float(np.max(np.abs(fd["P_cross_within"] + fd["P_cross_inter"])))

    S_diag_win = np.zeros_like(S)
    idx9 = np.arange(9)
    S_diag_win[:, :, idx9, idx9] = S[:, :, idx9, idx9]
    fd_shuf = forward_power_decomp(S_diag_win, K)
    shuf_cross_err = float(np.max(np.abs(fd_shuf["P_cross_within"] + fd_shuf["P_cross_inter"])))

    # 12-col gaba_pve grouping check
    rec12 = {
        "g_columns": [
            ["S", "ampa"], ["S", "gaba"], ["S", "gaba_sst"], ["S", "gaba_pve"],
            ["M", "ampa"], ["M", "gaba"], ["M", "gaba_sst"], ["M", "gaba_pve"],
            ["D", "ampa"], ["D", "gaba"], ["D", "gaba_sst"], ["D", "gaba_pve"],
        ],
        "g_reversal_mV": [0.0, -80.0, -80.0, -80.0] * 3,
    }
    g12 = np.ones((4, 12), dtype=np.float64)
    g12[:, 5] = 2.0
    g12[:, 7] = 3.0
    g9, _ = extract_grouped_conductances(g12, rec12)
    grp_err = float(np.max(np.abs(g9[:, 4] - 5.0)))

    # V_ref = -55 mV vs -65 mV ratio check
    r_gaba = abs(-80.0 - (-55.0)) / abs(-80.0 - (-65.0))
    r_ampa = abs(0.0 - (-55.0)) / abs(0.0 - (-65.0))

    # Uniform sigma_e invariance
    K_s02 = build_transfer_kernel(sc.F, sigma_e=0.2)
    K_s05 = build_transfer_kernel(sc.F, sigma_e=0.5)
    fd02 = forward_power_decomp(S, K_s02)
    fd05 = forward_power_decomp(S, K_s05)
    sigma_norm_err = max(abs(fd02["r_ab"] - fd05["r_ab"]), abs(fd02["r_gm"] - fd05["r_gm"]))

    ok = bool(
        k1a_ok
        and k1b_err < 1e-12
        and cross_mag > 1e-15
        and decomp_err < 1e-12 * max(cross_mag, 1.0)
        and shuf_cross_err < 1e-12
        and grp_err < 1e-12
        and abs(r_gaba - 5.0 / 3.0) < 1e-12
        and abs(r_ampa - 55.0 / 65.0) < 1e-12
        and sigma_norm_err < 1e-12
    )
    return {
        "ok": ok,
        "k1a_apical_sup_neg_deep_pos": k1a_ok,
        "k1b_monopole_max_err": k1b_err,
        "k1c_shuf_cross_max_err": shuf_cross_err,
        "k1d_decomp_max_err": decomp_err,
        "k1d_cross_max_abs": cross_mag,
        "k1d_group12_err": grp_err,
        "vref_m55_gaba_ratio": float(r_gaba),
        "vref_m55_ampa_ratio": float(r_ampa),
        "sigma_e_norm_invariance_err": float(sigma_norm_err),
    }


def load_pinned_sha256_map() -> dict[str, str]:
    """Load canonical pinned SHA-256 hashes for all 65 saved .npz files."""
    pinned: dict[str, str] = {}
    # 1. T8B (15 runs) from SEAL_NULL_POISSON.md
    np_md = (ROOT / "docs" / "laminar_motif" / "SEAL_NULL_POISSON.md").read_text(encoding="utf-8")
    for m in re.finditer(r"\|\s*\d+\s*\|\s*(t8b_\S+)\s*\|\s*([0-9a-f]{64})\s*\|", np_md):
        pinned[m.group(1)] = m.group(2)
    # 2. Stage 2 (40 runs) from stage2_summary.json
    s2_sum = json.loads((ROOT / "results" / "pve_kin_1b" / "stage2_summary.json").read_text(encoding="utf-8"))
    for arm_d in s2_sum["arms"].values():
        for r in arm_d["runs"]:
            pinned[r["tag"]] = r["npz_sha256"]
    # 3. EPH-1 off (10 runs) from herrera_spikes/summary.json
    hs = json.loads((ROOT / "results" / "lansa_nulls" / "herrera_spikes" / "summary.json").read_text(encoding="utf-8"))
    for r in hs["eph1_off_runs"]:
        pinned[r["tag"]] = r["npz_sha256"]
    return pinned


def collect_runs() -> list[tuple[str, str, Path, Path]]:
    """Return (cohort, arm, npz_path, json_path) for all 65 saved runs."""
    runs: list[tuple[str, str, Path, Path]] = []
    for arm in ("ref", "dflat", "drev", "rflat", "rrev"):
        for seed in (1, 2, 3):
            tag = f"t8b_{arm}_n4000_s{seed}_T8"
            runs.append(("T8B", arm, ROOT / "results" / "laminar_e2" / f"{tag}.npz", ROOT / "results" / "laminar_e2" / f"{tag}.json"))
    for arm in ("Ref", "A2_tau3p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1"):
        for seed in range(11, 21):
            tag = f"pve_kin1b_s2_{arm}_s{seed}"
            runs.append(("Stage2", arm, ROOT / "outputs" / "pve_kin_1b_stage2" / f"{tag}.npz", ROOT / "outputs" / "pve_kin_1b_stage2" / f"{tag}.json"))
    for seed in range(1, 11):
        tag = f"eph1_off_n4000_s{seed}_T8"
        runs.append(("EPH1_off", "off", ROOT / "results" / "laminar_e2" / f"{tag}.npz", ROOT / "results" / "laminar_e2" / f"{tag}.json"))
    return runs


def classify_route_a_outcome(summary_groups: dict) -> dict:
    """Classify Route A vs L-/L+ (sigma=0.15) per SEAL_FORWARD_LFP_ROUTE_A.md."""
    max_abs_delta = 0.0
    verdict_flip = False
    for gk, g in summary_groups.items():
        ca = g["configs"]["canonical"]
        check_06 = gk in ("Stage2:Ref", "Stage2:A1_tau4p5_Q40", "Stage2:A2_tau3p0_rm")
        check_sign = gk.startswith(("T8B:", "Stage2:"))
        for rname in ("Lminus_s015", "Lplus_s015"):
            rw = g["rws"][rname]
            for metric in ("r_ab", "r_gm"):
                va = ca[f"mean_{metric}"]
                vr = rw[f"mean_{metric}"]
                max_abs_delta = max(max_abs_delta, abs(va - vr))
                if check_06 and (va >= sc.R_MIN) != (vr >= sc.R_MIN):
                    verdict_flip = True
                if check_sign and (va >= 0.0) != (vr >= 0.0):
                    verdict_flip = True
    if verdict_flip:
        label = "OBSERVATION_MODEL_SENSITIVE"
    elif max_abs_delta >= 0.10:
        label = "PARTIAL_READOUT_SHIFT"
    else:
        label = "ROBUST_ACROSS_FORWARD_MODEL"
    return {"classification": label, "verdict_or_sign_flip": verdict_flip, "max_abs_delta_vs_rws_015": float(max_abs_delta)}


def main() -> None:
    k1 = k1_synthetic_checks()
    if not k1["ok"]:
        raise RuntimeError(f"K1 synthetic check failed: {k1}")

    pinned_shas = load_pinned_sha256_map()
    zu = np.array([K015_DEPTH[u] for u in MODULES], dtype=np.float64)
    K015 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.15 ** 2))
    K020 = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2.0 * 0.20 ** 2))

    configs = {
        "canonical": build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 50.0, 20.0),
        "M_stellate": build_transfer_kernel(sc.F, "M_stellate", "distal_apical_tuft", 0.3, 50.0, 20.0),
        "eph1_planes": build_transfer_kernel(sc.F, "M_star_pyramidal", "eph1_planes", 0.3, 50.0, 20.0),
        "rlat_100": build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 100.0, 20.0),
        "tau_eff_3p4": build_transfer_kernel(sc.F, "M_star_pyramidal", "distal_apical_tuft", 0.3, 50.0, 3.4),
    }

    run_list = collect_runs()
    rows: list[dict] = []
    for cohort, arm, npz_p, json_p in run_list:
        if not npz_p.is_file() or not json_p.is_file():
            raise FileNotFoundError(f"Missing {npz_p} or {json_p}")
        tag = npz_p.stem
        sha = s1.sha256_file(npz_p)
        if tag not in pinned_shas or sha != pinned_shas[tag]:
            raise RuntimeError(f"K2 SHA-256 mismatch for {tag}: actual={sha}, pinned={pinned_shas.get(tag)}")

        rec = json.loads(json_p.read_text(encoding="utf-8"))
        with np.load(npz_p) as z:
            g_nS = z["g_nS"].astype(np.float64)
        dt_ms = float(rec["dt_ms"])
        g_9, rev_9 = extract_grouped_conductances(g_nS, rec)
        g_1ms = rws.bin_1ms_post_discard(g_9, dt_ms, 2.0)
        _, F_g = rws.dpss_rfft(g_1ms)  # [W, K, f, 9]

        I_65 = F_g[:, :, 1:151, :] * (rev_9 - (-65.0))[None, None, None, :]
        S_65 = np.einsum("wkfi,wkfj->wfij", I_65, I_65.conj()) / float(I_65.shape[1])

        res_cfg = {}
        for cname, K in configs.items():
            fd = forward_power_decomp(S_65, K)
            res_cfg[cname] = {k: fd[k] for k in ("r_ab", "r_gm", "r_proto", "mid_gamma", "r_ab_raw", "r_gm_raw", "r_ab_diag", "r_gm_diag", "crossing_2se", "halves_agree")}

        vref_res = {}
        for vref in (-70.0, -60.0, -55.0):
            I_v = F_g[:, :, 1:151, :] * (rev_9 - vref)[None, None, None, :]
            S_v = np.einsum("wkfi,wkfj->wfij", I_v, I_v.conj()) / float(I_v.shape[1])
            fd_v = forward_power_decomp(S_v, configs["canonical"])
            vref_res[f"vref_{int(vref)}"] = {k: fd_v[k] for k in ("r_ab", "r_gm", "r_proto", "mid_gamma", "crossing_2se")}

        rws_res = _rws_metrics(g_nS, dt_ms, rec, K015, K020)

        rows.append({
            "cohort": cohort,
            "arm": arm,
            "tag": tag,
            "npz_sha256": sha,
            "n_g_cols_raw": len(rec["g_columns"]),
            "configs": res_cfg,
            "vref_sensitivity": vref_res,
            "rws": rws_res,
        })

    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault(f"{row['cohort']}:{row['arm']}", []).append(row)

    summary_groups = {}
    for gk, grp in groups.items():
        cfg_sum = {}
        for cname in configs:
            cfg_sum[cname] = {
                "mean_r_ab": float(np.mean([r["configs"][cname]["r_ab"] for r in grp])),
                "mean_r_gm": float(np.mean([r["configs"][cname]["r_gm"] for r in grp])),
                "mean_r_proto": float(np.mean([r["configs"][cname]["r_proto"] for r in grp])),
                "mean_mid_gamma": float(np.mean([r["configs"][cname]["mid_gamma"] for r in grp])),
                "mean_r_ab_diag": float(np.mean([r["configs"][cname]["r_ab_diag"] for r in grp])),
                "mean_r_gm_diag": float(np.mean([r["configs"][cname]["r_gm_diag"] for r in grp])),
                "crossing_count": int(sum(1 for r in grp if r["configs"][cname]["crossing_2se"])),
                "halves_count": int(sum(1 for r in grp if r["configs"][cname]["halves_agree"])),
            }
        vref_sum = {}
        for vk in ("vref_-70", "vref_-60", "vref_-55"):
            vref_sum[vk] = {
                "mean_r_ab": float(np.mean([r["vref_sensitivity"][vk]["r_ab"] for r in grp])),
                "mean_r_gm": float(np.mean([r["vref_sensitivity"][vk]["r_gm"] for r in grp])),
                "mean_mid_gamma": float(np.mean([r["vref_sensitivity"][vk]["mid_gamma"] for r in grp])),
            }
        rws_sum = {}
        for rk in ("Lminus_s015", "Lminus_s020", "Lplus_s015", "Lplus_s020"):
            rws_sum[rk] = {
                "mean_r_ab": float(np.mean([r["rws"][rk]["r_ab"] for r in grp])),
                "mean_r_gm": float(np.mean([r["rws"][rk]["r_gm"] for r in grp])),
                "mean_r_proto": float(np.mean([r["rws"][rk]["r_proto"] for r in grp])),
                "mean_mid_gamma": float(np.mean([r["rws"][rk]["mid_gamma"] for r in grp])),
            }
        summary_groups[gk] = {"n": len(grp), "configs": cfg_sum, "vref_sensitivity": vref_sum, "rws": rws_sum}

    outcome = classify_route_a_outcome(summary_groups)
    payload = {
        "schema": "jomission.forward_lfp_route_a.v1",
        "seal": "docs/laminar_motif/SEAL_FORWARD_LFP_ROUTE_A.md",
        "n_runs_verified": len(rows),
        "n_distinct_sha256": len({r["npz_sha256"] for r in rows}),
        "k1": k1,
        "outcome": outcome,
        "groups": summary_groups,
        "runs": rows,
    }
    s1.assert_all_finite(payload)
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=1, allow_nan=False) + "\n", encoding="utf-8")

    lines = [
        "# Forward-LFP Population-Kernel Replay (`Route A`) Receipt (2026-12-06)",
        "",
        f"- Zero new spiking simulations | `{len(rows)}/65` `.npz` SHA-256 verified against pinned hashes (`{payload['n_distinct_sha256']}` distinct) | `K1a-K1d ok={k1['ok']}` (`decomp_err={k1['k1d_decomp_max_err']:.2e}`, `monopole_err={k1['k1b_monopole_max_err']:.2e}`)",
        f"- **Outcome classification:** **`{outcome['classification']}`** (`verdict_or_sign_flip={outcome['verdict_or_sign_flip']}`, `max_abs_delta_vs_rws_015={outcome['max_abs_delta_vs_rws_015']:.4f}`)",
        "",
        "## 1. Canonical Route A vs. Diagonal-Only and `L-` / `L+` (`sigma = 0.15`)",
        "",
        "| Group (n) | Route A r_ab (diag) | Route A r_gm (diag) | mid_gamma | cross / halves | L- s015 (r_ab / r_gm) | L+ s015 (r_ab / r_gm) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for gk, g in summary_groups.items():
        c = g["configs"]["canonical"]
        lm = g["rws"]["Lminus_s015"]
        lp = g["rws"]["Lplus_s015"]
        lines.append(
            f"| {gk} ({g['n']}) | {c['mean_r_ab']:.4f} ({c['mean_r_ab_diag']:.4f}) | "
            f"{c['mean_r_gm']:.4f} ({c['mean_r_gm_diag']:.4f}) | {c['mean_mid_gamma']:.4f} | "
            f"{c['crossing_count']}/{g['n']} / {c['halves_count']}/{g['n']} | "
            f"{lm['mean_r_ab']:.3f} / {lm['mean_r_gm']:.3f} | {lp['mean_r_ab']:.3f} / {lp['mean_r_gm']:.3f} |"
        )
    lines += [
        "",
        "## 2. Four-Axis Sensitivity (`r_gm` / `r_ab` across Morphology, Placement, Cable/Offset, and `V_ref`)",
        "",
        "| Group | Canonical | M_stellate | eph1_planes | rlat_100 | tau_eff_3p4 | V_ref -55 mV |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for gk, g in summary_groups.items():
        c = g["configs"]
        v55 = g["vref_sensitivity"]["vref_-55"]
        lines.append(
            f"| {gk} | {c['canonical']['mean_r_gm']:.3f}/{c['canonical']['mean_r_ab']:.3f} | "
            f"{c['M_stellate']['mean_r_gm']:.3f}/{c['M_stellate']['mean_r_ab']:.3f} | "
            f"{c['eph1_planes']['mean_r_gm']:.3f}/{c['eph1_planes']['mean_r_ab']:.3f} | "
            f"{c['rlat_100']['mean_r_gm']:.3f}/{c['rlat_100']['mean_r_ab']:.3f} | "
            f"{c['tau_eff_3p4']['mean_r_gm']:.3f}/{c['tau_eff_3p4']['mean_r_ab']:.3f} | "
            f"{v55['mean_r_gm']:.3f}/{v55['mean_r_ab']:.3f} |"
        )
    OUT_RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    OUT_RECEIPT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} and {OUT_RECEIPT}")


if __name__ == "__main__":
    main()
