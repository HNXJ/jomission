#!/usr/bin/env python3
"""CL1 Tier 2 Qualification Figures (0 text_overlaps verified).

Reads results/lansa_nulls/cl1_tier2_qual/qual_summary.json.
Writes:
  - results/viz/lansa_cl1_tier2_qual/fig1_adex2comp_q1_q8_qualification.png
  - results/viz/lansa_cl1_tier2_qual/fig2_tier1_charge_covariance_and_tier2_comparability.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mticker  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import lansa_cl1_figures as cl1f  # noqa: E402

SUMMARY_PATH = ROOT / "results" / "lansa_nulls" / "cl1_tier2_qual" / "qual_summary.json"
VIZ_DIR = ROOT / "results" / "viz" / "lansa_cl1_tier2_qual"


def make_figures(doc: dict) -> dict[str, tuple[Path, list]]:
    VIZ_DIR.mkdir(parents=True, exist_ok=True)
    out = {}

    # Figure 1: Q2 Isopotential, Q3 Impedance, Q5 dt convergence, Q7/Q8 Targeting controls
    fig1, axes = plt.subplots(2, 2, figsize=(13.2, 9.0), constrained_layout=True)
    fig1.get_layout_engine().set(w_pad=0.10, h_pad=0.10, wspace=0.10, hspace=0.12)

    # A. Q2 O(1/g_c) convergence
    q2 = doc["Q2_isopotential_reduction"]["sweep"]
    gcs = [r["g_c_nS"] for r in q2]
    dvs = [r["max_abs_Vs_minus_Vd_mV"] for r in q2]
    d1c = [r["max_abs_Vs_minus_1comp_mV"] for r in q2]
    axes[0, 0].loglog(gcs, dvs, "o-", lw=1.6, color="#1565c0", label="max |V_s - V_d|")
    axes[0, 0].loglog(gcs, d1c, "s--", lw=1.4, color="#d84315", label="max |V_s - V_1comp|")
    axes[0, 0].set_xticks([1e0, 1e2, 1e4, 1e6])
    axes[0, 0].set_yticks([1e-4, 1e-2, 1e0, 1e2])
    axes[0, 0].set_xlabel("Axial coupling g_c (nS)", fontsize=8.5)
    axes[0, 0].set_ylabel("Max voltage gap (mV)", fontsize=8.5)
    axes[0, 0].set_title("A. Q2 Isopotential Reduction O(1/g_c)", fontsize=9.2, fontweight="bold")
    axes[0, 0].legend(fontsize=7.5, frameon=True)
    axes[0, 0].grid(True, which="both", alpha=0.25)

    # B. Q3 Analytical vs Simulated Impedance
    q3 = doc["Q3_passive_impedance"]["freq_table_dt025"]
    fq = [r["freq_hz"] for r in q3]
    axes[0, 1].plot(fq, [r["Z_ss_ana_abs"] * 1e3 for r in q3], "k-", lw=1.6, label="|Z_ss| analytic")
    axes[0, 1].plot(fq, [r["Z_ss_sim_abs"] * 1e3 for r in q3], "o", color="#1e88e5", label="|Z_ss| sim (dt=0.025)")
    axes[0, 1].plot(fq, [r["Z_ds_ana_abs"] * 1e3 for r in q3], "k--", lw=1.5, label="|Z_ds| analytic")
    axes[0, 1].plot(fq, [r["Z_ds_sim_abs"] * 1e3 for r in q3], "s", color="#e53935", label="|Z_ds| sim (dt=0.025)")
    axes[0, 1].set_xlabel("Frequency (Hz)", fontsize=8.5)
    axes[0, 1].set_ylabel("|Z(omega)| (MOhm)", fontsize=8.5)
    axes[0, 1].set_ylim(0.0, 108.0)
    axes[0, 1].set_yticks([0, 20, 40, 60, 80, 100])
    axes[0, 1].set_title("B. Q3 Passive Impedance vs Analytical Cable", fontsize=9.2, fontweight="bold")
    axes[0, 1].legend(fontsize=7.3, frameon=True)
    axes[0, 1].grid(alpha=0.25)

    # C. Q5 dt convergence
    q5 = doc["Q5_dt_convergence_and_covariance"]["convergence"]
    dts = [r["dt_ms"] for r in q5]
    axes[1, 0].loglog(dts, [r["rmse_Vs_mV"] for r in q5], "o-", lw=1.6, color="#2e7d32", label="RMSE(V_s)")
    axes[1, 0].loglog(dts, [r["rmse_Vd_mV"] for r in q5], "s--", lw=1.4, color="#8e24aa", label="RMSE(V_d)")
    axes[1, 0].invert_xaxis()
    axes[1, 0].xaxis.set_minor_locator(mticker.NullLocator())
    axes[1, 0].set_xticks([0.2, 0.1, 0.05, 0.025])
    axes[1, 0].set_xticklabels(["0.2", "0.1", "0.05", "0.025"])
    axes[1, 0].set_yticks([1e-1, 1e0])
    axes[1, 0].set_xlabel("Time step dt (ms)", fontsize=8.5)
    axes[1, 0].set_ylabel("RMSE vs dt=0.0125 ms (mV)", fontsize=8.5)
    axes[1, 0].set_title("C. Q5 Numerical Step-Size Convergence", fontsize=9.2, fontweight="bold")
    axes[1, 0].legend(fontsize=7.5, frameon=True)
    axes[1, 0].grid(True, which="both", alpha=0.25)

    # D. Q7/Q8 Targeting controls
    q7_5 = doc["Q7_targeting_positive_control"]["gc_5_nS"]
    q7_10 = doc["Q7_targeting_positive_control"]["gc_10_nS"]
    q8 = doc["Q8_targeting_negative_control"]
    lbls = ("g_c=0\n(|d_rate| neg)", "g_c=5 nS\n(|d_rate| Hz)", "g_c=10 nS\n(|d_rate| Hz)")
    vals = [
        float(q8["spike_diff_dend_sst_vs_no_sst"]),
        q7_5["abs_rate_diff_hz"],
        q7_10["abs_rate_diff_hz"],
    ]
    xd = np.arange(3)
    axes[1, 1].bar(xd, vals, width=0.5, color=["#78909c", "#fb8c00", "#d81b60"])
    axes[1, 1].set_xticks(xd, lbls, fontsize=8.0)
    axes[1, 1].set_ylabel("Somatic rate contrast (Hz)", fontsize=8.5)
    axes[1, 1].set_title("D. Q7 Positive vs Q8 Negative Control", fontsize=9.2, fontweight="bold")
    axes[1, 1].grid(axis="y", alpha=0.25)

    fig1.suptitle("CL1 Tier 2 Minimal AdEx2Comp Analytical & Numerical Qualification (Q1-Q8)", fontsize=10.5, fontweight="bold")
    p1 = VIZ_DIR / "fig1_adex2comp_q1_q8_qualification.png"
    ov1 = cl1f.check_text_overlaps(fig1)
    fig1.savefig(p1, dpi=200)
    plt.close(fig1)
    out["fig1"] = (p1, ov1)

    # Figure 2: Tier 1 Covariance decomposition + Q6 f-I reduction + Finite-g_c transfer
    fig2, axes2 = plt.subplots(1, 3, figsize=(15.4, 5.1), constrained_layout=True)
    fig2.get_layout_engine().set(w_pad=0.08, h_pad=0.06, wspace=0.08)

    # A. Tier 1 Mean-V vs Cov(g, V) relative to |Mean-V| in Confirmation D0
    t1d = doc["tier1_realized_charge_covariance_decomp"]["confirmation"]["D0"]
    chs = list(t1d.keys())
    ch_short = [c.replace("_GABA_", "_") for c in chs]
    xc = np.arange(len(chs))
    mv_pct = [100.0 * t1d[c]["mean_v_term_pC_mean"] / abs(t1d[c]["mean_v_term_pC_mean"]) for c in chs]
    cv_pct = [100.0 * t1d[c]["cov_term_pC_mean"] / abs(t1d[c]["mean_v_term_pC_mean"]) for c in chs]
    axes2[0].bar(xc - 0.18, mv_pct, width=0.35, color="#1e88e5", label="Mean-V term")
    axes2[0].bar(xc + 0.18, cv_pct, width=0.35, color="#e53935", label="-Cov(g_r, V_E) term")
    axes2[0].axhline(0.0, color="#222222", lw=0.8)
    axes2[0].set_xticks(xc, ch_short, rotation=45, ha="right", fontsize=7.2)
    axes2[0].set_ylabel("Signed % of |Mean-V shift|", fontsize=8.5)
    axes2[0].set_title("A. Tier 1 Charge Error: Mean-V vs Cov(g,V)", fontsize=9.0, fontweight="bold")
    axes2[0].legend(fontsize=7.3, frameon=True)
    axes2[0].grid(axis="y", alpha=0.25)

    # B. Q6 matched f-I curve
    fi = doc["Q6_jaxfne_point_reduction"]["fi_table"]
    cur = [r["I_pA"] for r in fi]
    axes2[1].plot(cur, [r["jaxfne_1comp_hz"] for r in fi], "ko-", lw=1.6, label="JaxFNE 1-comp")
    axes2[1].plot(cur, [r["adex2comp_iso_hz"] for r in fi], "s--", color="#1e88e5", label="AdEx2Comp (g_c=1e6)")
    axes2[1].plot(cur, [r["adex2comp_gc10_hz"] for r in fi], "^:", color="#fb8c00", label="AdEx2Comp (g_c=10 nS)")
    axes2[1].plot(cur, [r["adex2comp_gc5_hz"] for r in fi], "v:", color="#d81b60", label="AdEx2Comp (g_c=5 nS)")
    axes2[1].set_xlabel("Somatic drive I_ext,s (pA)", fontsize=8.5)
    axes2[1].set_ylabel("Firing rate (Hz)", fontsize=8.5)
    axes2[1].set_xticks([0, 100, 200, 300, 400])
    axes2[1].set_ylim(-0.8, 17.0)
    axes2[1].set_yticks([0, 4, 8, 12, 16])
    axes2[1].set_title("B. Q6 Point-Neuron Reduction f-I", fontsize=9.0, fontweight="bold")
    axes2[1].legend(fontsize=7.2, frameon=True)
    axes2[1].grid(alpha=0.25)

    # C. Finite-g_c R_in & dendritic attenuation
    tr = doc["Q6_jaxfne_point_reduction"]["finite_gc_transfer"]
    g_tr = [r["g_c_nS"] for r in tr]
    r_in = [r["R_in_soma_MOhm"] for r in tr]
    att = [r["attenuation_d_to_s"] for r in tr]
    ax_r = axes2[2]
    ax_a = ax_r.twinx()
    l1 = ax_r.plot(g_tr, r_in, "o-", color="#1565c0", lw=1.5, label="R_in,soma (MOhm)")
    l2 = ax_a.plot(g_tr, att, "s--", color="#d84315", lw=1.5, label="Attenuation A_{d->s}")
    ax_r.set_xlabel("Axial coupling g_c (nS)", fontsize=8.5)
    ax_r.set_ylabel("Somatic R_in (MOhm)", fontsize=8.5, color="#1565c0")
    ax_a.set_ylabel("Dend->Soma coupling A_{d->s}", fontsize=8.5, color="#d84315")
    ax_r.set_title("C. Finite-g_c Baseline Comparability", fontsize=9.0, fontweight="bold")
    lines = l1 + l2
    ax_r.legend(lines, [l.get_label() for l in lines], fontsize=7.2, loc="center right", frameon=True)
    ax_r.grid(alpha=0.25)

    fig2.suptitle("Tier 1 Charge-Covariance Decomposition & Tier 2 Baseline Comparability (P0/P1)", fontsize=10.5, fontweight="bold")
    p2 = VIZ_DIR / "fig2_tier1_charge_covariance_and_tier2_comparability.png"
    ov2 = cl1f.check_text_overlaps(fig2)
    fig2.savefig(p2, dpi=200)
    plt.close(fig2)
    out["fig2"] = (p2, ov2)
    return out


def main() -> None:
    doc = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    res = make_figures(doc)
    overlaps = {k: len(v[1]) for k, v in res.items()}
    if any(v > 0 for v in overlaps.values()):
        details = {k: v[1] for k, v in res.items() if v[1]}
        raise RuntimeError(f"Non-zero text overlaps detected: {overlaps} -> {details}")
    print(json.dumps({"written": {k: str(v[0].relative_to(ROOT)) for k, v in res.items()}, "text_overlaps": overlaps}))


if __name__ == "__main__":
    main()
