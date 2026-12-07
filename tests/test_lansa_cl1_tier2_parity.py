#!/usr/bin/env python3
"""Tests for CL1 Tier 2 runtime vs canonical JaxFNE Phase A targeted parity."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))


def test_cl1_tier2_parity_receipts_and_no_rerun():
    p = ROOT / "results" / "lansa_nulls" / "cl1_tier2_parity" / "parity_summary.json"
    doc = json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema"] == "jomission.cl1_tier2_parity.v1"
    assert doc["zero_new_biological_simulations"] is True
    assert doc["gates"]["all_ok"] is True
    assert doc["tier2_regime_parity"]["exact_bitwise_parity"] is True
    assert doc["tier2_regime_parity"]["total_spikes_exercised"] > 0
    assert doc["tier2_regime_parity"]["max_abs_diff_all_fields"] == 0.0
    assert doc["tier2_production_immunity"]["n_production_receipts_checked"] == 64
    assert doc["tier2_production_immunity"]["all_64_runs_immune_to_d0_bug"] is True
    assert doc["rerun_recommendation"].startswith("NO_RERUN_NEEDED")
    assert doc["consequential_differences"]["per_edge_compartment_routing"]["supported_in_db690e40"] is True
    assert doc["consequential_differences"]["I_ax_solved_vs_I_ax_raw_on_spikes"]["max_abs_diff_pA"] > 0.0
    assert doc["consequential_differences"]["ext_delay_steps_0_bug_in_c572d5b7"]["max_abs_Vs_diff_mV"] > 0.0
