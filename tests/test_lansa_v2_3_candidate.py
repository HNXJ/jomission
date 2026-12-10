"""Regression test for LANSA v2.3 cortical-neuroscience manuscript candidate."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_verify_lansa_v2_3_passes() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_lansa_v2_3.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert "VERIFY_LANSA_V2_3_PASS" in proc.stdout
