"""Read-only regression and planted-defect tests for LANSA feasible covariance family & Dale/Allen linear circuits."""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.laminar import linearized_circuit_realizability as lcr  # noqa: E402

RECEIPT_PATH = ROOT / "results" / "lansa_divergence" / "feasible_cov_and_linear_circuit_v1.json"


def test_feasible_cov_and_linear_circuit_receipt() -> None:
    assert RECEIPT_PATH.exists(), f"Missing receipt: {RECEIPT_PATH}"
    data = json.loads(RECEIPT_PATH.read_text(encoding="utf-8"))
    assert data["schema_version"] == "feasible_cov_and_linear_circuit_v1"

    p1 = data["part1_feasible_covariance_family"]
    for area in ("V1_macaque", "V4_IT_macaque", "dlPFC_macaque"):
        for rk in ("rank_1", "rank_2", "rank_3", "rank_5"):
            row = p1["rank_sweep"][area][rk]
            assert row["S_ab_stats"]["min_eig"] >= -1e-10
            assert row["S_gm_stats"]["min_eig"] >= -1e-10
            assert row["S_ab_stats"]["max_offdiag_coherency"] <= 0.30 + 1e-6
    assert len(p1["v1_pair_necessity_top12"]) == 12
    for k in ("k_0", "k_1", "k_2", "k_3", "k_6"):
        assert k in p1["v1_sparse_k_complexity"]
    assert "V1_macaque" in p1["shared_cross_area_template"]["per_area"]

    p2 = data["part2_linearized_dale_circuits"]
    for variant in ("M0_full_dale_allen", "M1_no_interlaminar", "M2_no_SST", "M3_uniform_timescales"):
        row = p2[variant]
        assert row["hurwitz_stable"] is True
        assert row["max_real_eig_A_s_inv"] <= -5.0 + 1e-6
        assert row["dale_sign_violations"] == 0
        assert row["mask_violations"] == 0
        assert row["min_eig_S_I"] >= -1e-10


def test_planted_linear_circuit_invariants() -> None:
    rng = np.random.default_rng(19)
    freqs = np.arange(1, 151, dtype=np.float64)
    channels = np.linspace(-0.5, 0.5, 16)
    ch_ord = (
        ("S", "AMPA"), ("S", "PV"), ("S", "SST"),
        ("M", "AMPA"), ("M", "PV"), ("M", "SST"),
        ("D", "AMPA"), ("D", "PV"), ("D", "SST"),
    )
    k_by_area = {"V1_macaque": rng.normal(size=(4, 16, 150, 9)) + 1j * rng.normal(size=(4, 16, 150, 9))}
    mask = np.eye(9, dtype=bool)
    mask[0, 1] = True
    mask[1, 0] = True
    mask[6, 8] = True
    mask[8, 6] = True
    res = lcr.fit_linearized_dale_cortical_circuit(
        k_by_area, ch_ord, freqs, np.linspace(-1.0, 1.0, 16), np.linspace(1.0, -1.0, 16),
        channels, mask, model_variant="M0_full_dale_allen", stability_margin_s=5.0, n_restarts=1, seed=3,
    )
    assert res["hurwitz_stable"] is True
    assert res["dale_sign_violations"] == 0
    assert res["mask_violations"] == 0
    assert res["min_eig_S_I"] >= -1e-10
