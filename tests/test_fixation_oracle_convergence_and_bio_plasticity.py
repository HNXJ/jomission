"""Read-only verification tests for Fixation FD oracle convergence & biological closed-loop plasticity."""
from __future__ import annotations

import inspect
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT = ROOT / "results" / "fixation_boat" / "stage1_oracle_convergence_and_bio_plasticity_2025.json"
SCRIPT = ROOT / "scripts" / "run_fixation_oracle_convergence_and_bio_plasticity.py"


def _load() -> dict:
    assert ARTIFACT.exists(), f"Missing artifact: {ARTIFACT}"
    return json.loads(ARTIFACT.read_text(encoding="utf-8"))


def test_provenance_seed_lock_and_no_oracle_in_bio_arms() -> None:
    d = _load()
    assert d["seed"] == 2025
    assert d["held_out_seed_2026_untouched"] is True
    assert d["k_v"] == 0.0
    assert d["jit_equivalence"]["bit_identical"] is True

    # Verify _run_bio_arm uses zero FD oracle / gradient calls
    import sys
    for p in (str(ROOT), str(ROOT / "scripts")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import run_fixation_oracle_convergence_and_bio_plasticity as mod
    src = inspect.getsource(mod._run_bio_arm)
    src_body = src.split('"""', 2)[-1]
    for forbidden in ("oracle", "_add_iso_basis", "eps_grid", "normative_J"):
        assert forbidden not in src_body, f"Forbidden oracle reference {forbidden!r} in _run_bio_arm"


def test_part1_fd_oracle_convergence_and_recruitment_diag() -> None:
    d = _load()
    p1 = d["part1_oracle_convergence_and_recruitment_diag"]
    conv = p1["fd_oracle_convergence"]
    for wlabel in ("W_ep15", "W_ep100"):
        assert math.isfinite(conv[wlabel]["j_center"])
        sweep = conv[wlabel]["eps_sweep"]
        assert [r["eps"] for r in sweep] == [0.02, 0.04, 0.08, 0.16]
        for r in sweep:
            assert math.isfinite(r["g_p_oracle"])
            assert math.isfinite(r["g_d_oracle"])

    op = p1["pool_operating_point"]
    assert op["recruit_offsets"]["tonic_rate_hz"] > op["homogeneous"]["tonic_rate_hz"]
    assert op["effective_lif_slope_ratio"] > 0.0

    align = p1["recruitment_alignment_15ep"]
    for arm in ("homog_fast_elig", "recruit_raw_eta", "recruit_sens_norm_eta"):
        row = align[arm]
        for k in ("post_dev_rms", "raw_dw_norm_mean", "oracle_cosine_mean", "oracle_kd_sign_match_frac"):
            assert math.isfinite(row[k])


def test_part2_six_biological_arms_finite() -> None:
    d = _load()
    p2 = d["part2_biological_closed_loop_arms"]
    expected = (
        "R0_baseline_homog",
        "R1_fast_elig_homog",
        "R2_recruit_sens_norm_eta",
        "R3_recruit_rate_init_and_sens_norm",
        "R4_staged_recruitment",
        "R5_timescale_separated_episodic",
    )
    assert set(p2.keys()) == set(expected)
    for arm in expected:
        row = p2[arm]
        assert 0.0 <= row["stability_occupancy_S"] <= 1.0
        assert math.isfinite(row["ep40_alpha"])
        assert math.isfinite(row["ep60_alpha"])
        for ep_key in ("ep40_eval", "ep60_eval"):
            ev = row[ep_key]
            assert ev["n_starts"] == 20
            assert 0.0 <= ev["sustained_fixation_rate"] <= 1.0
            assert 0.0 <= ev["acquisition_rate"] <= 1.0
            assert math.isfinite(ev["normative_J_mean"])
