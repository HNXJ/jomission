"""Tests for bounded LANSA v2.1 manuscript candidate and frozen v2 preservation."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_lansa_v2_1_verifier_passes() -> None:
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts/verify_lansa_v2_1.py")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 0, res.stderr
    assert "VERIFY_LANSA_V2_1_PASS" in res.stdout
