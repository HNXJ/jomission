"""Planted-case tests for the EPH-1 stage gates and drivers (scripts/eph1_stage_a.py, eph1_stage_b.py,
eph1_analysis.py; SEAL_EPH1.md "Scoring and drivers"). Synthetic fixtures in tmp_path; no simulation, no result read."""
import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sa = importlib.import_module("eph1_stage_a")
sb = importlib.import_module("eph1_stage_b")
an = importlib.import_module("eph1_analysis")
from jomission.laminar import eph1_readouts as er  # noqa: E402

N_STEPS = int(er.T_END_MS / er.DT_MS)
SIZES = {u: {"E": 10} for u in er.MODULES}


def counts(rate_hz, seed=0):
    lam = np.array(rate_hz) * 10 * er.DT_MS / 1000.0
    return np.random.default_rng(seed).poisson(lam, size=(N_STEPS, 3)).astype(np.int16)


def write_run(d, tag, c, **rec):
    base = {"jaxfne_source": f"jaxfne {sa.PIN}", "edge_delivery": "event", "git_dirty": False, "sizes": SIZES}
    base.update(rec)
    (d / f"{tag}.json").write_text(json.dumps(base), encoding="utf-8")
    np.savez(d / f"{tag}.npz", counts=c, block_keys=np.array(["S_E", "M_E", "D_E"]), g_nS=c.astype(np.float32))


def fake_run(passes):
    def run(args, **kw):
        out = Path(next(a for a in reversed(args) if str(a).endswith(".json")))
        out.write_text(json.dumps({"pass": passes, "inside": passes}), encoding="utf-8")
        return subprocess.CompletedProcess(args, 0 if passes else 1, "", "")
    return run


@pytest.fixture
def stage_a(tmp_path, monkeypatch):
    monkeypatch.setattr(sa, "E2", tmp_path)
    monkeypatch.setattr(sa.subprocess, "run", fake_run(True))
    for s in range(1, 11):
        c = counts([5, 5, 5], seed=s)
        for arm in ("off", "rec"):
            write_run(tmp_path, sa.tag(arm, s), c)
        if s <= 3:
            np.savez(tmp_path / f"t8b_ref_n4000_s{s}_T8.npz", counts=c, block_keys=np.array(["S_E", "M_E", "D_E"]),
                     g_nS=c.astype(np.float32))
    return tmp_path


def run_a(d):
    rc = sa.main(d / "a.json")
    return rc, (json.loads((d / "a.json").read_text()) if (d / "a.json").is_file() else None)


def test_stage_a_clean_fixture_passes(stage_a):
    rc, res = run_a(stage_a)
    assert rc == 0 and res["failures"] == []


def test_stage_a_dirty_tree_and_wrong_pin_fail(stage_a):
    write_run(stage_a, sa.tag("rec", 4), counts([5, 5, 5], 4), git_dirty=True)
    write_run(stage_a, sa.tag("off", 5), counts([5, 5, 5], 5), jaxfne_source="jaxfne abc")
    rc, res = run_a(stage_a)
    assert rc == 1 and any("git_dirty" in f for f in res["failures"]) and any("lacks" in f for f in res["failures"])


def test_stage_a_off_not_bitwise_equal_to_t8b_ref(stage_a):
    c = counts([5, 5, 5], seed=2)
    c[50000, 0] += 1
    write_run(stage_a, sa.tag("off", 2), c)
    rc, res = run_a(stage_a)
    assert rc == 1 and "s2: off not bitwise equal to t8b_ref" in res["failures"]


def test_stage_a_off_stop_state_is_a_stop(stage_a):
    write_run(stage_a, sa.tag("off", 7), counts([5, 5, 0], 7))  # deep E rate 0 < 0.1 Hz
    rc, res = run_a(stage_a)
    assert rc == 1 and any("s7: off run in a stop state" in f for f in res["failures"])


def test_stage_a_record_check_failure(stage_a, monkeypatch):
    monkeypatch.setattr(sa.subprocess, "run", fake_run(False))
    rc, res = run_a(stage_a)
    assert rc == 1 and sum("record-only check failed" in f for f in res["failures"]) == 10


def test_stage_a_missing_npz_is_a_precondition(stage_a):
    (stage_a / f"{sa.tag('rec', 9)}.npz").unlink()
    assert run_a(stage_a)[0] == 2


