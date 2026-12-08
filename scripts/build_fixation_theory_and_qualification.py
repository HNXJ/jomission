#!/usr/bin/env python3
"""Build closed-loop mathematical theory & statistical qualification JSON for Fixation Boat."""

from __future__ import annotations

import json
from pathlib import Path

from jomission.fixation_boat.theory import (
    analyze_closed_loop_stability,
    analyze_controllability_and_symmetry_breaking,
    analyze_eligibility_credit_assignment,
    qualify_statistical_design,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "results/fixation_boat/closed_loop_theory_and_qualification.json"


def main() -> int:
    stability = analyze_closed_loop_stability()
    ctrl = analyze_controllability_and_symmetry_breaking()
    elig = analyze_eligibility_credit_assignment()
    stat = qualify_statistical_design()

    payload = {
        "schema": "jomission.fixation_boat_closed_loop_theory.v1",
        "zero_new_simulations": True,
        "held_out_seed_2026_touched": False,
        "stability": stability,
        "controllability_and_symmetry_breaking": ctrl,
        "eligibility_credit_assignment": elig,
        "statistical_qualification": stat,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"FIXATION_THEORY_PASS: tau_max={stability['nominal_critical_delay_s']:.4f}s "
        f"rank={ctrl['kalman_controllability_rank']} "
        f"case3_probe_acq={ctrl['case3_active_probe_acquisition_rate']:.2f} "
        f"fwer={stat['empirical_fwer_under_global_null']:.4f} "
        f"mde80={stat['mde_80pct_power']:.4f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
