"""Unit tests for Fixation experimental readiness, trace vs. behavioral optima, engaged homeostasis, and FHB/UUB/GAS."""
from __future__ import annotations

import cmath
import json
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.experimental_readiness import (  # noqa: E402
    analyze_eligibility_trace_vs_behavior,
    critical_delay_pure_proportional_s,
    predict_delay_eligibility_phase,
    qualify_engaged_homeostasis,
)


def test_seed_2026_locked_in_readiness_module() -> None:
    with pytest.raises(ValueError, match="2026"):
        analyze_eligibility_trace_vs_behavior(seed=2026)
    with pytest.raises(ValueError, match="2026"):
        predict_delay_eligibility_phase(seed=2026)
    with pytest.raises(ValueError, match="2026"):
        qualify_engaged_homeostasis(seed=2026)


def test_pure_proportional_critical_delay_exact_root() -> None:
    for kp in (0.25, 0.5, 1.5, 3.0):
        tau = critical_delay_pure_proportional_s(kp, beta=0.5)
        w2 = 0.5 * (-0.25 + math.sqrt(0.0625 + 4.0 * kp * kp))
        w = math.sqrt(w2)
        s = complex(0.0, w)
        residual = s * s + 0.5 * s + kp * cmath.exp(-s * tau)
        assert abs(residual) < 1e-12


def test_experimental_readiness_receipt() -> None:
    res_path = ROOT / "results/fixation_boat/experimental_readiness_and_plasticity_phase.json"
    assert res_path.is_file(), f"Missing {res_path}"
    data = json.loads(res_path.read_text(encoding="utf-8"))
    assert data["zero_spiking_simulations"] is True
    assert data["held_out_seed_2026_touched"] is False

    # Theorem 8 optimality & finite-difference sensitivity match
    ato = data["trace_vs_behavior"]["analytical_trace_optimum"]
    assert abs(ato["first_order_residual_j_prime_u"]) < 1e-12
    assert ato["second_order_j_double_prime_u"] < 0.0
    assert ato["d_tau_e_d_tau_loop_fd_err"] < 1e-8
    assert ato["d_tau_e_d_t_iti_fd_err"] < 1e-8

    # Engaged homeostasis separation
    hc = data["engaged_homeostasis"]["conditions"]
    assert hc["H1_unengaged_control_cap"]["cap_engagement_fraction"] == 0.0
    assert hc["H1_unengaged_control_cap"]["kp_eff_restoring"] == pytest.approx(
        hc["H0_unconstrained_high_eta"]["kp_eff_restoring"], rel=1e-12
    )
    assert hc["H2_engaged_stabilizing_cap"]["cap_engagement_fraction"] > 0.15
    assert hc["H2_engaged_stabilizing_cap"]["acquisition_rate"] > hc["H0_unconstrained_high_eta"]["acquisition_rate"]
    assert hc["H2_engaged_stabilizing_cap"]["final_max_row_norm"] <= 0.60 + 1e-9
    assert hc["H3_overtight_cap_failure"]["cap_engagement_fraction"] > 0.40
    assert hc["H3_overtight_cap_failure"]["acquisition_rate"] < hc["H2_engaged_stabilizing_cap"]["acquisition_rate"]

    # FHB vs UUB vs GAS separation at T=10s vs T=200s
    reg = data["fhb_uub_gas_separation"]["regimes"]
    assert reg["GAS_damped_pd"]["horizons"]["T_200s"]["final_r"] < 1e-6
    uub_10 = reg["UUB_saturated_limit_cycle"]["horizons"]["T_10s"]["max_r"]
    uub_200 = reg["UUB_saturated_limit_cycle"]["horizons"]["T_200s"]["max_r"]
    assert abs(uub_200 - uub_10) < 0.5
    assert reg["FHB_only_slow_bias_drift"]["horizons"]["T_10s"]["max_r"] < 10.0
    assert reg["FHB_only_slow_bias_drift"]["horizons"]["T_200s"]["max_r"] > 25.0
    assert reg["FHB_only_weak_exp_instability"]["horizons"]["T_10s"]["max_r"] < 1.0
    assert reg["FHB_only_weak_exp_instability"]["horizons"]["T_200s"]["max_r"] > 100.0
