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


def test_sign_flip_in_required_cell_fails(monkeypatch):
    m = _mod()
    real = m.load

    def flipped(prefix, d=m.mf.D):
        v = real(prefix, d)
        if prefix == "t8b":  # rrev r_ab above ref on vlix: a planted sign flip
            for s in (1, 2, 3):
                v[("rrev", s)] = dict(v[("rrev", s)], r_ab=v[("ref", s)]["r_ab"] + 0.1)
        return v

    assert m.consistency()["pass"] is True
    monkeypatch.setattr(m, "load", flipped)
    out = m.consistency()
    assert out["pass"] is False
    assert [c["same_sign"] for c in out["cells"] if (c["arm"], c["X"]) == ("rrev", "r_ab")] == [False]
