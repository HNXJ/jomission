"""EPH-1 exploratory mechanism diagnostics from saved stage A/B arrays (no simulation, no verdict).

Usage: python scripts/eph1_diagnostics.py OUT_JSON

Owner order 2026-12-03: diagnose the stage B positive-control STOP from existing arrays; these diagnostics do not
replace the sealed positive control and change no verdict. Inputs per seed s in 1..10 (results/laminar_e2):
eph1_off (alpha 0, no source feedback), eph1_rec (alpha 0, field recorded; bitwise equal to off, stage A) and eph1_a300
(alpha 3, closed loop), each 8 s at 0.1 ms; analysis window 2-8 s.

D1 coupling magnitude: E_axis = q e^T (mV/mm); feedback current per E cell I_f = alpha gL K E_axis (pA); its SD
   against the SD of the common-mode recurrent synaptic current per E cell, I_cm = sum_r g_r (V_ref - E_r) / N_E
   (g_nS summed onto E cells, V_ref -65 mV), the same within-module common-mode class as the field.
D2 membrane susceptibility: steady polarization dV = alpha K E_axis gL / g_tot, g_tot = gL + mean recurrent g per E
   cell + mean external drive g (560 sources x 4 Hz x 2.5 nS x 2 ms); first-order low-pass at tau_eff = C / g_tot.
D3 source cancellation: var(E_k) / sum_c var(e_kc q_c) per observer module (1 = no cancellation, <1 cancellation).
D4 spectral redistribution: log ratio a300/off of band power (10-30 Hz, 50-150 Hz) of the scorer signal after
   normalizing each spectrum to its 1-150 Hz total; paired seeds, mean and 95% t interval.
D5 rates: E, PV, SOM rate per module, a300 - off, paired.
D6 field-spike timing: magnitude-squared coherence (Welch, 1 ms bins, 1 s segments) between E_axis_k and the E
   population count of module k, a300 (closed) - rec (open, alpha 0), band means, paired.
D7 pairing: correlation over seeds of log 1-150 Hz power, off_s vs a300_s; spectral-shape residual rho paired vs
   off_s vs off_(s mod 10 + 1). (The cyclic-pair SDs are kept in the JSON; the review found them a biased comparator.)
D3 also: inter-module index var(E_k) / sum_m var(E_k from m) and a soma-referenced (dipole) index; the first D3
   index depends on the channel decomposition and is kept only for the record.
D8 GABA share of the RWS readout's variance per module.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import signal, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e2_t8a as t8a  # noqa: E402
from jomission.laminar.eph1_readouts import MODULES  # noqa: E402

E2 = ROOT / "results" / "laminar_e2"
SEEDS = tuple(range(1, 11))
DT_MS, T0_MS = 0.1, 2000.0
V_REF_MV = -65.0
C_PF, GL_NS = 200.0, 10.0  # jaxfne emitters_adex E defaults; deep size factor 1 in this layout (kd1)
G_EXT_NS = 560 * 4.0 * 2.5 * 2.0 / 1000.0  # mean drive conductance per E cell, nS (caminos_e0: Q_EXT, TAU_E_MS)
BANDS = {"ab": (10.0, 30.0), "gamma": (50.0, 150.0)}
I0 = int(round(T0_MS / DT_MS))


def load(tag: str):
    z = np.load(E2 / f"{tag}.npz")
    rec = json.loads((E2 / f"{tag}.json").read_text(encoding="utf-8"))
    q = np.load(E2 / f"{tag}_q.npy").astype(np.float64) if (E2 / f"{tag}_q.npy").is_file() else None
    return z, rec, q


def tint(y) -> dict:
    y = np.asarray(y, dtype=float)
    m, se = y.mean(), y.std(ddof=1) / np.sqrt(y.size)
    h = stats.t.ppf(0.975, y.size - 1) * se
    return {"mean": float(m), "ci95": [float(m - h), float(m + h)], "sd": float(y.std(ddof=1)), "n": int(y.size)}


def field(rec: dict, q: np.ndarray) -> np.ndarray:
    return (q @ np.asarray(rec["eph1"]["e_mV_per_mm_per_pA"]).T)[I0:]


def syn_per_cell(z, rec):
    """(common-mode recurrent current per E cell [T, U] pA, mean recurrent g per E cell [U] nS)."""
    g = z["g_nS"].astype(np.float64)[I0:]
    cols, rev = rec["g_columns"], np.asarray(rec["g_reversal_mV"])
    unit = np.array([c[0] for c in cols])
    I = np.stack([(g[:, unit == u] * (V_REF_MV - rev[unit == u])).sum(axis=1) / rec["sizes"][u]["E"]
                  for u in MODULES], axis=1)
    gm = np.array([g[:, unit == u].sum(axis=1).mean() / rec["sizes"][u]["E"] for u in MODULES])
    return I, gm


def syn_parts(z, rec) -> list:
    """Per module, share of the RWS signal's variance (2-8 s) carried by its GABA term: var(alpha_rws I_gaba) /
    (var(I_ampa) + var(alpha_rws I_gaba)), the two terms of e2_motif_figure.rws without the 6 ms shift."""
    g = z["g_nS"].astype(np.float64)[I0:]
    cols, rev = rec["g_columns"], np.asarray(rec["g_reversal_mV"])
    unit = np.array([c[0] for c in cols])
    out = []
    for u in MODULES:
        I = np.abs(g * (V_REF_MV - rev)[None])
        ia = I[:, (unit == u) & (rev > -40)].sum(axis=1)
        ig = t8a.mf.RWS_ALPHA * I[:, (unit == u) & (rev <= -40)].sum(axis=1)
        out.append(float(ig.var() / (ia.var() + ig.var())))
    return out


def rates(z, rec) -> dict:
    keys = [str(k) for k in z["block_keys"]]
    T = (z["counts"].shape[0] - I0) * DT_MS / 1000.0
    return {k: float(z["counts"][I0:, keys.index(k)].sum() / rec["sizes"][k.split("_")[0]][k.split("_")[1]] / T)
            for k in keys}


def norm_band_logs(S: np.ndarray) -> dict:
    auto = np.real(np.einsum("fuu->fu", S))[t8a.F]
    f = np.arange(auto.shape[0]) + 1.0  # F = 1..150 Hz at 1 Hz resolution (e2_t8a.F)
    p = auto / auto.sum(axis=0, keepdims=True)
    return {b: np.log(p[(f >= lo) & (f <= hi)].sum(axis=0)) for b, (lo, hi) in BANDS.items()}


def spec(tag: str):
    z = np.load(E2 / f"{tag}.npz")
    rec = json.loads((E2 / f"{tag}.json").read_text(encoding="utf-8"))
    x = t8a.mf.rws(z["g_nS"].astype(np.float64), rec["dt_ms"], rec, list(MODULES))
    return t8a.spectra(x, rec["dt_ms"], T0_MS / 1000.0)


def coh_field_counts(E: np.ndarray, z) -> dict:
    keys = [str(k) for k in z["block_keys"]]
    k = int(round(1.0 / DT_MS))
    n = E.shape[0] // k
    Eb = E[: n * k].reshape(n, k, -1).mean(axis=1)
    out = {}
    for i, u in enumerate(MODULES):
        c = z["counts"][I0:, keys.index(f"{u}_E")].astype(np.float64)[: n * k].reshape(n, k).sum(axis=1)
        f, C = signal.coherence(Eb[:, i], c, fs=1000.0, nperseg=1000)
        out[u] = {b: float(C[(f >= lo) & (f <= hi)].mean()) for b, (lo, hi) in BANDS.items()}
    return out


def main(out: Path) -> int:
    per = {s: {} for s in SEEDS}
    for s in SEEDS:
        za, ra, qa = load(f"eph1_a300_n4000_s{s}_T8")
        zr, rr, qr = load(f"eph1_rec_n4000_s{s}_T8")
        zo, ro, _ = load(f"eph1_off_n4000_s{s}_T8")
        alpha = float(ra["eph1"]["alpha"])
        K = float(ra["eph1"]["k_mm"]["E"])
        Ea, Er = field(ra, qa), field(rr, qr)
        Icm, gm = syn_per_cell(za, ra)
        g_tot = GL_NS + gm + G_EXT_NS
        If_sd = alpha * GL_NS * K * Ea.std(axis=0)
        per[s]["D1"] = {"E_sd_mV_mm_a300": Ea.std(axis=0).tolist(), "E_sd_mV_mm_rec": Er.std(axis=0).tolist(),
                        "I_feedback_sd_pA": If_sd.tolist(), "I_syn_cm_sd_pA": Icm.std(axis=0).tolist(),
                        "ratio_feedback_to_syn_cm": (If_sd / Icm.std(axis=0)).tolist()}
        tau = C_PF / g_tot
        per[s]["D2"] = {"g_rec_per_E_nS": gm.tolist(), "g_tot_nS": g_tot.tolist(), "gL_over_gtot": (GL_NS / g_tot).tolist(),
                        "dV_sd_leak_mV": (alpha * K * Ea.std(axis=0)).tolist(),
                        "dV_sd_loaded_mV": (alpha * K * Ea.std(axis=0) * GL_NS / g_tot).tolist(),
                        "tau_eff_ms": tau.tolist(),
                        "lowpass_gain_20Hz": (1 / np.sqrt(1 + (2 * np.pi * 0.020 * tau) ** 2)).tolist(),
                        "lowpass_gain_80Hz": (1 / np.sqrt(1 + (2 * np.pi * 0.080 * tau) ** 2)).tolist()}
        e = np.asarray(ra["eph1"]["e_mV_per_mm_per_pA"])
        qq = qr[I0:]
        contrib_var = np.stack([(e[k][None] * qq).var(axis=0) for k in range(len(MODULES))])  # [k, channel]
        # gauge-free variants (Neon review): per source module, and soma-referenced (dipole) terms
        Ekm = np.stack([np.stack([qq[:, 4 * m:4 * m + 4] @ e[k, 4 * m:4 * m + 4] for m in range(len(MODULES))], axis=1)
                        for k in range(len(MODULES))])  # [k, T, m]
        inter = Er.var(axis=0) / Ekm.var(axis=1).sum(axis=1)
        dip = []
        for k in range(len(MODULES)):
            terms = [(e[k, 4 * m + p] - e[k, 4 * m]) * qq[:, 4 * m + p] for m in range(len(MODULES)) for p in (1, 2, 3)]
            resid = Er[:, k] - sum(terms)  # soma-plane remainder: sum_m e_k,soma(m) * sum_p q_(m,p)
            dip.append(float(Er[:, k].var() / (sum(t.var() for t in terms) + resid.var())))
        per[s]["D1"]["E_mean_mV_mm_a300"] = Ea.mean(axis=0).tolist()
        per[s]["D1"]["I_feedback_mean_pA"] = (alpha * GL_NS * K * Ea.mean(axis=0)).tolist()
        rws_src = syn_parts(za, ra)
        per[s]["D8_gaba_share_of_rws_var"] = rws_src
        per[s]["D3"] = {"cancellation_index_rec": (Er.var(axis=0) / contrib_var.sum(axis=1)).tolist(),
                        "intermodule_index_rec": inter.tolist(), "dipole_referenced_index_rec": dip,
                        "source_module_var_share_rec": [[float(contrib_var[k, 4 * m:4 * m + 4].sum() / contrib_var[k].sum())
                                                         for m in range(len(MODULES))] for k in range(len(MODULES))]}
        rate_a, rate_o = rates(za, ra), rates(zo, ro)
        per[s]["D5"] = {k: rate_a[k] - rate_o[k] for k in rate_a}
        per[s]["D5_off"] = rate_o
        per[s]["D6"] = {"a300": coh_field_counts(field(ra, qa), za), "rec": coh_field_counts(field(rr, qr), zr)}
    S = {s: {"off": spec(f"eph1_off_n4000_s{s}_T8"), "a300": spec(f"eph1_a300_n4000_s{s}_T8")} for s in SEEDS}
    for s in SEEDS:
        na, no = norm_band_logs(S[s]["a300"]), norm_band_logs(S[s]["off"])
        per[s]["D4"] = {b: (na[b] - no[b]).tolist() for b in BANDS}
        nxt = SEEDS[s % len(SEEDS)]
        per[s]["D7"] = {
            "paired": np.log(t8a.gain_null(S[s]["off"], S[s]["a300"])[0]).tolist(),
            "unpaired": np.log(t8a.gain_null(S[nxt]["off"], S[s]["a300"])[0]).tolist(),
            "off_vs_off": np.log(t8a.gain_null(S[nxt]["off"], S[s]["off"])[0]).tolist(),
            "rho_paired": t8a.gain_null(S[s]["off"], S[s]["a300"])[2].tolist(),
            "rho_off_vs_off": t8a.gain_null(S[nxt]["off"], S[s]["off"])[2].tolist(),
            "log_power_off": np.log(np.real(np.einsum("fuu->u", S[s]["off"][t8a.F]))).tolist(),
            "log_power_a300": np.log(np.real(np.einsum("fuu->u", S[s]["a300"][t8a.F]))).tolist()}

    def agg(path):
        return {u: tint([path(per[s])[i] for s in SEEDS]) for i, u in enumerate(MODULES)}

    summary = {
        "D1_ratio_feedback_to_syn_cm": agg(lambda p: p["D1"]["ratio_feedback_to_syn_cm"]),
        "D1_E_sd_a300": agg(lambda p: p["D1"]["E_sd_mV_mm_a300"]),
        "D1_E_sd_rec": agg(lambda p: p["D1"]["E_sd_mV_mm_rec"]),
        "D1_log_E_sd_a300_over_rec": agg(lambda p: np.log(np.array(p["D1"]["E_sd_mV_mm_a300"]) / np.array(p["D1"]["E_sd_mV_mm_rec"]))),
        "D2_dV_sd_leak_mV": agg(lambda p: p["D2"]["dV_sd_leak_mV"]),
        "D2_dV_sd_loaded_mV": agg(lambda p: p["D2"]["dV_sd_loaded_mV"]),
        "D2_gL_over_gtot": agg(lambda p: p["D2"]["gL_over_gtot"]),
        "D2_tau_eff_ms": agg(lambda p: p["D2"]["tau_eff_ms"]),
        "D3_cancellation_index_rec": agg(lambda p: p["D3"]["cancellation_index_rec"]),
        "D4": {b: agg(lambda p, b=b: p["D4"][b]) for b in BANDS},
        "D5": {k: tint([per[s]["D5"][k] for s in SEEDS]) for k in per[1]["D5"]},
        "D5_off_rate_hz": {k: tint([per[s]["D5_off"][k] for s in SEEDS]) for k in per[1]["D5_off"]},
        "D6_coh_a300_minus_rec": {b: {u: tint([per[s]["D6"]["a300"][u][b] - per[s]["D6"]["rec"][u][b] for s in SEEDS])
                                      for u in MODULES} for b in BANDS},
        "D6_coh_rec": {b: {u: tint([per[s]["D6"]["rec"][u][b] for s in SEEDS]) for u in MODULES} for b in BANDS},
        "D7_sd_log_a": {k: {u: float(np.std([per[s]["D7"][k][i] for s in SEEDS], ddof=1)) for i, u in enumerate(MODULES)}
                        for k in ("paired", "unpaired", "off_vs_off")},
        "D7_rho": {k: agg(lambda p, k=k: p["D7"][k]) for k in ("rho_paired", "rho_off_vs_off")},
        "D7_paired_corr_log_power": {u: float(np.corrcoef([per[s]["D7"]["log_power_off"][i] for s in SEEDS],
                                                          [per[s]["D7"]["log_power_a300"][i] for s in SEEDS])[0, 1])
                                     for i, u in enumerate(MODULES)},
        "D7_sd_log_power": {arm: {u: float(np.std([per[s]["D7"][f"log_power_{arm}"][i] for s in SEEDS], ddof=1))
                                  for i, u in enumerate(MODULES)} for arm in ("off", "a300")},
        "D3_intermodule_index_rec": agg(lambda p: p["D3"]["intermodule_index_rec"]),
        "D3_dipole_referenced_index_rec": agg(lambda p: p["D3"]["dipole_referenced_index_rec"]),
        "D1_E_mean_a300": agg(lambda p: p["D1"]["E_mean_mV_mm_a300"]),
        "D1_I_feedback_mean_pA": agg(lambda p: p["D1"]["I_feedback_mean_pA"]),
        "D8_gaba_share_of_rws_var": agg(lambda p: p["D8_gaba_share_of_rws_var"]),
    }
    res = {"schema": "jomission.eph1_diagnostics.v1", "status": "EXPLORATORY (no verdict; sealed STOP unchanged)",
           "constants": {"C_pF": C_PF, "gL_nS": GL_NS, "g_ext_nS": G_EXT_NS, "V_ref_mV": V_REF_MV, "window_ms": [T0_MS, 8000.0],
                         "seeds": list(SEEDS)},
           "summary": summary, "per_seed": {str(s): per[s] for s in SEEDS}}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1, default=float))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(Path(sys.argv[1])))
