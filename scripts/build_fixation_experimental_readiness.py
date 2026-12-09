"""Build Fixation experimental readiness, delay-eligibility phase, engaged homeostasis & FHB/UUB/GAS receipt."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.experimental_readiness import (  # noqa: E402
    analyze_eligibility_trace_vs_behavior,
    distinguish_fhb_uub_gas,
    predict_delay_eligibility_phase,
    qualify_engaged_homeostasis,
)


def main() -> None:
    payload = {
        "schema": "jomission.fixation_boat.experimental_readiness_and_plasticity_phase.v1",
        "zero_spiking_simulations": True,
        "held_out_seed_2026_touched": False,
        "trace_vs_behavior": analyze_eligibility_trace_vs_behavior(seed=2025),
        "delay_eligibility_phase": predict_delay_eligibility_phase(seed=2025),
        "engaged_homeostasis": qualify_engaged_homeostasis(seed=2025),
        "fhb_uub_gas_separation": distinguish_fhb_uub_gas(),
    }
    out = ROOT / "results/fixation_boat/experimental_readiness_and_plasticity_phase.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
