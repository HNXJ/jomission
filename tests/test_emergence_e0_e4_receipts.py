"""Receipt and anti-leakage regression tests for LANSA emergence E0-E4 battery."""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY_JSON = ROOT / "results" / "lansa_emergence" / "emergence_e0_e4_summary.json"
FIG_PNG = ROOT / "results" / "lansa_emergence" / "fig_emergence_e0_e4_overview.png"


def test_emergence_e0_e4_summary_complete_and_finite():
    assert SUMMARY_JSON.is_file(), f"Missing {SUMMARY_JSON}"
    assert FIG_PNG.is_file(), f"Missing {FIG_PNG}"
    d = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    assert d["schema"] == "jomission.lansa_emergence.e0_e4.v1"
    assert d["smoke"] is False
    assert d["backend"] == "gpu"
    arms = d["arms"]
    assert set(arms.keys()) == {"E0", "E1", "E2", "E3", "E4"}

    for aname, arm in arms.items():
        for cond in ("baseline", "held_out_1p5x"):
            c = arm[cond]
            assert c["n_seeds"] == 3, (aname, cond)
            assert math.isfinite(c["mean_abs_log_rate_err"])
            assert math.isfinite(c["sync_frac"])
            for k, v in c["neuronal_sl_mean"].items():
                assert math.isfinite(v), (aname, cond, k)
            for k, v in c["synaptic_proxy_rws_mean"].items():
                assert math.isfinite(v), (aname, cond, k)
            for rname, rv in c["physical_lfp_mean"].items():
                for k, v in rv.items():
                    assert math.isfinite(v), (aname, cond, rname, k)

        if aname != "E0":
            expected_perts = {"pv_silence", "sst_silence", "l4_isolate", "l4_kinetic_swap"}
            if arm["include_vip"]:
                expected_perts.add("vip_silence")
            assert expected_perts.issubset(set(arm["perturbations"].keys()))
            for pk, pv in arm["perturbations"].items():
                assert pv["n_seeds"] == 3, (aname, pk)
                assert math.isfinite(pv["neuronal_sl_mean"]["r_gm_40_100"])