@pytest.fixture
def stage_b(tmp_path, monkeypatch):
    viz = tmp_path / "viz"
    viz.mkdir()
    for a in ("alpha1", "alpha3"):
        (viz / f"raster_initial_1000ms_{a}.png").write_bytes(b"")
    (tmp_path / "eph1_stage_a.json").write_text(json.dumps({"pass": True}))
    tags = ["eph1_a100_n4000_s1_T8"] + [f"eph1_{a}_n4000_s{s}_T8" for s in range(1, 11) for a in ("off", "a300")]
    for t in tags:
        (tmp_path / f"{t}.json").write_text("{}")
        (tmp_path / f"{t}.npz").write_bytes(b"")
    monkeypatch.setattr(sb, "E2", tmp_path)
    monkeypatch.setattr(sb, "VIZ", viz)
    monkeypatch.setattr(sb.subprocess, "run", fake_run(True))
    monkeypatch.setattr(sb, "provenance", lambda t: [])
    state = {"stop": set(), "log_a": lambda s: {"S": 0.5 + 0.01 * s, "M": 0.0, "D": 0.0}}
    monkeypatch.setattr(sb, "e_rates", lambda t: {"S": 5.0, "M": 5.0, "D": 0.0 if t in state["stop"] else 5.0})
    monkeypatch.setattr(sb, "log_a", lambda off, a3: state["log_a"](int(off.split("_s")[1].split("_")[0])))
    return tmp_path, state


def run_b(d):
    rc = sb.main(d / "b.json")
    return rc, (json.loads((d / "b.json").read_text()) if (d / "b.json").is_file() else None)


def test_stage_b_planted_positive_passes(stage_b):
    rc, res = run_b(stage_b[0])
    assert rc == 0 and res["stops"] == [] and res["positive_control"]["result"]["acting"] == [["S", 1]]


def test_stage_b_null_positive_control_is_a_stop(stage_b):
    d, st = stage_b
    st["log_a"] = lambda s: {u: 0.01 * (-1) ** s for u in er.MODULES}
    rc, res = run_b(d)
    assert rc == 1 and res["stops"] == ["positive control failed (STOP)"]


def test_stage_b_stop_excess_route(stage_b):
    d, st = stage_b
    st["stop"] = {f"eph1_a300_n4000_s{s}_T8" for s in range(1, 8)}
    st["log_a"] = lambda s: {u: 0.01 * (-1) ** s for u in er.MODULES}
    rc, res = run_b(d)
    assert rc == 0 and res["positive_control"]["result"]["by_stop_excess"] is True


def test_stage_b_field_outside_band_is_a_stop(stage_b, monkeypatch):
    monkeypatch.setattr(sb.subprocess, "run", fake_run(False))
    rc, res = run_b(stage_b[0])
    assert rc == 1 and res["stops"] == ["in vivo field check outside the band (STOP)"]


def test_stage_b_provenance_failure_is_a_stop(stage_b, monkeypatch):
    monkeypatch.setattr(sb, "provenance", lambda t: [f"{t}: git_dirty True"] if "a300_n4000_s4" in t else [])
    rc, res = run_b(stage_b[0])
    assert rc == 1 and res["stops"] == ["provenance: eph1_a300_n4000_s4_T8: git_dirty True"]


def test_stage_b_preconditions(stage_b):
    d, _ = stage_b
    (d / "viz" / "raster_initial_1000ms_alpha3.png").unlink()
    assert run_b(d)[0] == 2


# ---- eph1_analysis ----------------------------------------------------------------------------------------------

def test_ladder_tags_match_launcher():
    assert an.ladder_tag(1.1) == "eph1lad_m1p1_rec_n4000_s21_T8"
    assert an.ladder_tag(1.35) == "eph1lad_m1p35_rec_n4000_s21_T8" and an.ladder_tag(2.0) == "eph1lad_m2p0_rec_n4000_s21_T8"
    launcher = (ROOT / "scripts/run_eph1.sh").read_text()
    assert "LADDER=(" + " ".join(str(m) for m in an.LADDER) + ")" in launcher


