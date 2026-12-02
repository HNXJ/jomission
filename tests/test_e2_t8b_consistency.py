"""SEAL_T8B check 3 (scripts/e2_t8b_consistency.py) on the stored T8 and T8B verdicts."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "results" / "laminar_e2"
pytestmark = pytest.mark.skipif(not (D / "t8b_rrev_n4000_s3_T8_verdict.json").exists(), reason="T8B runs absent")


def _mod():
    spec = importlib.util.spec_from_file_location("e2_t8b_consistency", ROOT / "scripts" / "e2_t8b_consistency.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_required_cells_are_t8_abs_t_at_least_3():
    m = _mod()
    cons = m.consistency()
    assert len(cons["cells"]) == 8
    strong = {(c["arm"], c["X"]) for c in cons["cells"] if abs(c["vmac"]["t"]) >= 3}
    assert strong == m.REQUIRED


def test_stats_match_hand_computation():
    m = _mod()
    v = json.loads((D / "t8b_drev_n4000_s2_T8_verdict.json").read_text())["r_ab"]
    r = json.loads((D / "t8b_ref_n4000_s2_T8_verdict.json").read_text())["r_ab"]
    cell = next(c for c in m.consistency()["cells"] if (c["arm"], c["X"]) == ("drev", "r_ab"))
    assert cell["vlix"]["d"][1] == v - r
    d = np.array(cell["vlix"]["d"])
    assert cell["vlix"]["t"] == pytest.approx(d.mean() / (d.std(ddof=1) / np.sqrt(3)), rel=1e-12)


def _synthetic(flip: bool):
    """Verdicts where every control lies below ref by s/10 on both hosts; flip puts vlix rrev r_ab above ref."""
    def load(prefix, d=None):
        v = {("ref", s): {"r_ab": 0.8, "r_gm": 0.3} for s in (1, 2, 3)}
        for a in ("dflat", "drev", "rflat", "rrev"):
            for s in (1, 2, 3):
                v[(a, s)] = {"r_ab": 0.8 - s / 10, "r_gm": 0.3 - s / 10}
                if flip and prefix == "t8b" and a == "rrev":
                    v[(a, s)]["r_ab"] = 0.8 + s / 10
        return v
    return load


@pytest.mark.parametrize("flip", [False, True])
def test_planted_sign_flip_is_caught(monkeypatch, flip):
    m = _mod()
    monkeypatch.setattr(m, "load", _synthetic(flip))
    cells = {(c["arm"], c["X"]): c for c in m.consistency()["cells"]}
    assert cells[("rrev", "r_ab")]["same_sign"] is (not flip)
    assert cells[("rrev", "r_ab")]["required"] is True
    assert all(c["same_sign"] for k, c in cells.items() if k != ("rrev", "r_ab"))
