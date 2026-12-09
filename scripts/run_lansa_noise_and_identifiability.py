"""Build LANSA publication-qualification receipt: exact vs. ill-conditioned non-identifiability & propagated noise."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_noise_and_identifiability import (  # noqa: E402
    build_constraint_epistemic_taxonomy,
    distinguish_exact_vs_illconditioned_nonidentifiability,
    qualify_csd_under_propagated_lfp_noise,
)


def main() -> None:
    payload = {
        "schema": "jomission.anatomy.lansa_noise_and_identifiability.v1",
        "zero_spiking_simulations": True,
        "exact_vs_illconditioned": distinguish_exact_vs_illconditioned_nonidentifiability(),
        "propagated_lfp_noise": qualify_csd_under_propagated_lfp_noise(),
        "constraint_epistemic_taxonomy": build_constraint_epistemic_taxonomy(),
    }
    out = ROOT / "results/anatomy/lansa_noise_and_identifiability.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
