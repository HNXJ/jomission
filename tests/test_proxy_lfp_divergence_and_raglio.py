"""Receipt and invariant tests for Lane B proxy-LFP divergence and Raglio causal kernel."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results" / "lansa_divergence" / "proxy_lfp_divergence_and_raglio_summary.json"
OUT_FIG = ROOT / "results" / "lansa_divergence" / "fig_proxy_lfp_divergence_and_raglio.png"


def test_lane_b_summary_parity_and_finite():
    assert OUT_JSON.is_file(), f"Missing {OUT_JSON}"
    assert OUT_FIG.is_file(), f"Missing {OUT_FIG}"
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert d["schema"] == "jomission.lansa_divergence.lane_b.v1"

    b1 = d["part_b1_frozen_7rung"]
    assert b1["parity_rung0_err"] < 1e-12
    assert b1["coherence_algebraic_max_err"] < 1e-12
    for rname, rvals in b1["rungs"].items():
        for k, v in rvals.items():
            assert math.isfinite(v), (rname, k)

    b2 = d["part_b2_currents_and_raglio"]
    assert b2["n_seeds"] == 3
    for ck, cv in b2["frozen_current_replay_gt200"].items():
        assert math.isfinite(cv["r_ab"]) and math.isfinite(cv["r_gm_40_100"]), ck
    for cond, pdict in b2["raglio_causal_fir"].items():
        for pname, pvals in pdict.items():
            assert math.isfinite(pvals["rho_test"]) and math.isfinite(pvals["r2_test"]), (cond, pname)
            assert abs((pvals["fast_0_30ms_share"] + pvals["slow_30_300ms_share"]) - 1.0) < 1e-6
