"""Unit tests for Fixation sign-flip assumption qualification, stochastic escape, and 3-regime separation."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.inference_qualification import clopper_pearson_ci, qualify_sign_flip_assumptions  # noqa: E402
from jomission.fixation_boat.stochastic_regimes import analyze_stochastic_escape_and_regimes  # noqa: E402


def test_seed_2026_forbidden_and_clopper_pearson_bounds() -> None:
    with pytest.raises(ValueError, match="2026"):
        qualify_sign_flip_assumptions(seed=2026)
    with pytest.raises(ValueError, match="2026"):
        analyze_stochastic_escape_and_regimes(seed=2026)

    lo, hi = clopper_pearson_ci(75, 2000)
    assert 0.0 <= lo <= 75 / 2000 <= hi <= 1.0
    assert clopper_pearson_ci(0, 100)[0] == 0.0
    assert clopper_pearson_ci(100, 100)[1] == 1.0


def test_confirmatory_inference_and_three_regimes_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/confirmatory_inference_and_escape.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True
    assert data["held_out_seed_2026_touched"] is False

    iq = data["inference_qualification"]
    for reg in ("symmetric_gaussian", "symmetric_heavy_tail_t3", "exchangeable_bounded_occupancy"):
        sf = iq["regimes"][reg]["methods"]["sign_flip_holm"]
        assert sf["controls_alpha_within_ci"] is True
        lo, hi = sf["ci95_clopper_pearson"]
        assert 0.0 <= lo <= sf["fwer"] <= hi <= 1.0
    assert iq["regimes"]["asymmetric_weak_null_violation"]["assumption_sign_symmetry_holds"] is False

    sr = data["stochastic_escape_and_regimes"]
    # Regime II gap: RMS <= 1.0 holds at much higher noise than behavioral P_esc(10s) <= 0.05
    assert sr["max_sigma_u_behavioral_pesc_le_005"] < sr["max_sigma_u_rms_le_1"]

    reg3 = sr["three_regime_separation"]["regime_III_linear_unstable_nonlinear_bounded_behavioral_failure"]
    assert reg3["linearly_stable"] is False
    assert reg3["nonlinearly_bounded"] is True
    assert reg3["behavioral_fixation_success"] is False
    assert reg3["linear_unconstrained_max_r"] > 20.0
    assert reg3["nonlinear_metrics"]["max_v_inf"] <= sr["v_bound_analytic"] + 1e-9
    assert reg3["nonlinear_metrics"]["max_p_inf"] <= sr["bound"] + 1e-9
