"""Generate additive LANSA v2 hierarchy KKT closure audit & 3-comp H_CL1_T4 bounds (zero sims)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_hierarchy_and_t4_bounds import (  # noqa: E402
    audit_hierarchy_cone_bounds,
    derive_t4_three_comp_design_bounds,
)

OUT_PATH = ROOT / "results/anatomy/lansa_hierarchy_and_t4_bounds.json"


def main() -> None:
    payload = {
        "schema": "jomission.anatomy.lansa_hierarchy_and_t4_bounds.v1",
        "zero_spiking_simulations": True,
        "hierarchy_cone_audit": audit_hierarchy_cone_bounds(),
        "t4_three_comp_design_bounds": derive_t4_three_comp_design_bounds(),
    }
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
