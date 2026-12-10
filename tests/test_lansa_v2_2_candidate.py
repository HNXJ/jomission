"""Tests for LANSA v2.2 submission-ready manuscript candidate."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

from verify_lansa_v2_2 import verify  # noqa: E402


def test_lansa_v2_2_candidate_passes_all_checks() -> None:
    errs = verify()
    assert errs == [], f"LANSA v2.2 verification errors: {errs}"
