#!/usr/bin/env python3
"""Zero-GPU mechanistic separation of morphological transfer-function dispersion from cross-cell coherence."""
from __future__ import annotations

import gc
import json
import pathlib
import sys
import time
from typing import Any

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
import lansa_nulls_rws_scan as rws  # noqa: E402
import pve_kin_1b_stage1_analyze as s1  # noqa: E402
from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402

FREQS = sc.F.astype(np.float64)
B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
TGT_AB = sc.PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = sc.PROTO[:, B_GM40].mean(axis=1)

IDX_S = int(np.argmin(np.abs(mf.CHANNELS - (-0.40))))
IDX_D = int(np.argmin(np.abs(mf.CHANNELS - 0.30)))

OUT_JSON = ROOT / "results" / "lansa_divergence" / "coherence_vs_dispersion_analysis.json"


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


def run_all() -> dict[str, Any]:
    t0 = time.time()
    sealed_ra = json.loads((ROOT / "results/lansa_nulls/forward_lfp_route_a/summary.json").read_text(encoding="utf-8"))
    prim_inv, pinned_shas = n0r.load_primary_archive_inventory()
    s2_runs = [(c, a, s, npz, js) for (c, a, s, npz, js) in prim_inv if c == "Stage2" and a == "Ref"]
    if len(s2_runs) != 10:
        raise RuntimeError(f"Expected 10 Stage2:Ref runs, found {len(s2_runs)}")

    zu_rws = np.array([ra.K015_DEPTH[u] for u in ra.MODULES], dtype=np.float64)
    K_rws_3 = np.exp(-((mf.CHANNELS[:, None] - zu_rws[None, :]) ** 2) / (2.0 * 0.15 ** 2))

    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    uniform_rhos = (0.0, 0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0)
    m_eff_list = (50, 500, 5000)
    lambda_c_mm_list = (0.02, 0.05, 0.10, 0.25, 0.50, None)
    factor_keys = (
        "uniform_0p01",
        "deep_enhanced",
        "superficial_enhanced",
        "deep_only_coherent",
        "band_differential_ab0p05_gm0p005",
    )

    pop_data: dict[str, dict[str, Any]] = {}
    max_kcl = 0.0
    for area in areas:
        pd = sgf.draw_heterogeneous_macaque_population(
            area, mf.CHANNELS, FREQS, tuple(ra.CHANNEL_ORDER), n_cells=50, seed=20261210
        )
        max_kcl = max(max_kcl, pd["max_kirchhoff_err"])
        pop_data[area] = pd

    r0_vals: list[float] = []
    acc_unif: dict[str, dict[str, dict[str, list[tuple[float, float, float]]]]] = {
        a: {str(m): {f"{r:g}": [] for r in uniform_rhos} for m in m_eff_list} for a in areas
    }
    acc_depth: dict[str, dict[str, list[tuple[float, float, float]]]] = {
        a: {("inf" if lc is None else f"{lc:g}"): [] for lc in lambda_c_mm_list} for a in areas
    }
    acc_factor: dict[str, dict[str, list[tuple[float, float, float]]]] = {
        a: {fk: [] for fk in factor_keys} for a in areas
    }

    max_uniform_direct_rel_err = 0.0
    min_psd_eig = float("inf")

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

        for area in areas:
            pd = pop_data[area]
            res = sgf.evaluate_cross_cell_coherence_vs_dispersion(
                pd["K_pop"],
                S_mean,
                tuple(ra.CHANNEL_ORDER),
                pd["z_somas_by_layer"],
                FREQS,
                uniform_rhos=uniform_rhos,
                m_eff_list=m_eff_list,
                lambda_c_mm_list=lambda_c_mm_list,
            )
            max_uniform_direct_rel_err = max(max_uniform_direct_rel_err, res["uniform_direct_rel_err"])
            min_psd_eig = min(min_psd_eig, res["min_psd_eig"])

            for m_key, rmap in res["uniform_maps"].items():
                for r_key, P_map in rmap.items():
                    acc_unif[area][m_key][r_key].append(_score_power_map(P_map))
            for l_key, P_map in res["depth_maps"].items():
                acc_depth[area][l_key].append(_score_power_map(P_map))
            for f_key, P_map in res["factor_maps"].items():
                acc_factor[area][f_key].append(_score_power_map(P_map))

        del g_nS, ga, gg, Fa, Fg, Flm, Slm, g_9, F_g, I_65, S_mean
        gc.collect()

    r0_ab = float(np.mean(r0_vals))
    sealed_ab = float(sealed_ra["groups"]["Stage2:Ref"]["rws"]["Lminus_s015"]["mean_r_ab"])
    parity_rung0_err = abs(r0_ab - sealed_ab)
    if parity_rung0_err >= 1e-12:
        raise RuntimeError(f"Rung 0 parity failed: {r0_ab} vs {sealed_ab}")

    areas_out: dict[str, Any] = {}
    for area in areas:
        areas_out[area] = {
            "n_cells": pop_data[area]["n_cells"],
            "uniform_coherence_sweep": {
                m_key: {r_key: _agg_cell(vals) for r_key, vals in rmap.items()}
                for m_key, rmap in acc_unif[area].items()
            },
            "depth_localized_coherence": {
                l_key: _agg_cell(vals) for l_key, vals in acc_depth[area].items()
            },
            "layer_and_band_differential_factor_m500": {
                f_key: _agg_cell(vals) for f_key, vals in acc_factor[area].items()
            },
        }

    out = {
        "schema": "lansa_coherence_vs_dispersion_v1",
        "model_scope": (
            "Parameterizes cross-cell neuronal coherence under a shared single-population "
            "9-channel source covariance S(f) across heterogeneous morphological transfer functions K_m(z, f); "
            "does NOT independently estimate arbitrary cross-cell covariance from single-cell traces."
        ),
        "n_archives": len(s2_runs),
        "parity_rung0_err": parity_rung0_err,
        "max_kirchhoff_err": max_kcl,
        "max_uniform_direct_rel_err": max_uniform_direct_rel_err,
        "min_psd_eig": min_psd_eig,
        "runtime_sec": float(time.time() - t0),
        "areas": areas_out,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all()
    print(json.dumps({
        "parity_rung0_err": res["parity_rung0_err"],
        "max_kirchhoff_err": res["max_kirchhoff_err"],
        "max_uniform_direct_rel_err": res["max_uniform_direct_rel_err"],
        "min_psd_eig": res["min_psd_eig"],
        "runtime_sec": res["runtime_sec"],
    }, indent=2))
