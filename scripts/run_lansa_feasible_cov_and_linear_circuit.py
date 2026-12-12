#!/usr/bin/env python3
"""LANSA Priorities 1 & 2:
1. Feasible inverse source-covariance family (rank sweep, regularized ensemble LOPO necessity, sparse-k, shared template)
2. Dale's-law & Allen-topology-constrained linearized stochastic cortical circuits (M0..M3)
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
from typing import Any

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.harness import gates as _harness_gates  # noqa: F401,E402
from jomission.laminar import emergence_adex as em  # noqa: E402
from jomission.laminar import linearized_circuit_realizability as lcr  # noqa: E402
from jomission.laminar import source_geometry_factorial as sgf  # noqa: E402

_YD = json.loads(em.PROTO_PATH.read_text(encoding="utf-8"))
CHANNELS = np.asarray(_YD["axes"]["bin_center_rel_L4"], dtype=np.float64)
FREQS = np.asarray(_YD["axes"]["freq_hz"], dtype=np.float64)
PROTO = np.asarray(_YD["Y"], dtype=np.float64).mean(axis=2)
CHANNEL_ORDER = (
    ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
    ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
    ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
)

B_AB = (FREQS >= 10.0) & (FREQS <= 30.0)
B_GM40 = (FREQS >= 40.0) & (FREQS <= 100.0)
TGT_AB = PROTO[:, B_AB].mean(axis=1)
TGT_GM40 = PROTO[:, B_GM40].mean(axis=1)

OUT_JSON = ROOT / "results" / "lansa_divergence" / "feasible_cov_and_linear_circuit_v1.json"


def _build_allen_mask_9x9() -> np.ndarray:
    probs = em._allen_collapse_probs(include_vip=False)
    ctypes = ("E", "PV", "SST")
    pop9 = [(lay, ct) for lay in ("S", "M", "D") for ct in ctypes]
    mask = np.zeros((9, 9), dtype=bool)
    for i, (lq, cq) in enumerate(pop9):
        for j, (lp, cp) in enumerate(pop9):
            mask[i, j] = float(probs.get((lp, cp, lq, cq), 0.0)) > 0.0
    return mask


def run_all() -> dict[str, Any]:
    t0 = time.time()
    areas = ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque")
    k_pop_by_area = {
        area: sgf.draw_heterogeneous_macaque_population(
            area, CHANNELS, FREQS, CHANNEL_ORDER, n_cells=50, seed=20261210
        )["K_pop"]
        for area in areas
    }

    part1 = lcr.analyze_feasible_covariance_family(
        k_pop_by_area, CHANNEL_ORDER, FREQS, TGT_AB, TGT_GM40, CHANNELS,
        gamma_cap=0.30, n_ensemble=8, seed=20261211,
    )

    allen_mask = _build_allen_mask_9x9()
    part2: dict[str, Any] = {}
    for variant in ("M0_full_dale_allen", "M1_no_interlaminar", "M2_no_SST", "M3_uniform_timescales"):
        part2[variant] = lcr.fit_linearized_dale_cortical_circuit(
            k_pop_by_area, CHANNEL_ORDER, FREQS, TGT_AB, TGT_GM40, CHANNELS, allen_mask,
            model_variant=variant, stability_margin_s=5.0, n_restarts=5, seed=20261211,
        )

    res = {
        "schema_version": "feasible_cov_and_linear_circuit_v1",
        "runtime_s": float(time.time() - t0),
        "allen_mask_9x9_nnz": int(np.sum(allen_mask)),
        "part1_feasible_covariance_family": part1,
        "part2_linearized_dale_circuits": part2,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, indent=1), encoding="utf-8")
    m0 = part2["M0_full_dale_allen"]["area_scores"]["V1_macaque"]
    print(f"DONE runtime={res['runtime_s']:.2f}s M0_V1=({m0['r_ab']:.4f}, {m0['r_gm40']:.4f})")
    return res


if __name__ == "__main__":
    run_all()
