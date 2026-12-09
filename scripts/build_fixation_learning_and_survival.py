"""Generate Fixation Boat inference alternatives, KM survival/RMST, boundedness & 3-factor learning receipt."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.confirmatory_inference import qualify_asymmetric_alternatives  # noqa: E402
from jomission.fixation_boat.plasticity_learning import (  # noqa: E402
    eligibility_two_sided_window,
    simulate_three_factor_learning_mechanisms,
)
from jomission.fixation_boat.survival_and_boundedness import analyze_survival_and_intrinsic_boundedness  # noqa: E402

OUT_PATH = ROOT / "results/fixation_boat/learning_survival_and_inference.json"


def main() -> None:
    payload = {
        "schema": "jomission.fixation_boat.learning_survival_and_inference.v1",
        "zero_spiking_simulations": True,
        "held_out_seed_2026_touched": False,
        "inference_alternatives": qualify_asymmetric_alternatives(
            n_starts=20, m_contrasts=7, sigma_d=0.20, n_mc=1500, n_resamples=600, alpha=0.05, seed=2025
        ),
        "survival_and_boundedness": analyze_survival_and_intrinsic_boundedness(
            n_trials=300, horizon_s=10.0, seed=2025
        ),
        "eligibility_two_sided_window": eligibility_two_sided_window(tau_loop_s=0.06, iti_ms=2000.0),
        "three_factor_learning_mechanisms": simulate_three_factor_learning_mechanisms(seed=2025),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
