"""Generate LANSA H_CL1_T4 analytical coherence envelope & distributed-return receipt (zero sims)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_t4_analytical import analyze_lansa_t4_coherence_and_asymmetry  # noqa: E402

OUT_PATH = ROOT / "results/anatomy/lansa_t4_coherence_and_asymmetry.json"


def main() -> None:
    payload = analyze_lansa_t4_coherence_and_asymmetry()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
