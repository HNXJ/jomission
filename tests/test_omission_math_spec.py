"""Tests for Paper III (Omission) mathematical specification and Theorem 1-3 numerical verification."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_MD = ROOT / "docs/subprojects/omission/OMISSION_MATHEMATICAL_SPEC_2026-12-09.md"
VER_JSON = ROOT / "results/omission_theory/omission_math_spec_verification.json"


def test_omission_spec_and_theorems_verified() -> None:
    assert SPEC_MD.exists()
    spec_txt = SPEC_MD.read_text(encoding="utf-8")
    for tok in ("D-OM-1", "D-OM-2", "D-OM-3", "AAAA", "AAAB", "AAAO", "Theorem 1", "Theorem 2", "Theorem 3"):
        assert tok in spec_txt

    assert VER_JSON.exists()
    data = json.loads(VER_JSON.read_text(encoding="utf-8"))
    assert data["empirical_omission_data_accessed"] is False
    assert data["omission_firewall_preserved"] is True
    assert data["reserved_owner_decisions"] == ["D-OM-1", "D-OM-2", "D-OM-3"]

    # Orthogonal 45 / 135 deg vectors
    assert abs(data["geometry"]["v_A_dot_v_B"]) < 1e-12

    # Theorem 1: memoryless controller fails
    t1 = data["theorem_1_memoryless_impossibility"]
    assert abs(t1["from_equilibrium"]["E_A_omit"]) < 1e-12
    assert abs(t1["delta_E_A_omit"]) < 1e-12

    # Theorem 2: normative predictive control cancels expected AAAA and overshoots on AAAO
    t2 = data["theorem_2_normative_predictive_control"]
    assert t2["aaaa_exact_cancellation"]["max_x_norm"] < 1e-12
    assert t2["aaao_overshoot"]["E_A_omit"] > 1.0
    assert abs(t2["aaao_overshoot"]["E_B_omit"]) < 1e-12
    assert t2["aaao_overshoot"]["disp_A_min"] < -0.01
    assert t2["delta_E_A_omit"] > 1.0

    # Theorem 3: minimal recurrent phase bank learns orthogonal directional predictions
    t3 = data["theorem_3_minimal_recurrent_substrate"]
    assert t3["d_mem"] >= 2
    assert t3["aaaa_trained_tested_on_aaao"]["E_A_omit"] > 0.5
    assert abs(t3["aaaa_trained_tested_on_aaao"]["E_B_omit"]) < 1e-3
    assert t3["aaab_trained_tested_on_aaao"]["E_B_omit"] > 0.3


def test_omission_two_context_and_lansa_substrate() -> None:
    sub_json = ROOT / "results/omission_theory/omission_two_context_and_lansa_substrate.json"
    assert sub_json.exists()
    sdata = json.loads(sub_json.read_text(encoding="utf-8"))
    assert sdata["empirical_omission_data_accessed"] is False
    assert sdata["omission_firewall_preserved"] is True
    assert sdata["reserved_owner_decisions"] == ["D-OM-1", "D-OM-2", "D-OM-3"]

    assert sdata["canonical_lansa_operator"]["tau_max_fast_s"] < 0.05
    subs = sdata["substrates"]
    assert subs["memoryless_null"]["delta_I_omit_norm"] == 0.0
    assert subs["lansa_fast_only"]["delta_I_omit_norm"] == 0.0
    slow = subs["lansa_with_adex_adaptation_and_slow_fb"]
    assert slow["M_AA"] > 1.0 and slow["M_BB"] > 1.0
    assert abs(slow["M_AB"]) < 1e-6 and abs(slow["M_BA"]) < 1e-2
    assert slow["delta_I_omit_norm"] > 1.5
    assert slow["slot4_target_R2"] > 0.2

    ab = sdata["causal_ablations_fixed_readout"]
    assert ab["ablate_slow_adaptation_and_fb"]["delta_I_omit_norm"] < ab["intact"]["delta_I_omit_norm"]
    assert ab["shuffle_slot4_temporal_state"]["slot4_target_R2"] < 0.0
    assert abs(ab["ablate_deep_layer_D"]["M_matrix"][1][0]) > 0.1
    assert abs(ab["ablate_interlaminar_coupling"]["M_matrix"][1][0]) > 0.1


def test_omission_theorem_repairs_and_shared_context() -> None:
    rep_json = ROOT / "results/omission_theory/omission_theorem_repairs_and_shared_context_2026-12-10.json"
    assert rep_json.exists()
    rdata = json.loads(rep_json.read_text(encoding="utf-8"))
    assert rdata["empirical_omission_data_accessed"] is False
    assert rdata["omission_firewall_preserved"] is True

    # Theorem 1 parameter-memory counterexample
    t1 = rdata["counterexample_t1_parameter_memory"]
    assert t1["distinct_weights_from_eq_delta_I"] == 0.0
    assert t1["shared_weights_off_eq_delta_I"] == 0.0
    assert t1["distinct_weights_off_eq_delta_I"] > 0.01

    # Theorem 2 non-invariant subspace counterexample
    t2a = rdata["counterexample_t2_noninvariant_subspace"]
    assert abs(t2a["invariant_E_B_omit"]) < 1e-12
    assert t2a["invariant_max_abs_xB"] < 1e-12
    assert abs(t2a["noninvariant_E_B_omit"]) > 0.05
    assert t2a["noninvariant_max_abs_xB"] > 0.01

    # Theorem 2 overdamped vs underdamped sign change
    t2b = rdata["counterexample_t2_underdamped_sign_change"]
    assert t2b["overdamped_dA2_ge_4mAkA"]["xA_post_t4_max"] < 0.0
    assert t2b["underdamped_dA2_lt_4mAkA"]["xA_valid_window_max"] < 0.0
    assert t2b["underdamped_dA2_lt_4mAkA"]["xA_post_t4_max_crosses_positive"] > 0.01

    # Shared-weight history-inferred context (zero oracle)
    sc = rdata["shared_weight_history_inferred_context"]
    assert sc["shared_frozen_weights"] is True
    assert sc["oracle_context_variable_used"] is False
    assert sc["M_AA"] > 1.0 and sc["M_BB"] > 1.0
    assert sc["M_AA"] - sc["M_BA"] > 0.8 and sc["M_BB"] - abs(sc["M_AB"]) > 0.8
    assert sc["delta_I_omit_norm"] > 1.5
