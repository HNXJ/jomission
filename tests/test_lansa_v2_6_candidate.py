"""Regression tests for LANSA v2.6 final closure candidate."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_verify_lansa_v2_6_passes():
    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "verify_lansa_v2_6.py")],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, f"verify_lansa_v2_6 failed:\n{res.stderr}\n{res.stdout}"
    assert "VERIFY_LANSA_V2_6_PASS" in res.stdout


def test_gamma_band_sensitivity_receipt_complete():
    d = json.loads((ROOT / "results" / "anatomy" / "lansa_v2_6_gamma_band_sensitivity.json").read_text(encoding="utf-8"))
    assert d["zero_extrapolation"] is True
    assert d["empirical_lfp_proto"]["r_between_40_100_and_50_150"] > 0.95
    assert d["factorial_324_dendritic"]["joint_pass_40_100"] <= 2
    assert d["factorial_324_dendritic"]["joint_pass_50_150"] <= 2