@pytest.fixture
def ladder_env(monkeypatch):
    rng = np.random.default_rng(1)
    base = rng.poisson(5 * 10 * er.DT_MS / 1000.0, size=N_STEPS).astype(float)
    n = int(er.L_MS / er.DT_MS)

    def pulsed(m):
        c = base.copy()
        for on in er.ONSETS_MS:
            k = int(round((on + er.DRIVE_DELAY_MS) / er.DT_MS))
            c[k:k + n] += rng.poisson(100 * (m - 1.0) * 10 * er.DT_MS / 1000.0, size=n)
        return c

    st = {"exc": {m: (6 if m >= 1.35 else 3) for m in an.LADDER}, "twin_ok": True, "ref_stop": False}
    stat = an.tag("rec", 21)
    monkeypatch.setattr(an, "exists", lambda t, rd: True)
    monkeypatch.setattr(an, "check_pulse", lambda t, rd, m=None: None)
    monkeypatch.setattr(an, "e_rates", lambda t, rd: {u: 5.0 for u in er.MODULES})
    monkeypatch.setattr(an, "stopped", lambda t, rd: st["ref_stop"] if t == stat else False)
    monkeypatch.setattr(an, "twin", lambda s, p, rd: {"ok": st["twin_ok"], "verdict": {}})
    m_of = {an.ladder_tag(m): m for m in an.LADDER}
    monkeypatch.setattr(an, "unit_counts", lambda t, rd, u: (base if t == stat else pulsed(m_of[t]), 10))
    monkeypatch.setattr(an, "recovery_pair", lambda s, p, rd: {"n_exc": st["exc"][m_of[p]], "n_censored": 0,
                                                                "scalar_ms": 40.0})
    return st


def test_ladder_choice_planted(ladder_env, tmp_path):
    rc, res = an.ladder(tmp_path)
    assert rc == 0 and res["chosen_index"] == 2 and res["chosen_m"] == 1.35
    assert all(s["z"] >= 3 for s in res["steps"][2:])


def test_ladder_twin_failure_and_reference_stop_are_stops(ladder_env, tmp_path):
    ladder_env["twin_ok"] = False
    rc, res = an.ladder(tmp_path)
    assert rc == 1 and res["chosen_index"] is None and any("twin" in s for s in res["stops"])
    ladder_env["twin_ok"], ladder_env["ref_stop"] = True, True
    rc, res = an.ladder(tmp_path)
    assert rc == 1 and res["chosen_m"] is None and any("seed-21" in s for s in res["stops"])


def test_ladder_no_qualifying_step(ladder_env, tmp_path):
    ladder_env["exc"] = {m: 2 for m in an.LADDER}
    rc, res = an.ladder(tmp_path)
    assert rc == 1 and res["stops"] == ["no ladder step qualifies (STOP)"]


@pytest.fixture
def rec_env(tmp_path, monkeypatch):
    (tmp_path / "eph1_ladder_choice.json").write_text(json.dumps({"chosen_index": 2, "chosen_m": 1.35}))
    st = {"scalar": {s: 40.0 + s for s in range(1, 11)}, "twin_bad": set(), "stop": set()}
    monkeypatch.setattr(an, "exists", lambda t, rd: True)
    monkeypatch.setattr(an, "check_pulse", lambda t, rd, m=None: None)
    monkeypatch.setattr(an, "twin", lambda s, p, rd: {"ok": p not in st["twin_bad"], "verdict": {}})
    monkeypatch.setattr(an, "stopped", lambda t, rd: t in st["stop"])
    seed = lambda t: int(t.split("_s")[1].split("_")[0])  # noqa: E731
    monkeypatch.setattr(an, "recovery_pair", lambda s, p, rd: {"scalar_ms": st["scalar"][seed(p)]})
    return tmp_path, st


def test_recovery_off_arm_delta_rec(rec_env):
    rc, res = an.recovery("rec", rec_env[0])
    assert rc == 0 and res["off_recovery"]["delta_rec_ms"] == pytest.approx(0.1 * 45.5)


def test_recovery_twin_failure_is_a_stop(rec_env):
    d, st = rec_env
    st["twin_bad"] = {an.tag("a100", 4, pulsed=True)}
    rc, res = an.recovery("a100", d)
    assert rc == 1 and res["scalars_ms"][3] is None and res["stops"] == ["s4: twin check failed (STOP)"]


def test_recovery_stop_state_does_not_count(rec_env):
    d, st = rec_env
    st["stop"] = {an.tag("rec", 6, pulsed=True)}
    rc, res = an.recovery("rec", d)
    assert rc == 0 and res["scalars_ms"][5] is None and res["off_recovery"]["label"] == "inconclusive"


