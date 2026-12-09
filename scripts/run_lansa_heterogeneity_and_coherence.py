"""Generate LANSA coherence attainability, heterogeneity decomposition & Kirchhoff non-uniqueness receipt."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from jomission.anatomy.lansa_heterogeneity_and_coherence import analyze_lansa_heterogeneity_and_coherence  # noqa: E402

OUT_PATH = ROOT / "results/anatomy/lansa_heterogeneity_and_coherence.json"


def main() -> None:
    payload = analyze_lansa_heterogeneity_and_coherence()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
