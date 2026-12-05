#!/usr/bin/env python3
"""PVE-KIN-1b Stage 1 statistical analyzer and receipt generator (SEAL_PVE_KIN_1B_STAGE1.md).

Computes rate-invariant M_mod(50-80 Hz), secondary metrics, exact paired sign-flip tests (2^10 = 1024),
Holm-Bonferroni adjustment (m = 4), paired bootstrap 95% CIs, K1 synthetic checks, and full 60-run provenance audit.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.signal import welch
from scipy.signal.windows import hann

ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = ROOT / "outputs" / "pve_kin_1b_stage1"
CALIB_PATH = OUT_ROOT / "pilot" / "calibration.json"
SUMMARY_PATH = ROOT / "results" / "pve_kin_1b" / "stage1_summary.json"
RECEIPT_PATH = ROOT / "docs" / "receipts" / "pve_kin_1b_stage1_2026-12-05.md"

JAXFNE_SITE = "/mnt/d/repos/_work/_temp_jaxfne_351f6048"
ARM_ORDER = ("Ref_isoM", "A1_tau4p5_rm", "A2_tau3p0_rm", "C1_delay1p0_rm", "A1_tau4p5_Q40", "W1_tau8_matchA1")
SEEDS = tuple(range(11, 21))
PRIMARY_CONTRASTS = (
    ("A1_tau4p5_rm", "Ref_isoM", "A1_tau4p5_rm vs Ref_isoM"),
    ("A2_tau3p0_rm", "Ref_isoM", "A2_tau3p0_rm vs Ref_isoM"),
    ("C1_delay1p0_rm", "Ref_isoM", "C1_delay1p0_rm vs Ref_isoM"),
    ("A1_tau4p5_Q40", "W1_tau8_matchA1", "A1_tau4p5_Q40 vs W1_tau8_matchA1"),
)
GATE1_MIN_DB = 1.0
GATE1_ALPHA = 0.05


def welch_enbw_hz(fs: float = 500.0, nperseg: int = 500) -> float:
    w = hann(nperseg, sym=False)
    return float(fs * np.sum(w ** 2) / (np.sum(w) ** 2))


def bin_counts_2ms_hz(counts: np.ndarray, dt_ms: float, discard_s: float) -> np.ndarray:
    i0 = int(round(discard_s * 1000.0 / dt_ms))
    c = counts[i0:]
    k = int(round(2.0 / dt_ms))
    n_bins = c.shape[0] // k
    return c[: n_bins * k].reshape(n_bins, k, -1).sum(axis=1).astype(np.float64) * 500.0


def welch_1_150(x_2ms: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    f, pxx = welch(x_2ms, fs=500.0, nperseg=500, noverlap=250, scaling="spectrum", axis=0)
    sel = (f >= 1.0) & (f <= 150.0)
    return f[sel], pxx[sel]


def compute_m_mod_metrics(rates_per_neuron_2ms: np.ndarray, n_cells: int) -> dict:
    """Compute rate-invariant M_mod(50-80), M_mod(50-150), Poisson-floor ratio, 1/f residual, and spectrum."""
    f, pxx = welch_1_150(rates_per_neuron_2ms[:, None])
    p = pxx[:, 0]
    r_mean = float(rates_per_neuron_2ms.mean())
    enbw = welch_enbw_hz()
    p_pois = (2.0 * max(r_mean, 1e-12) / float(n_cells)) * enbw

    b50_80 = (f >= 50.0) & (f <= 80.0)
    b50_150 = (f >= 50.0) & (f <= 150.0)
    b4_150 = (f >= 4.0) & (f <= 150.0)
    fit_bg = ((f >= 15.0) & (f < 50.0)) | ((f > 80.0) & (f <= 150.0))

    r2 = max(r_mean ** 2, 1e-12)
    ex_80 = max(float((p[b50_80] - p_pois).mean()), 1e-12)
    ex_150 = max(float((p[b50_150] - p_pois).mean()), 1e-12)
    m_mod_80 = 10.0 * math.log10(ex_80 / r2)
    m_mod_150 = 10.0 * math.log10(ex_150 / r2)

    mod_spec_db = 10.0 * np.log10(np.maximum(p - p_pois, 1e-12) / r2)

    lf = np.log10(f)
    lp = np.log10(np.maximum(p, 1e-30))
    c_bg = np.polyfit(lf[fit_bg], lp[fit_bg], 1)
    res_80_db = 10.0 * (lp[b50_80] - np.polyval(c_bg, lf[b50_80]))

    return {
        "freqs_hz": f,
        "mod_spec_db": mod_spec_db,
        "mean_rate_hz": r_mean,
        "poisson_floor": float(p_pois),
        "m_mod_50_80_db": float(m_mod_80),
        "m_mod_50_150_db": float(m_mod_150),
        "poisson_ratio_50_80_mean": float(p[b50_80].mean() / max(p_pois, 1e-30)),
        "poisson_ratio_50_150_mean": float(p[b50_150].mean() / max(p_pois, 1e-30)),
        "over_1f_50_80_max_db": float(res_80_db.max()),
        "dom_freq_hz": float(f[b4_150][int(np.argmax(p[b4_150]))]),
    }


def exact_paired_sign_flip_p(diffs: np.ndarray) -> float:
    """Exact two-sided paired sign-flip permutation p-value (for n <= 16)."""
    d = np.asarray(diffs, dtype=np.float64)
    n = d.size
    obs = abs(float(d.mean()))
    if obs == 0.0:
        return 1.0
    signs = np.array(list(itertools.product((-1.0, 1.0), repeat=n)), dtype=np.float64)
    perm_means = np.abs((signs @ d) / float(n))
    return float(np.mean(perm_means >= obs - 1e-15))


def holm_bonferroni(p_vals: list[float]) -> list[float]:
    """Step-down Holm-Bonferroni adjusted p-values preserving input order."""
    m = len(p_vals)
    order = sorted(range(m), key=lambda i: p_vals[i])
    adj = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, p_vals[idx] * (m - rank))
        running_max = max(running_max, val)
        adj[idx] = running_max
    return adj


def paired_bootstrap_ci(diffs: np.ndarray, n_boot: int = 10000, seed: int = 0) -> list[float]:
    d = np.asarray(diffs, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, d.size, size=(n_boot, d.size))
    means = d[idx].mean(axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def evaluate_gate1(contrasts: list[dict], all_stable: bool) -> dict:
    passing = [c for c in contrasts if c["passes_gate1"]]
    best = max(contrasts, key=lambda c: c["mean_diff_db"])
    verdict = "PASS_ADVANCE_STAGE2" if (all_stable and len(passing) > 0) else "STOP_STAGE1"
    return {
        "verdict": verdict,
        "advance_stage2": verdict == "PASS_ADVANCE_STAGE2",
        "all_runs_stable": all_stable,
        "passing_contrasts": [c["label"] for c in passing],
        "best_contrast": best["label"],
        "best_mean_diff_db": best["mean_diff_db"],
        "best_p_holm": best["p_holm"],
    }


def k1_synthetic_check() -> dict:
    """Non-vacuous K1 checks: 2x rate invariance of M_mod, Poisson null, sign-flip p=2/1024, Holm, Gate 1."""
    rng = np.random.default_rng(12345)
    n_cells = 3668
    dt_bin = 0.002
    n_bins = 3000  # 6.0 s at 2 ms
    t = np.arange(n_bins) * dt_bin
    mod_wave = 1.0 + 0.20 * np.cos(2.0 * np.pi * 65.0 * t)

    lam1 = 2.0 * mod_wave
    lam2 = 4.0 * mod_wave
    lam_null = np.full(n_bins, 2.0)

    r1 = rng.poisson(n_cells * lam1 * dt_bin).astype(np.float64) / (n_cells * dt_bin)
    r2 = rng.poisson(n_cells * lam2 * dt_bin).astype(np.float64) / (n_cells * dt_bin)
    r_null = rng.poisson(n_cells * lam_null * dt_bin).astype(np.float64) / (n_cells * dt_bin)

    m1 = compute_m_mod_metrics(r1, n_cells)
    m2 = compute_m_mod_metrics(r2, n_cells)
    m0 = compute_m_mod_metrics(r_null, n_cells)
    rate_inv_diff_db = abs(m1["m_mod_50_80_db"] - m2["m_mod_50_80_db"])

    p_mono = exact_paired_sign_flip_p(np.full(10, 1.5))
    p_null = exact_paired_sign_flip_p(np.array([1.0, -1.0] * 5))
    holm_ex = holm_bonferroni([p_mono, 0.02, 0.20, 0.50])

    ok = (
        rate_inv_diff_db < 0.25
        and m1["m_mod_50_80_db"] > m0["m_mod_50_80_db"] + 10.0
        and abs(p_mono - 2.0 / 1024.0) < 1e-12
        and abs(p_null - 1.0) < 1e-12
        and abs(holm_ex[0] - (8.0 / 1024.0)) < 1e-12
    )
    return {
        "ok": ok,
        "m_mod_2hz_db": m1["m_mod_50_80_db"],
        "m_mod_4hz_db": m2["m_mod_50_80_db"],
        "m_mod_null_db": m0["m_mod_50_80_db"],
        "rate_invariance_diff_db": rate_inv_diff_db,
        "p_mono_10": p_mono,
        "p_null_10": p_null,
        "holm_first_m4": holm_ex[0],
    }


def assert_all_finite(obj: object, path: str = "root") -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            raise RuntimeError(f"Non-finite float at {path}: {obj}")
    elif isinstance(obj, dict):
        for k, val in obj.items():
            assert_all_finite(val, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, val in enumerate(obj):
            assert_all_finite(val, f"{path}[{i}]")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def analyze_run(arm: str, seed: int) -> tuple[dict, np.ndarray, np.ndarray]:
    tag = f"pve_kin1b_s1_{arm}_s{seed}"
    npz_p = OUT_ROOT / f"{tag}.npz"
    json_p = OUT_ROOT / f"{tag}.json"
    rec = json.loads(json_p.read_text(encoding="utf-8"))
    if rec.get("jaxfne_version") != "0.5.9":
        raise RuntimeError(f"{tag}: jaxfne_version={rec.get('jaxfne_version')} != 0.5.9")
    if not str(rec.get("jaxfne_file", "")).startswith(JAXFNE_SITE):
        raise RuntimeError(f"{tag}: jaxfne_file={rec.get('jaxfne_file')} not under {JAXFNE_SITE}")
    if rec.get("edge_delivery") != "event":
        raise RuntimeError(f"{tag}: edge_delivery={rec.get('edge_delivery')} != event")
    if rec.get("jax_devices") != ["cpu:0"]:
        raise RuntimeError(f"{tag}: jax_devices={rec.get('jax_devices')} != ['cpu:0']")
    if rec.get("git_dirty") is not False:
        raise RuntimeError(f"{tag}: git_dirty={rec.get('git_dirty')} != False")
    if rec.get("triple_drive") is not None:
        raise RuntimeError(f"{tag}: triple_drive={rec.get('triple_drive')} != None")

    with np.load(npz_p) as z:
        counts = z["counts"]
        keys = [str(k) for k in z["block_keys"]]
    dt_ms = float(rec["dt_ms"])
    sizes = rec["sizes"]["M"]
    rates_2ms = bin_counts_2ms_hz(counts, dt_ms, 2.0)

    idx_e = keys.index("M_E")
    idx_pv = keys.index("M_PV")
    idx_som = keys.index("M_SOM")
    n_e, n_pv, n_som = int(sizes["E"]), int(sizes["PV"]), int(sizes["SOM"])
    n_tot = n_e + n_pv + n_som

    r_e = rates_2ms[:, idx_e] / float(n_e)
    r_pv = rates_2ms[:, idx_pv] / float(n_pv)
    r_som = rates_2ms[:, idx_som] / float(n_som)
    r_all = (rates_2ms[:, idx_e] + rates_2ms[:, idx_pv] + rates_2ms[:, idx_som]) / float(n_tot)

    me_met = compute_m_mod_metrics(r_e, n_e)
    all_met = compute_m_mod_metrics(r_all, n_tot)
    stable = 0.1 <= me_met["mean_rate_hz"] <= 100.0

    row = {
        "tag": tag,
        "seed": seed,
        "layout": rec["layout"],
        "npz_sha256": sha256_file(npz_p),
        "M_E_rate_hz": me_met["mean_rate_hz"],
        "M_PV_rate_hz": float(r_pv.mean()),
        "M_SOM_rate_hz": float(r_som.mean()),
        "stable": stable,
        "m_mod_50_80_db": me_met["m_mod_50_80_db"],
        "m_mod_50_150_db": me_met["m_mod_50_150_db"],
        "poisson_ratio_50_80_mean": me_met["poisson_ratio_50_80_mean"],
        "poisson_ratio_50_150_mean": me_met["poisson_ratio_50_150_mean"],
        "over_1f_50_80_max_db": me_met["over_1f_50_80_max_db"],
        "dom_freq_hz": me_met["dom_freq_hz"],
        "all_m_mod_50_80_db": all_met["m_mod_50_80_db"],
        "all_dom_freq_hz": all_met["dom_freq_hz"],
    }
    return row, me_met["freqs_hz"], me_met["mod_spec_db"]


def main() -> int:
    k1 = k1_synthetic_check()
    if not k1["ok"]:
        raise RuntimeError(f"K1 failed: {k1}")

    cal = json.loads(CALIB_PATH.read_text(encoding="utf-8"))
    arms_out: dict[str, dict] = {}
    freqs_ref = None
    all_stable = True

    for arm in ARM_ORDER:
        runs = []
        specs = []
        for s in SEEDS:
            r, f, sp = analyze_run(arm, s)
            if freqs_ref is None:
                freqs_ref = f
            runs.append(r)
            specs.append(sp)
            if not r["stable"]:
                all_stable = False
        arms_out[arm] = {
            "wpeM": float(cal["arms"][arm]["wpeM"]),
            "mean_M_E_rate_hz": float(np.mean([r["M_E_rate_hz"] for r in runs])),
            "mean_M_PV_rate_hz": float(np.mean([r["M_PV_rate_hz"] for r in runs])),
            "mean_M_SOM_rate_hz": float(np.mean([r["M_SOM_rate_hz"] for r in runs])),
            "mean_m_mod_50_80_db": float(np.mean([r["m_mod_50_80_db"] for r in runs])),
            "std_m_mod_50_80_db": float(np.std([r["m_mod_50_80_db"] for r in runs], ddof=1)),
            "mean_m_mod_50_150_db": float(np.mean([r["m_mod_50_150_db"] for r in runs])),
            "mean_poisson_ratio_50_80": float(np.mean([r["poisson_ratio_50_80_mean"] for r in runs])),
            "mean_over_1f_50_80_max_db": float(np.mean([r["over_1f_50_80_max_db"] for r in runs])),
            "dom_freq_range_hz": [min(r["dom_freq_hz"] for r in runs), max(r["dom_freq_hz"] for r in runs)],
            "mean_all_m_mod_50_80_db": float(np.mean([r["all_m_mod_50_80_db"] for r in runs])),
            "mean_mod_spectrum_db": np.mean(specs, axis=0).tolist(),
            "runs": runs,
        }

    raw_ps = []
    contrasts = []
    for arm_a, arm_b, label in PRIMARY_CONTRASTS:
        va = np.array([r["m_mod_50_80_db"] for r in arms_out[arm_a]["runs"]], dtype=np.float64)
        vb = np.array([r["m_mod_50_80_db"] for r in arms_out[arm_b]["runs"]], dtype=np.float64)
        diffs = va - vb
        p_ex = exact_paired_sign_flip_p(diffs)
        raw_ps.append(p_ex)
        contrasts.append(
            {
                "arm_a": arm_a,
                "arm_b": arm_b,
                "label": label,
                "per_seed_diff_db": diffs.tolist(),
                "mean_diff_db": float(diffs.mean()),
                "sd_diff_db": float(diffs.std(ddof=1)),
                "boot_ci95_db": paired_bootstrap_ci(diffs),
                "p_exact": p_ex,
            }
        )
    holm_ps = holm_bonferroni(raw_ps)
    for c, ph in zip(contrasts, holm_ps):
        c["p_holm"] = ph
        c["passes_gate1"] = bool(c["mean_diff_db"] >= GATE1_MIN_DB and ph < GATE1_ALPHA and all_stable)

    gate1 = evaluate_gate1(contrasts, all_stable)
    summary = {
        "schema": "jomission.pve_kin_1b.stage1.v1",
        "seal": "docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE1.md",
        "n_seeds": len(SEEDS),
        "seeds": list(SEEDS),
        "k1": k1,
        "provenance": {
            "jaxfne_version": "0.5.9",
            "jaxfne_site": JAXFNE_SITE,
            "edge_delivery": "event",
            "device": "cpu:0",
            "n_runs_verified": len(ARM_ORDER) * len(SEEDS),
        },
        "visualization": {
            "V0": "results/viz/pve_kin_1b/jaxfne_network_hspice.png",
            "V1": "results/viz/pve_kin_1b/raster_initial_1000ms.png",
            "V2": "results/viz/pve_kin_1b/raster_final.png",
            "V3": "results/viz/pve_kin_1b/atlas/index.html",
        },
        "pilot_calibration": cal,
        "freqs_hz": freqs_ref.tolist(),
        "arms": arms_out,
        "contrasts": contrasts,
        "gate1": gate1,
    }
    assert_all_finite(summary)
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=1, allow_nan=False) + "\n", encoding="utf-8")

    lines = [
        "# Receipt: `PVE-KIN-1b` Stage 1 — Isolated-`M` `PV->E` Kinetics Gate (2026-12-05)",
        "",
        "- **Seal:** `docs/laminar_motif/SEAL_PVE_KIN_1B_STAGE1.md`",
        f"- **Gate 1 Verdict:** **`{gate1['verdict']}`** (best contrast: `{gate1['best_contrast']}`, $\\Delta M_{{\\text{{mod}}}} = {gate1['best_mean_diff_db']:+.4f}$ dB, $p_{{\\text{{Holm}}}} = {gate1['best_p_holm']:.6f}$)",
        f"- **Provenance:** `jaxfne 0.5.9` (`351f6048`, `{JAXFNE_SITE}`), `cpu:0`, `edge_delivery=event`, `60/60` runs verified (`git_dirty=False`, `triple_drive=None`, all finite, `all_runs_stable={all_stable}`).",
        f"- **K1 Synthetic Check:** PASS (`rate_invariance_diff={k1['rate_invariance_diff_db']:.4f} dB`, `p_mono={k1['p_mono_10']:.6f}`, `p_null={k1['p_null_10']:.6f}`, `holm_m4={k1['holm_first_m4']:.6f}`).",
        "- **Visualization Contract (`V0–V3`):**",
        "  - `V0`: `results/viz/pve_kin_1b/jaxfne_network_hspice.png`",
        "  - `V1`: `results/viz/pve_kin_1b/raster_initial_1000ms.png`",
        "  - `V2`: `results/viz/pve_kin_1b/raster_final.png`",
        "  - `V3`: `results/viz/pve_kin_1b/atlas/index.html` (`results/viz/pve_kin_1b/atlas/stage1_spectra_and_gate.png`)",
        "",
        "## 1. Pilot Rate-Matching Calibration (`s901, s902`, `ipvM = 0`)",
        "",
        "| Arm | `wpeM` | Pilot `M_E` (Hz) | Target Arm | Rel. Diff |",
        "|---|---|---|---|---|",
    ]
    for arm in ARM_ORDER:
        ca = cal["arms"][arm]
        lines.append(f"| `{arm}` | `{ca['wpeM']}` | `{ca['mean_M_E_hz']:.4f}` | `{ca['target_arm']}` | `{ca['rel_diff']:+.2%}` |")

    lines += [
        "",
        "## 2. Stage 1 Arm Summary (`s11..s20`, `n = 10` Paired Seeds)",
        "",
        "| Arm | `M_E` / `PV` / `SOM` (Hz) | $M_{\\text{mod}}(50\\text{--}80)$ (dB) | $M_{\\text{mod}}(50\\text{--}150)$ (dB) | Pois Ratio (50–80) | 1/f Peak (50–80, dB) | Dom Freq (Hz) |",
        "|---|---|---|---|---|---|---|",
    ]
    for arm in ARM_ORDER:
        a = arms_out[arm]
        lines.append(
            f"| `{arm}` | `{a['mean_M_E_rate_hz']:.3f}` / `{a['mean_M_PV_rate_hz']:.2f}` / `{a['mean_M_SOM_rate_hz']:.2f}` | "
            f"`{a['mean_m_mod_50_80_db']:+.3f} ± {a['std_m_mod_50_80_db']:.3f}` | `{a['mean_m_mod_50_150_db']:+.3f}` | "
            f"`{a['mean_poisson_ratio_50_80']:.2f}x` | `{a['mean_over_1f_50_80_max_db']:+.2f}` | "
            f"`{a['dom_freq_range_hz'][0]:.0f}–{a['dom_freq_range_hz'][1]:.0f}` |"
        )

    lines += [
        "",
        "## 3. Primary Contrasts ($M_{\\text{mod}}(50\\text{--}80)$ dB, Exact Sign-Flip $m = 4$ Holm)",
        "",
        "| Contrast | Mean $\\Delta$ (dB) | SD (dB) | 95% Boot CI (dB) | Exact $p$ | Holm $p$ | Gate 1 (`>=+1.0 dB` & $p_{\\text{Holm}}<0.05$) |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in contrasts:
        lines.append(
            f"| `{c['label']}` | `{c['mean_diff_db']:+.4f}` | `{c['sd_diff_db']:.4f}` | "
            f"`[{c['boot_ci95_db'][0]:+.4f}, {c['boot_ci95_db'][1]:+.4f}]` | "
            f"`{c['p_exact']:.6f}` | `{c['p_holm']:.6f}` | `{'PASS' if c['passes_gate1'] else 'FAIL'}` |"
        )

    RECEIPT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"PVE_KIN_1B_STAGE1_ANALYZED: verdict={gate1['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
