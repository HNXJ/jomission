"""T8A amplitude decomposition (docs/laminar_motif/SEAL_T8A.md): source-amplitude null, within-depth band ratio,
within-unit composition, full-shape residual and inter-unit coherence for the T8 arms, plus the sealed synthetic
known negative and known positive. Readout only; reuses the scorer's functions unchanged.

Usage:
  python scripts/e2_t8a.py checks OUT.json REF_TAG [REF_TAG ...]          synthetic known negative and positive
  python scripts/e2_t8a.py decompose OUT.json ARM=TAGPREFIX ...           e.g. ref=t8_ref dflat=t8a_dflat
Tags are completed as {prefix}_n4000_s{seed}_T8 for seeds 1-3.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402

SEEDS = (1, 2, 3)
F = sc.F  # 1..150 Hz
AB = (F >= 10) & (F <= 30)
GM = (F >= 50) & (F <= 150)
S_GROUP = np.arange(0, 7)  # contacts -0.6..-0.3 (e2_mid_gamma S band)
D_GROUP = np.arange(15, 21)  # contacts 0.15..0.4 (e2_mid_gamma D band)
PAIRS = ((0, 1), (0, 2), (1, 2))  # SM, SD, MD for units ordered S, M, D
PHI_MIN = {"r_ab": 0.05, "r_gm": 0.05, "G": 0.1}


def load_x(tag: str, rd=mf.D):
    """(x [T, U] at dt, dt_ms, discard_s, units, K, n_E) exactly as e2_scorer.unit_spectra before discard; discard_s
    is the one the scorer recorded in the run's verdict."""
    rd = Path(rd)
    z = np.load(rd / f"{tag}.npz")
    rec = json.loads((rd / f"{tag}.json").read_text(encoding="utf-8"))
    motif = json.loads((rd / f"{tag}_verdict.json").read_text(encoding="utf-8"))  # tracked t8_ref has no _motif.json
    units = list(rec["units"]) if "units" in rec else list(rec["sizes"])
    depth = rec.get("depth_rel_L4") or mf.cs.layout("e2_3unit")[3]
    x = mf.rws(z["g_nS"].astype(np.float64), rec["dt_ms"], rec, units)
    zu = np.array([depth[u] for u in units])
    K = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * mf.SIGMA ** 2))
    n_e = np.array([rec["sizes"][u]["E"] for u in units], dtype=float)
    return x, rec["dt_ms"], float(motif["discard_s"]), units, K, n_e


def spectra(x: np.ndarray, dt_ms: float, discard_s: float) -> np.ndarray:
    """Window-mean S [f, U, U] as e2_scorer.unit_spectra: discard, 1 ms bin means, 1 s DPSS windows."""
    x = x[int(round(discard_s * 1000.0 / dt_ms)):]
    k = int(round(1.0 / dt_ms))
    n1 = x.shape[0] // k
    x = x[: n1 * k].reshape(n1, k, -1).mean(axis=1)
    if n1 < 1000:
        raise ValueError(f"{n1} ms after discard; needs 1000-sample windows")
    _, S = mf.cross_spectra(x, 1000.0, 1000)
    return S.mean(axis=0)


def measures(S: np.ndarray, K: np.ndarray) -> dict:
    """Depth-normalized r_ab, r_gm; within-depth W and G; per-unit B; coherence per pair and band."""
    R = sc.rp_map(S, K)
    r_ab, r_gm = sc.band_r(R, mf.BANDS[mf.FIG_BANDS])
    P = mf.probe_power(S, K)[:, F]
    W = np.log(P[:, AB].sum(axis=1) / P[:, GM].sum(axis=1))
    auto = np.real(np.einsum("fuu->fu", S))[F]
    B = np.log(auto[AB].sum(axis=0) / auto[GM].sum(axis=0))
    coh = {}
    for u, v in PAIRS:
        c = np.abs(S[F, u, v]) ** 2 / (auto[:, u] * auto[:, v])
        coh[f"{u}{v}"] = {"ab": float(c[AB].mean()), "gm": float(c[GM].mean())}
    return {"r_ab": float(r_ab), "r_gm": float(r_gm), "G": float(W[S_GROUP].mean() - W[D_GROUP].mean()),
            "W": W.tolist(), "B": B.tolist(), "coh": coh}


