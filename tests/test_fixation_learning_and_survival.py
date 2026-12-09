"""Unit tests for Fixation inference alternatives, KM survival/RMST, boundedness & 3-factor learning."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.confirmatory_inference import qualify_asymmetric_alternatives  # noqa: E402
from jomission.fixation_boat.plasticity_learning import (  # noqa: E402
    eligibility_two_sided_window,
    simulate_three_factor_learning_mechanisms,
)
from jomission.fixation_boat.survival_and_boundedness import (  # noqa: E402
    analyze_survival_and_intrinsic_boundedness,
    kaplan_meier_rmst,
)


def test_seed_2026_locked_everywhere() -> None:
    with pytest.raises(ValueError, match="2026"):
        qualify_asymmetric_alternatives(seed=2026)
    with pytest.raises(ValueError, match="2026"):
        analyze_survival_and_intrinsic_boundedness(seed=2026)
    with pytest.raises(ValueError, match="2026"):
        simulate_three_factor_learning_mechanisms(seed=2026)


def test_kaplan_meier_rmst_exact_step_and_two_sided_tau_e() -> None:
    times = np.array([2.0, 5.0, 10.0, 10.0])
    events = np.array([True, True, False, False])
    km = kaplan_meier_rmst(times, events, horizon_s=10.0)
    # S=1.0 on [0,2] -> 2.0; S=0.75 on [2,5] -> 2.25; S=0.5 on [5,10] -> 2.5 => RMST = 6.75
    assert math.isclose(km["rmst_s"], 6.75, rel_tol=1e-12)
    assert math.isclose(km["S_horizon"], 0.50, rel_tol=1e-12)

    win = eligibility_two_sided_window(tau_loop_s=0.06, iti_ms=2000.0)
    expected_opt = 2.0 / math.log(1.0 + 2.0 / 0.06)
    assert math.isclose(win["tau_e_double_star_exact_s"], expected_opt, rel_tol=1e-12)
    grid_best = max(win["curve"], key=lambda r: r["net_clean_efficiency"])["tau_e_s"]
    assert abs(win["tau_e_double_star_exact_s"] - grid_best) < 0.05


def test_learning_survival_and_inference_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/learning_survival_and_inference.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True
    assert data["held_out_seed_2026_touched"] is False

    # Design-exchangeable skewed marginals still satisfy sign-flip CI compatibility
    inf = data["inference_alternatives"]
    assert inf["ci_compatibility_not_proof"] is True
    sf_des = inf["regimes"]["design_exchangeable_skewed"]["methods"]["sign_flip_holm"]
    assert sf_des["ci_compatible_with_alpha"] is True

    # Survival & boundedness separation
    sb = data["survival_and_boundedness"]
    rmsts = [r["rmst_s"] for r in sb["km_noise_sweep"]]
    assert rmsts[0] > rmsts[-1]
    bs = sb["boundedness_separation"]
    assert bs["intrinsic_linear_stable_no_box"]["mean_final_r"] < 0.01
    assert bs["intrinsic_nonlinear_limit_cycle_no_box"]["max_v_inf"] <= 12.0 + 1e-9
    assert bs["constraint_enforced_bias_drift_unboxed"]["max_r"] > 11.0
    assert bs["constraint_enforced_bias_drift_boxed"]["max_p_inf"] <= 10.0 + 1e-9

    # Three-factor learning: S4 learns positive restoring gain and beats S1, S2, S6, S7
    conds = data["three_factor_learning_mechanisms"]["conditions"]
    assert conds["S4_rpe_homeostatic"]["final"]["kp_eff_restoring"] > 0.1
    assert conds["S4_rpe_homeostatic"]["final"]["mean_occupancy"] > conds["S1_static"]["final"]["mean_occupancy"]
    assert conds["S4_rpe_homeostatic"]["final"]["mean_occupancy"] > conds["S2_uncentered_hebbian"]["final"]["mean_occupancy"]
    assert conds["S6_case1_unsigned"]["final"]["kp_eff_restoring"] == 0.0
    assert conds["S7_case3_scalar"]["final"]["kp_eff_restoring"] == 0.0
