#!/usr/bin/env python3
"""Prospective H_CL1_T3 analytical predictions: 2-comp Z_sd(w), JaxFNE Mazzoni M3, and Mejias pole-residue."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
JAXFNE_MAIN = Path("/mnt/e/repos/jaxfne")
MAZZONI_DIR = JAXFNE_MAIN / "artifacts" / "etudes" / "papers" / "mazzoni2015"
MEJIAS_DIR = JAXFNE_MAIN / "artifacts" / "etudes" / "papers" / "mejias2016"

for p in (str(ROOT), str(ROOT / "scripts"), str(MAZZONI_DIR), str(MEJIAS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

import lansa_cl1_figures as cl1f  # noqa: E402
import mazzoni2015_api as maz  # noqa: E402
import mejias2016_api as mej  # noqa: E402

OUT_JSON = ROOT / "results" / "lansa_nulls" / "cl1_tier3_prep" / "analytical_predictions.json"
FIG_PATH = ROOT / "results" / "viz" / "lansa_cl1_tier3" / "fig1_h_cl1_t3_analytical_predictions.png"

FREQS = np.linspace(1.0, 150.0, 150, dtype=np.float64)


def compute_2comp_impedance_and_dipole(
    g_s_tot_nS: float,
    g_d_tot_nS: float,
    *,
    c_s_pF: float = 100.0,
    c_d_pF: float = 100.0,
    g_c_nS: float = 20.0,
    freqs_hz: np.ndarray = FREQS,
) -> dict:
    """Exact 2x2 compartmental admittance Y(w)^-1 and somatic vs dendritic AMPA dipole polarity."""
    om = 2.0 * np.pi * freqs_hz * 1e-3  # rad/ms
    y_s = g_s_tot_nS + 1j * om * c_s_pF
    y_d = g_d_tot_nS + 1j * om * c_d_pF
    z_ss = np.empty_like(om, dtype=np.complex128)
    z_sd = np.empty_like(om, dtype=np.complex128)
    z_ds = np.empty_like(om, dtype=np.complex128)
    z_dd = np.empty_like(om, dtype=np.complex128)
    iax_over_isyn_soma = np.empty_like(om, dtype=np.complex128)
    iax_over_isyn_dend = np.empty_like(om, dtype=np.complex128)

    for k in range(om.size):
        Y = np.array([[y_s[k] + g_c_nS, -g_c_nS], [-g_c_nS, y_d[k] + g_c_nS]], dtype=np.complex128)
        Z = np.linalg.inv(Y) * 1e3  # MOhm
        z_ss[k], z_sd[k], z_ds[k], z_dd[k] = Z[0, 0], Z[0, 1], Z[1, 0], Z[1, 1]
        det = (y_s[k] + g_c_nS) * (y_d[k] + g_c_nS) - g_c_nS * g_c_nS
        iax_over_isyn_soma[k] = -g_c_nS * y_d[k] / det
        iax_over_isyn_dend[k] = +g_c_nS * y_s[k] / det

    reciprocity_err = float(np.max(np.abs(z_sd - z_ds)))
    if reciprocity_err >= 1e-12:
        raise AssertionError(f"Reciprocity violated: {reciprocity_err}")

    idx_15 = int(np.argmin(np.abs(freqs_hz - 15.0)))
    idx_80 = int(np.argmin(np.abs(freqs_hz - 80.0)))
    rho_sd = np.abs(z_sd) / np.abs(z_ss)
    phase_flip_15 = float(np.abs(np.angle(iax_over_isyn_dend[idx_15] / iax_over_isyn_soma[idx_15], deg=True)))
    phase_flip_80 = float(np.abs(np.angle(iax_over_isyn_dend[idx_80] / iax_over_isyn_soma[idx_80], deg=True)))
    f_c_hz = float((g_d_tot_nS + g_c_nS) / (2.0 * np.pi * c_d_pF) * 1e3)

    return {
        "g_s_tot_nS": g_s_tot_nS,
        "g_d_tot_nS": g_d_tot_nS,
        "reciprocity_max_err_MOhm": reciprocity_err,
        "dendritic_corner_fc_hz": f_c_hz,
        "z_sd_15hz_MOhm": float(np.abs(z_sd[idx_15])),
        "z_sd_80hz_MOhm": float(np.abs(z_sd[idx_80])),
        "rho_sd_15hz": float(rho_sd[idx_15]),
        "rho_sd_80hz": float(rho_sd[idx_80]),
        "selectivity_gamma_over_alpha": float(np.abs(z_sd[idx_80]) / np.abs(z_sd[idx_15])),
        "dipole_phase_diff_15hz_deg": phase_flip_15,
        "dipole_phase_diff_80hz_deg": phase_flip_80,
        "dipole_amp_soma_inj_15hz": float(np.abs(iax_over_isyn_soma[idx_15])),
        "dipole_amp_dend_inj_15hz": float(np.abs(iax_over_isyn_dend[idx_15])),
        "freqs_hz": freqs_hz.tolist(),
        "abs_z_sd_MOhm": np.abs(z_sd).tolist(),
        "rho_sd": rho_sd.tolist(),
    }


def run_mazzoni_m3_reuse() -> dict:
    """Reuse JaxFNE mazzoni2015_api cable modal reduction on S-GT1a and S-GT1b."""
    out = {}
    for label, kw in (
        ("S_GT1a_standard", {"cm_uF_cm2": 1.0, "ra_ohm_cm": 150.0, "ampa_max_um": 280.0}),
        ("S_GT1b_distal", {"cm_uF_cm2": 2.0, "ra_ohm_cm": 600.0, "ampa_max_um": 120.0}),
    ):
        ops = maz.build_cable_operators(**kw)
        modal = maz.cable_modal_decomposition(ops)
        h2 = maz.exact_h2_truncation_metrics(modal, k_list=(1, 2, 3))
        nz = [int(i) for i in modal["ranked_indices"] if modal["h2_energy"][i] > 1e-12]
        out[label] = {
            "uniform_mode_residue_norm": float(modal["uniform_mode_residue_norm"]),
            "top3_tau_ms": [float(modal["tau_ms"][i]) for i in nz[:3]],
            "h2_by_k": {str(k): v for k, v in h2["by_k"].items()},
        }
    return out


def _build_3layer_compartmental_circuit(ff_soma: bool, fb_dend: bool, sst_asym: bool) -> dict:
    """Bidirectional 3-layer (S, M, D) compartmental linearized rate circuit separating Factors A, B, C."""
    # Units: [S_E, S_I, M_E, M_I, D_E, D_I]
    labels = ("S_E", "S_I", "M_E", "M_I", "D_E", "D_I")
    taus = [2.4, 2.8, 5.5, 6.0, 14.0, 16.0]
    W = np.zeros((6, 6), dtype=np.float64)
    # Local E-I loops (S gamma ~50-65 Hz, M intermediate, D alpha/beta ~10-20 Hz)
    for idx, w_ei in ((0, 1.65), (2, 1.50), (4, 1.55)):
        W[idx, idx] = 1.20
        W[idx, idx + 1] = -w_ei
        W[idx + 1, idx] = w_ei
        W[idx + 1, idx + 1] = -0.4

    # Factor C (SST balance): sets dendritic-to-somatic attenuation rho_S, rho_D
    rho_s = 0.22 if sst_asym else 0.30
    rho_m = 0.30
    rho_d = 0.65 if sst_asym else 0.30

    # Factor A (FF routing: M_E -> S_E/S_I and M_E -> D_E; soma in A1, dend in A0)
    g_ff_s = 1.0 if ff_soma else rho_s
    g_ff_d = 1.0 if ff_soma else rho_d
    W[0, 2] = 0.50 * g_ff_s   # M_E -> S_E (FF)
    W[1, 2] = 0.20 * g_ff_s   # M_E -> S_I
    W[4, 2] = 0.25 * g_ff_d   # M_E -> D_E

    # Return S -> M and S -> D pathways (interlaminar loop)
    W[2, 0] = 0.28 * rho_m    # S_E -> M_E
    W[4, 0] = 0.22 * rho_d    # S_E -> D_E

    # Factor B (FB routing: D_E -> S_E/S_I and D_E -> M_E/M_I; soma control in B0, dend in B1)
    g_fb_s = rho_s if fb_dend else 1.0
    g_fb_m = rho_m if fb_dend else 1.0
    W[0, 4] = 0.35 * g_fb_s   # D_E -> S_E (FB)
    W[1, 4] = 0.30 * g_fb_s   # D_E -> S_I
    W[2, 4] = 0.45 * g_fb_m   # D_E -> M_E (FB)
    W[3, 4] = 0.25 * g_fb_m   # D_E -> M_I

    J, B = mej.linearized_rate_system(taus, W, gain_slope=0.5, sigma=0.02)
    return {"W": W, "taus_ms": taus, "labels": labels, "J": J, "B": B}


def run_mejias_factorial_analysis() -> dict:
    """Evaluate all 8 (A x B x C) corners via Mejias pole-residue and directional asymmetry."""
    freqs = np.linspace(2.0, 100.0, 99)
    b_ab = (freqs >= 10.0) & (freqs <= 30.0)
    b_gm = (freqs >= 50.0) & (freqs <= 100.0)
    corners = {}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                tag = f"A{a}_B{b}_C{c}"
                sys_d = _build_3layer_compartmental_circuit(bool(a), bool(b), bool(c))
                eig = mej.eigenmode_analysis(sys_d["J"], labels=sys_d["labels"])
                decomp = mej.pole_residue_decomposition(sys_d["J"], sys_d["B"], labels=sys_d["labels"])
                # Directional asymmetry between M (indices 2,3) and S (indices 0,1), and D (4,5) vs S (0,1)
                dai_ms = mej.directional_asymmetry_spectrum(sys_d["J"], sys_d["B"], freqs, [2, 3], [0, 1])
                dai_ds = mej.directional_asymmetry_spectrum(sys_d["J"], sys_d["B"], freqs, [4, 5], [0, 1])

                osc_modes = [m for m in decomp["modes"] if m["lambda"].imag > 0]
                dom_mode = max(osc_modes, key=lambda m: m["residue_norm"]) if osc_modes else decomp["modes"][0]
                sens = mej.pole_weight_sensitivity(decomp, dom_mode["index"], sys_d["taus_ms"], gain_slope=0.5)
                top_idx = np.unravel_index(int(np.argmax(np.abs(sens))), sens.shape)

                corners[tag] = {
                    "stable": bool(eig["stable"]),
                    "max_real_s_inv": float(eig["max_real_s_inv"]),
                    "oscillatory_freqs_hz": [float(m["freq_hz"]) for m in osc_modes],
                    "quality_factors_Q": [float(m["quality_factor_Q"]) for m in osc_modes],
                    "dai_M_to_S_ab_mean": float(np.mean(dai_ms[b_ab])),
                    "dai_M_to_S_gm_mean": float(np.mean(dai_ms[b_gm])),
                    "dai_D_to_S_ab_mean": float(np.mean(dai_ds[b_ab])),
                    "dai_D_to_S_gm_mean": float(np.mean(dai_ds[b_gm])),
                    "top_pole_sensitivity_edge": f"{sys_d['labels'][top_idx[1]]}->{sys_d['labels'][top_idx[0]]}",
                    "top_pole_sensitivity_abs": float(np.abs(sens[top_idx])),
                }

    # Generation vs expression on baseline A1_B1_C0
    sys_ref = _build_3layer_compartmental_circuit(True, True, False)
    gen_expr = mej.generation_vs_expression_demo(sys_ref, freqs_hz=np.linspace(2.0, 60.0, 59))
    return {
        "corners": corners,
        "generation_vs_expression_A1_B1_C0": {
            "gamma_freq_hz": float(gen_expr["gamma_freq_hz"]),
            "std_gamma_residue_norm": float(gen_expr["std_gamma_residue_norm"]),
            "perp_gamma_residue_norm": float(gen_expr["perp_gamma_residue_norm"]),
            "std_peak_psd": float(gen_expr["std_peak_psd"]),
            "perp_peak_psd": float(gen_expr["perp_peak_psd"]),
        },
    }


def make_figure(imp: dict, maz_res: dict, mej_res: dict, out_path: Path = FIG_PATH) -> int:
    fig, axes = plt.subplots(1, 3, figsize=(16.5, 5.2), dpi=180)
    fig.subplots_adjust(wspace=0.30, top=0.83, bottom=0.16, left=0.06, right=0.98)
    fig.suptitle(
        "H_CL1_T3 Analytical Predictions: Compartmental Impedance, Mazzoni M3 & Mejias Modal Residues",
        fontsize=12.5,
        fontweight="bold",
    )

    # Panel A: |Z_sd(omega)| across passive, Q00 (dend SST), Q01 (soma SST)
    ax = axes[0]
    f = np.array(imp["passive_baseline"]["freqs_hz"])
    ax.plot(f, imp["passive_baseline"]["abs_z_sd_MOhm"], color="#546e7a", lw=2.0, label="Passive (g=5/5 nS)")
    ax.plot(f, imp["Q00_dend_SST_conf"]["abs_z_sd_MOhm"], color="#1976d2", lw=2.0, label="Q00 Conf (dend SST)")
    ax.plot(f, imp["Q01_soma_SST_conf"]["abs_z_sd_MOhm"], color="#e65100", lw=2.0, label="Q01 Conf (soma SST)")
    ax.axvspan(10, 30, color="#bbdefb", alpha=0.3, label="Alpha-Beta (10-30 Hz)")
    ax.axvspan(50, 100, color="#ffe0b2", alpha=0.3, label="Gamma (50-100 Hz)")
    ax.set_xlabel("Frequency (Hz)", fontsize=9.5)
    ax.set_ylabel("|Z_sd(omega)| (MOhm)", fontsize=9.5)
    ax.set_title("A. 2-Comp Transfer Impedance", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.5, loc="upper right")
    ax.grid(alpha=0.25)

    # Panel B: Mazzoni M3 exact H2 energy captured
    ax = axes[1]
    ks = [1, 2, 3]
    x = np.arange(len(ks))
    e_a = [maz_res["S_GT1a_standard"]["h2_by_k"][str(k)]["exact_h2_energy_captured"] * 100.0 for k in ks]
    e_b = [maz_res["S_GT1b_distal"]["h2_by_k"][str(k)]["exact_h2_energy_captured"] * 100.0 for k in ks]
    ax.bar(x - 0.17, e_a, width=0.34, color="#2e7d32", label="S-GT1a (Standard Hagen)")
    ax.bar(x + 0.17, e_b, width=0.34, color="#8e24aa", label="S-GT1b (Distal Filtered)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"K={k}" for k in ks], fontsize=9)
    ax.set_ylabel("Exact H2 Energy Captured (%)", fontsize=9.5)
    ax.set_ylim(50, 102)
    ax.set_title("B. JaxFNE Mazzoni M3 Cable Reduction", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.8, loc="lower right")
    ax.grid(axis="y", alpha=0.25)

    # Panel C: Mejias Directional Asymmetry across (A x B x C) corners
    ax = axes[2]
    c_tags = ["A0_B0_C0", "A1_B0_C0", "A0_B1_C0", "A1_B1_C0", "A1_B1_C1"]
    xc = np.arange(len(c_tags))
    d_ms_gm = [mej_res["corners"][t]["dai_M_to_S_gm_mean"] for t in c_tags]
    d_ds_ab = [mej_res["corners"][t]["dai_D_to_S_ab_mean"] for t in c_tags]
    ax.bar(xc - 0.17, d_ms_gm, width=0.34, color="#00897b", label="DAI M->S (Gamma 50-100 Hz)")
    ax.bar(xc + 0.17, d_ds_ab, width=0.34, color="#d32f2f", label="DAI D->S (AB 10-30 Hz)")
    ax.axhline(0.0, color="#333333", lw=0.8)
    ax.set_xticks(xc)
    ax.set_xticklabels(c_tags, fontsize=7.8, rotation=18)
    ax.set_ylabel("Directional Asymmetry", fontsize=9.5)
    ax.set_ylim(-1.0, 1.05)
    ax.set_title("C. Mejias 3-Layer Directional Residues", fontsize=10.5, fontweight="bold")
    ax.legend(fontsize=7.5, loc="lower left")
    ax.grid(axis="y", alpha=0.25)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180)
    ov = cl1f.check_text_overlaps(fig)
    plt.close(fig)
    return len(ov)


def main() -> None:
    imp = {
        "passive_baseline": compute_2comp_impedance_and_dipole(5.0, 5.0),
        "Q00_dend_SST_conf": compute_2comp_impedance_and_dipole(5.0 + 28.0706, 5.0 + 6.5974 + 37.4111),
        "Q01_soma_SST_conf": compute_2comp_impedance_and_dipole(5.0 + 22.3218 + 16.6239, 5.0 + 2.7986),
    }
    maz_res = run_mazzoni_m3_reuse()
    mej_res = run_mejias_factorial_analysis()
    n_ov = make_figure(imp, maz_res, mej_res, FIG_PATH)

    max_recip = max(v["reciprocity_max_err_MOhm"] for v in imp.values())
    max_u0 = max(v["uniform_mode_residue_norm"] for v in maz_res.values())
    all_stable = all(v["stable"] for v in mej_res["corners"].values())

    # Strip full arrays from JSON summary for compactness while keeping scalar predictions
    imp_compact = {
        k: {kk: vv for kk, vv in v.items() if kk not in ("freqs_hz", "abs_z_sd_MOhm", "rho_sd")}
        for k, v in imp.items()
    }
    doc = {
        "schema": "jomission.cl1_t3_analytical.v1",
        "status": "PROSPECTIVE_ANALYTICAL_PREP / DO_NOT_EXECUTE",
        "zero_new_simulations": True,
        "impedance_and_dipole_2comp": imp_compact,
        "jaxfne_mazzoni_m3_reuse": maz_res,
        "jaxfne_mejias_3layer_pole_residue": mej_res,
        "figure": str(FIG_PATH.relative_to(ROOT)),
        "gates": {
            "max_reciprocity_err_MOhm": max_recip,
            "max_uniform_mode_residue_norm": max_u0,
            "all_8_mejias_corners_stable": all_stable,
            "fig1_text_overlaps": n_ov,
            "all_ok": (max_recip < 1e-12) and (max_u0 < 1e-15) and all_stable and (n_ov == 0),
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(json.dumps({"written": str(OUT_JSON), "gates": doc["gates"]}))


if __name__ == "__main__":
    main()