def gain_null(S_ref: np.ndarray, S_c: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(a_u, S_null, rho_u): log-space least-squares constant gain per unit, S_null = sqrt(a_u a_v) S_ref, and the RMS
    log residual of the control auto-spectrum about a_u S_ref over 1..150 Hz."""
    ar = np.real(np.einsum("fuu->fu", S_ref))[F]
    ac = np.real(np.einsum("fuu->fu", S_c))[F]
    lr = np.log(ac / ar)
    a = np.exp(lr.mean(axis=0))
    rho = np.sqrt(((lr - np.log(a)[None]) ** 2).mean(axis=0))
    return a, S_ref * np.sqrt(np.outer(a, a))[None], rho


def per_seed(S_ref, S_c, K, n_ref, n_c) -> dict:
    m_ref, m_c = measures(S_ref, K), measures(S_c, K)
    a, S_null, rho = gain_null(S_ref, S_c)
    m_null = measures(S_null, K)
    out = {"a": a.tolist(), "power_ratio_1_150": (np.real(np.einsum("fuu->u", S_c[F]))
                                                   / np.real(np.einsum("fuu->u", S_ref[F]))).tolist(),
           "nE_ratio": (n_c / n_ref).tolist(), "rho": rho.tolist(),
           "D": (np.array(m_ref["B"]) - np.array(m_c["B"])).tolist(), "e": {}, "phi": {}, "X": {}}
    for X in ("r_ab", "r_gm", "G"):
        out["X"][X] = {"ref": m_ref[X], "control": m_c[X], "null": m_null[X]}
        out["e"][X] = m_c[X] - m_null[X]
        d = m_ref[X] - m_c[X]
        out["phi"][X] = (m_ref[X] - m_null[X]) / d if abs(d) > PHI_MIN[X] else None
    out["dC"] = {p: {b: m_ref["coh"][p][b] - m_c["coh"][p][b] for b in ("ab", "gm")} for p in m_ref["coh"]}
    out["W"] = {"ref": m_ref["W"], "control": m_c["W"], "null": m_null["W"]}
    return out


def screen(y) -> str:
    """T8 descriptive screen: 'nonzero' iff all share a sign and |mean| > 2 SD/sqrt(n) (ddof 1)."""
    y = np.asarray(y, dtype=float)
    same = bool(np.all(y > 0) or np.all(y < 0))
    return "nonzero" if same and abs(y.mean()) > 2 * y.std(ddof=1) / np.sqrt(y.size) else "no consistent difference"


def classify(e_label: str, d_any: bool, c_any: bool) -> str:
    """Sealed outcome table; rows are exhaustive and non-overlapping."""
    e_nz = e_label == "nonzero"
    if d_any:
        return "composition change"
    if c_any:
        return "coherence change (collective-dynamics candidate)" if e_nz else "coherence flag only"
    return "unexplained by gain, band ratio or coherence" if e_nz else "amplitude-consistent"


def summarize(seeds: list[dict], units: list[str]) -> dict:
    lab_D = {u: screen([s["D"][i] for s in seeds]) for i, u in enumerate(units)}
    lab_C = {p: {b: screen([s["dC"][p][b] for s in seeds]) for b in ("ab", "gm")} for p in seeds[0]["dC"]}
    d_any = any(v == "nonzero" for v in lab_D.values())
    c_any = any(v == "nonzero" for p in lab_C.values() for v in p.values())
    out = {"D_label": lab_D, "dC_label": lab_C, "X": {}}
    for X in ("r_ab", "r_gm", "G"):
        e = [s["e"][X] for s in seeds]
        lab = screen(e)
        out["X"][X] = {"e": e, "e_label": lab, "phi": [s["phi"][X] for s in seeds], "class": classify(lab, d_any, c_any)}
    out["rho"] = {u: [s["rho"][i] for s in seeds] for i, u in enumerate(units)}
    return out


def bandpass_boost(x: np.ndarray, dt_ms: float, unit: int) -> np.ndarray:
    """Known positive: x_unit + 2 * bandpass_{50-150 Hz}(x_unit) at fs = 1000 / dt_ms (10 kHz)."""
    sos = butter(4, (50, 150), "bandpass", fs=1000.0 / dt_ms, output="sos")
    y = x.copy()
    y[:, unit] = x[:, unit] + 2.0 * sosfiltfilt(sos, x[:, unit])
    return y


def checks(ref_tags: list[str], rd=mf.D) -> dict:
    g = np.array([0.55, 1.0, 1.92])
    neg, pos = [], []
    for tag in ref_tags:
        x, dt, disc, units, K, n_e = load_x(tag, rd)
        S_ref = spectra(x, dt, disc)
        s_neg = per_seed(S_ref, spectra(x * g[None], dt, disc), K, n_e, n_e)
        neg.append({"a_rel_err": (np.abs(np.array(s_neg["a"]) / g ** 2 - 1)).max(),
                    "e_max": max(abs(v) for v in s_neg["e"].values()), "D_max": max(abs(v) for v in s_neg["D"]),
                    "rho_max": max(s_neg["rho"]),
                    "dC_max": max(abs(v) for p in s_neg["dC"].values() for v in p.values())})
        pos.append(per_seed(S_ref, spectra(bandpass_boost(x, dt, units.index("D")), dt, disc), K, n_e, n_e))
    neg_pass = all(r["a_rel_err"] < 1e-9 and r["e_max"] < 1e-9 and r["D_max"] < 1e-9 and r["rho_max"] < 1e-9
                   and r["dC_max"] < 1e-9 for r in neg)
    iD = units.index("D")
    dD = [s["D"][iD] for s in pos]
    e_rgm = [s["e"]["r_gm"] for s in pos]
    e_G = [s["e"]["G"] for s in pos]
    pos_pass = (screen(dD) == "nonzero" and screen(e_rgm) == "nonzero" and np.mean(e_rgm) < 0
                and screen(e_G) == "nonzero" and np.mean(e_G) > 0)
    return {"known_negative": {"per_seed": neg, "pass": bool(neg_pass)},
            "known_positive": {"D_D": dD, "e_r_gm": e_rgm, "e_G": e_G, "a_D": [s["a"][iD] for s in pos],
                               "labels": {"D_D": screen(dD), "e_r_gm": screen(e_rgm), "e_G": screen(e_G)},
                               "pass": bool(pos_pass)},
            "pass": bool(neg_pass and pos_pass)}


def decompose(prefixes: dict[str, str], rd=mf.D) -> dict:
    ref = {s: load_x(f"{prefixes['ref']}_n4000_s{s}_T8", rd) for s in SEEDS}
    S_ref = {s: spectra(*ref[s][:3]) for s in SEEDS}
    units = ref[1][3]
    out = {"units": units, "arms": {}}
    for arm, pre in prefixes.items():
        if arm == "ref":
            continue
        seeds = []
        for s in SEEDS:
            x, dt, disc, u_c, K, n_c = load_x(f"{pre}_n4000_s{s}_T8", rd)
            if u_c != units:
                raise ValueError(f"{arm} s{s}: units {u_c} != {units}")
            seeds.append(per_seed(S_ref[s], spectra(x, dt, disc), ref[s][4], ref[s][5], n_c))
        out["arms"][arm] = {"per_seed": seeds, "summary": summarize(seeds, units)}
    return out


def main(argv=None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    mode, out = argv[0], Path(argv[1])
    if mode == "checks":
        res = checks(argv[2:])
    elif mode == "decompose":
        res = decompose(dict(a.split("=", 1) for a in argv[2:]))
    else:
        raise SystemExit(__doc__)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k in ("pass",)} or {"written": str(out)}))


if __name__ == "__main__":
    main()
