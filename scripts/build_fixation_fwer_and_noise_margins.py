"""Generate additive Fixation Boat FWER resolution & noisy closed-loop margin receipt (zero spiking sims)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.fixation_boat.theory import noisy_closed_loop_margins, qualify_sign_flip_vs_bootstrap  # noqa: E402

OUT_PATH = ROOT / "results/fixation_boat/fwer_and_noise_margins.json"


def main() -> None:
    payload = {
        "schema": "jomission.fixation_boat.fwer_and_noise_margins.v1",
        "zero_spiking_simulations": True,
        "held_out_seed_2026_touched": False,
        "fwer_comparison": qualify_sign_flip_vs_bootstrap(
            n_starts=20, m_contrasts=7, sigma_d=0.20, n_mc=400, n_resamples=500, seed=2025
        ),
        "noisy_closed_loop_margins": noisy_closed_loop_margins(seed=2025),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
