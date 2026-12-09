"""Generate Fixation Boat confirmatory inference qualification & stochastic escape receipt (zero spiking sims)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.inference_qualification import qualify_sign_flip_assumptions  # noqa: E402
from jomission.fixation_boat.stochastic_regimes import analyze_stochastic_escape_and_regimes  # noqa: E402

OUT_PATH = ROOT / "results/fixation_boat/confirmatory_inference_and_escape.json"


def main() -> None:
    payload = {
        "schema": "jomission.fixation_boat.confirmatory_inference_and_escape.v1",
        "zero_spiking_simulations": True,
        "held_out_seed_2026_touched": False,
        "inference_qualification": qualify_sign_flip_assumptions(
            n_starts=20, m_contrasts=7, sigma_d=0.20, n_mc=2000, n_resamples=1000, alpha=0.05, seed=2025
        ),
        "stochastic_escape_and_regimes": analyze_stochastic_escape_and_regimes(
            n_trials=300, horizon_s=10.0, seed=2025
        ),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
