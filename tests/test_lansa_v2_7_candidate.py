"""Regression tests for LANSA v2.7 scientific correction & frozen artifact integrity."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_verify_lansa_v2_7_passes():
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_lansa_v2_7.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr + res.stdout
    assert "VERIFY_LANSA_V2_7_PASS" in res.stdout
