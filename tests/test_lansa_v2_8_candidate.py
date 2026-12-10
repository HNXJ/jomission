#!/usr/bin/env python3
"""Regression test for LANSA v2.8 publication candidate & 17 frozen historical PDFs."""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_verify_lansa_v2_8_passes() -> None:
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_lansa_v2_8.py")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    assert "VERIFY_LANSA_V2_8_PASS" in proc.stdout