def test_recovery_off_mean_zero_is_a_stop(rec_env):
    d, st = rec_env
    st["scalar"] = {s: 0.0 for s in range(1, 11)}
    rc, res = an.recovery("rec", d)
    assert rc == 1 and res["stops"] == ["off-arm mean recovery 0 ms (STOP)"]


def test_recovery_refuses_invalid_choice(rec_env):
    d, _ = rec_env
    (d / "eph1_ladder_choice.json").write_text(json.dumps({"chosen_index": 2, "chosen_m": 1.5}))
    assert an.recovery("rec", d)[0] == 2


@pytest.fixture
def sum_env(tmp_path, monkeypatch):
    for f in ("eph1_stage_a.json", "eph1_stage_b.json"):
        (tmp_path / f).write_text(json.dumps({"pass": True}))
    for arm in ("rec", "a100"):
        (tmp_path / f"eph1_recovery_{arm}.json").write_text(json.dumps(
            {"scalars_ms": [50.0] * 10 if arm == "rec" else [40.0] * 10, "d_pipe_ms": {"ab": 61.7, "gamma": 50.5}}))
    rng = np.random.default_rng(3)
    off = {s: 0.33 + 0.03 * rng.standard_normal() for s in range(1, 11)}
    st = {"r": {"off": off, "a100": {s: off[s] + 0.2 + 0.005 * (-1) ** s for s in off},
                "open": {s: off[s] + 0.2 + 0.004 * (-1) ** (s + 1) for s in off},
                "local": {s: off[s] + 0.003 * (-1) ** s for s in off}},
          "stop": set(), "donor_stop": set()}
    for a in an.STAT_ARMS:
        st["r"].setdefault(a, dict(off))
    parse = lambda t: (t.split("_")[1], int(t.split("_s")[1].split("_")[0]))  # noqa: E731
    monkeypatch.setattr(an, "exists", lambda t, rd: True)
    monkeypatch.setattr(an, "e_rates", lambda t, rd: {"S": 5.0, "M": 5.0, "D": 0.0 if t in st["stop"] else 5.0})
    monkeypatch.setattr(an, "stopped", lambda t, rd: t in st["donor_stop"])
    monkeypatch.setattr(an, "verdict", lambda t, rd: {"r_proto": st["r"][parse(t)[0]][parse(t)[1]]})
    monkeypatch.setattr(an, "descriptive", lambda *a: {})
    return tmp_path, st


def test_summary_planted_enhancement_and_qualifiers(sum_env):
    rc, res = an.summary(sum_env[0])
    assert rc == 0 and res["H06"]["label"] == "enhances"
    assert res["qualifiers"]["feedback-specific"]["state"] == "not held"  # open loop carries the same gain
    assert res["qualifiers"]["inter-laminar"]["state"] == "held"
    assert res["recovery"]["label"] == "shortens" and res["recovery"]["delta_rec"] == pytest.approx(5.0)


def test_summary_alpha1_stop_is_inconclusive(sum_env):
    d, st = sum_env
    st["stop"] = {an.tag("a100", 3)}
    rc, res = an.summary(d)
    assert res["H06"]["label"] == "inconclusive" and res["H06"]["n_stop"] == 1 and res["qualifiers"] == {}


def test_summary_donor_stop_makes_open_pair_missing(sum_env):
    d, st = sum_env
    st["donor_stop"] = {an.tag("donor", 12)}
    rc, res = an.summary(d)
    assert res["qualifiers"]["feedback-specific"]["state"] == "inconclusive"
    assert res["qualifiers"]["feedback-specific"]["d"][1] is None


def test_summary_off_stop_is_a_stop(sum_env):
    d, st = sum_env
    st["stop"] = {an.tag("off", 5)}
    rc, res = an.summary(d)
    assert rc == 1 and res["stops"] == ["off run missing or in a stop state (STOP)"]


def test_summary_preconditions(sum_env):
    d, _ = sum_env
    (d / "eph1_stage_b.json").write_text(json.dumps({"pass": False}))
    assert an.summary(d)[0] == 2


def test_d_pipe_matches_spec():
    d = an.d_pipe_ms()
    assert d["ab"] == pytest.approx(61.7, abs=0.1) and d["gamma"] == pytest.approx(50.5, abs=0.1)
