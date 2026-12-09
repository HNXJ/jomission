"""Build LANSA current-source non-identifiability and joint constraint funnel receipt."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_identifiability_and_constraints import (  # noqa: E402
    analyze_joint_constraint_funnel,
    analyze_kirchhoff_lfp_nonidentifiability,
)


def main() -> None:
    payload = {
        "schema": "jomission.anatomy.lansa_identifiability_and_constraints.v1",
        "zero_spiking_simulations": True,
        "kirchhoff_lfp_nonidentifiability": analyze_kirchhoff_lfp_nonidentifiability(),
        "joint_constraint_funnel": analyze_joint_constraint_funnel(),
    }
    out = ROOT / "results/anatomy/lansa_identifiability_and_constraints.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
