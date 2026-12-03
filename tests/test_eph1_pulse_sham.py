"""Planted cases for scripts/eph1_pulse_sham.py (GDSS supplementary pulse-vs-sham recovery)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import eph1_pulse_sham as ps  # noqa: E402
from jomission.laminar import eph1_readouts as er  # noqa: E402

N = int(round(er.T_END_MS / er.DT_MS))
T = er.rws_time_ms(N)
SEEDS = (1, 2, 3, 4)


def stationary(seed: int) -> dict:
    """Smooth positive noise per band, sd of order 0.1."""
    rng = np.random.default_rng(seed)
    w = int(round(er.BOXCAR_MS / er.DT_MS))
    out = {}
    for j, b in enumerate(er.BANDS_HZ):
        x = rng.standard_normal(N + w)
        out[b] = 1.0 + 0.3 * np.convolve(x, np.ones(w) / w, mode="valid")[:N] * np.sqrt(w) / 3 + 0.01 * j
    return out


def burst(env: dict, height: float = 5.0, onsets=er.ONSETS_MS, length_ms: float = 300.0) -> dict:
    """Pulse-locked bump starting 10 ms after each onset, length_ms long."""
    out = {b: v.copy() for b, v in env.items()}
    for on in onsets:
        m = (T >= on + 10.0) & (T < on + 10.0 + length_ms)
        for b in out:
            out[b][m] += height
    return out


def rows(make_pulsed, offset: int = 0) -> dict:
    """offset != 0 gives the arm its own stationary runs (seed + offset), so the two arms' shams differ."""
    return {s: ps.seed_core(stationary(s + offset), make_pulsed(stationary(s + offset)), T) for s in SEEDS}


def val(ms: float, censored: bool = False) -> dict:
    return {"ms": ms, "censored": censored, "lo": ps.LB_MS if censored else ms, "hi": math.inf if censored else ms}


def synth(pulse: float, sham: float, sham_censored: bool = False) -> dict:
    return {"first": {"pulse": val(pulse), "sham": val(sham, sham_censored)}}


def test_lb_is_derived_from_sealed_constants():
    assert ps.LB_MS == pytest.approx(500.1, abs=1e-9)
    assert ps.CONV_MS == 530.0


def test_equivalence_with_run_recovery_under_whole_span_refs():
    env = burst(stationary(7))
    ref = {b: er.reference(stationary(7)[b], T) for b in env}
    sealed = er.run_recovery(env, ref, T)
    mine = ps.pulse_values(env, [ref] * len(er.ONSETS_MS), T)
    assert [p["ms"] for p in mine] == [p["ms"] for p in sealed["pulses"]]
    assert [p["censored"] for p in mine] == [p["censored"] for p in sealed["pulses"]]
    assert ps.run_value(mine)["ms"] == sealed["scalar_ms"]
    assert sum(p["excursion"] for p in mine) == er.n_pulses_with_excursion(sealed) > 0


def _hit(env: dict, a: float, b: float) -> dict:
    out = {k: v.copy() for k, v in env.items()}
    m = (T >= a) & (T < b)
    for k in out:
        out[k][m] += 50.0
    return out


def test_lpo_excludes_own_window():
    env = stationary(3)
    on = er.ONSETS_MS[3]
    r0, r1 = ps.lpo_refs(env, T), ps.lpo_refs(_hit(env, on + 100.0, on + 200.0), T)
    assert r1[3] == r0[3]
    assert all(r1[k] != r0[k] for k in range(len(er.ONSETS_MS)) if k != 3)


def test_lpo_excludes_boxcar_lookback_before_onset():
    """[onset - BOXCAR_MS, onset) feeds the window's first envelope samples, so it is excluded too. It also lies in
    window 2's span [onset_2 - BOXCAR_MS, onset_2 + PERIOD_MS), so window 2 is unchanged as well."""
    env = stationary(3)
    on = er.ONSETS_MS[3]
    r0, r1 = ps.lpo_refs(env, T), ps.lpo_refs(_hit(env, on - er.BOXCAR_MS + 5.0, on - 5.0), T)
    assert r1[3] == r0[3] and r1[2] == r0[2]
    assert all(r1[k] != r0[k] for k in range(len(er.ONSETS_MS)) if k not in (2, 3))


def test_null_pulse_gives_exact_zero():
    r = rows(lambda e: e)
    c = ps.contrasts(r, r, "first", SEEDS)
    assert any(r[s]["first"]["sham"]["ms"] > 0 for s in SEEDS)  # the null is not vacuous: sham excursions exist
    for name in ("delta_pulse", "d0", "d1", "delta_sham", "delta_p"):
        assert all(v == 0.0 for v in c[name]["d"] if v is not None), name
    assert all(r[s]["area"][b] == 0.0 for s in SEEDS for b in er.BANDS_HZ)


def test_known_positive_burst_in_arm0_only():
    r0, r1 = rows(burst), rows(lambda e: e)
    c = ps.contrasts(r0, r1, "first", SEEDS)
    assert c["d0"]["n"] == len(SEEDS) and c["d0"]["mean"] > 0
    assert c["delta_pulse"]["mean"] > 0 and c["delta_pulse"]["ci"][0] > 0
    assert all(v == 0.0 for v in c["d1"]["d"])
    for b in er.BANDS_HZ:
        a = ps.area_contrast(r0, r1, b, SEEDS)
        assert a["mean"] > 0


def test_short_burst_can_invert_d_documented_limitation():
    """Neon B1 (stated in the declaration): a strong short pulse-locked burst takes t_peak, so recovery is measured
    from the burst's end and can fall below the spontaneous sham value; D < 0 despite a real pulse response."""
    r0 = rows(lambda e: burst(e, length_ms=60.0))
    assert all(r0[s]["first"]["pulse"]["ms"] == 50.0 for s in SEEDS)
    assert min(r0[s]["first"]["pulse"]["ms"] - r0[s]["first"]["sham"]["ms"] for s in SEEDS) < 0
    assert all(r0[s]["area"][b] > 0 for s in SEEDS for b in er.BANDS_HZ)  # the linear readout still sees it


def test_area_is_in_reference_sd_units():
    """Scaling both envelopes by c leaves the area unchanged (amplitude-free readout)."""
    st = stationary(5)
    a = ps.seed_core(st, burst(st), T)["area"]
    sc = {b: 3.0 * v for b, v in st.items()}
    b_ = ps.seed_core(sc, burst(sc, height=15.0), T)["area"]
    assert all(b_[k] == pytest.approx(a[k], rel=1e-9) for k in a)


def test_area_window_and_dt_scaling():
    """A unit difference over the whole run integrates to the window length [ARRIVAL_MS, L_MS + EXC_TAIL_MS] in ms."""
    a = ps.area(np.ones(N), np.zeros(N), T, 1.0)
    assert a == pytest.approx(er.L_MS + er.EXC_TAIL_MS - er.ARRIVAL_MS + er.DT_MS, abs=1e-6)


def test_identity_and_bracket_with_distinct_shams():
    r0, r1 = rows(burst), rows(lambda e: burst(e, height=2.0), offset=100)
    for level in ("first", "run"):
        c = ps.contrasts(r0, r1, level, SEEDS)
        assert any(v not in (None, 0.0) for v in c["delta_sham"]["d"]), level  # arms' shams differ
        for dp, dpu, dsh in zip(c["delta_p"]["d"], c["delta_pulse"]["d"], c["delta_sham"]["d"]):
            if None not in (dp, dpu, dsh):
                assert dp == pytest.approx(dpu + dsh, abs=1e-9)
        assert c["delta_sham"]["mean"] == pytest.approx(
            np.mean([r0[s][level]["sham"]["ms"] - r1[s][level]["sham"]["ms"] for s in SEEDS]), abs=1e-9)
        assert c["bracket"]["n"] == c["delta_pulse"]["n"]
        assert c["bracket"]["between"] == pytest.approx(sorted([c["delta_pulse"]["mean"], c["delta_p"]["mean"]]))


def test_bracket_uses_delta_pulse_seed_set():
    """A censored sham drops a seed from Delta_pulse but not from Delta_P; the bracket must use one seed set."""
    r0 = {1: synth(100, 50), 2: synth(100, 50), 3: synth(100, 50), 4: synth(300, 50)}
    r1 = {1: synth(80, 30), 2: synth(80, 30), 3: synth(80, 30), 4: synth(80, 30, sham_censored=True)}
    c = ps.contrasts(r0, r1, "first", SEEDS)
    assert c["delta_pulse"]["n"] == 3 and c["delta_p"]["n"] == 4 and c["delta_p"]["mean"] == 70.0
    assert c["bracket"] == {"n": 3, "between": [0.0, 20.0]}


def test_censored_sham_enters_with_its_sign():
    r0 = {s: synth(100, 50) for s in SEEDS}
    r1 = {s: synth(80, 30, sham_censored=(s == 4)) for s in SEEDS}
    c = ps.contrasts(r0, r1, "first", SEEDS)
    # delta_sham = S0 - S1: censored S1 enters with -, so only the lower bound is infinite
    assert c["delta_sham"]["n"] == 3 and c["delta_sham"]["bounds"][0] is None
    assert c["delta_sham"]["bounds"][1] == pytest.approx((3 * 20.0 + (50.0 - ps.LB_MS)) / 4)
    # d1 = P1 - S1: same sign for S1
    assert c["d1"]["bounds"][0] is None and c["d1"]["bounds"][1] == pytest.approx((3 * 50.0 + 80.0 - ps.LB_MS) / 4)
    # delta_pulse: S1 enters with +, so only the upper bound is infinite
    assert c["delta_pulse"]["bounds"][1] is None
    assert c["delta_pulse"]["bounds"][0] == pytest.approx((3 * 0.0 + (100 - 50 - 80 + ps.LB_MS)) / 4)
    assert c["delta_pulse"]["n_bounds"] == len(SEEDS)


def stuck(env: dict) -> dict:
    """Envelope leaves the band after the first onset and never returns: first pulse censored."""
    out = {b: v.copy() for b, v in env.items()}
    for b in out:
        out[b][T >= er.ONSETS_MS[0] + 10.0] += 50.0
    return out


def test_censored_first_pulse_bounds_and_sign():
    r_stuck, r_null = rows(stuck), rows(lambda e: e)
    v = r_stuck[1]["first"]["pulse"]
    assert v["censored"] and v["ms"] == ps.CONV_MS and v["lo"] == ps.LB_MS and v["hi"] == math.inf
    assert r_stuck[1]["censored_windows"]["pulse"] == [True] * len(er.ONSETS_MS)
    assert len(r_null[1]["censored_windows"]["sham"]) == len(er.ONSETS_MS)
    c = ps.contrasts(r_stuck, r_null, "first", SEEDS)  # censored P0 enters with +: lower bound only
    assert c["delta_pulse"]["n"] == 0 and c["delta_pulse"]["mean"] is None and c["bracket"] is None
    assert c["delta_pulse"]["bounds"][0] is not None and c["delta_pulse"]["bounds"][1] is None
    assert c["delta_pulse"]["n_bounds"] == len(SEEDS)
    c1 = ps.contrasts(r_null, r_stuck, "first", SEEDS)  # censored P1 enters with -: upper bound only
    assert c1["delta_pulse"]["bounds"][0] is None and c1["delta_pulse"]["bounds"][1] is not None
    assert r_stuck[1]["run"]["pulse"]["ms"] is None and r_stuck[1]["run_missing"] == {"pulse": "MAX_CENSORED"}


@pytest.mark.parametrize("k", range(len(er.ONSETS_MS)))
def test_longest_uncensored_value_is_below_lb(k):
    """The premise of the exact run median: an envelope returning in band at cap - STAY_MS gives the longest
    uncensored value, PERIOD_MS - L_MS - STAY_MS = 500.0 < LB_MS; returning one sample later is censored."""
    on = er.ONSETS_MS[k]
    cap = er.ONSETS_MS[k + 1] if k + 1 < len(er.ONSETS_MS) else er.T_END_MS
    nxt = er.ONSETS_MS[k + 1] if k + 1 < len(er.ONSETS_MS) else None
    for ret, cens in ((cap - er.STAY_MS, False), (cap - er.STAY_MS + er.DT_MS, True)):
        env = np.zeros(N)
        env[(T >= on + 10.0) & (T < ret - 1e-6)] = 10.0
        r = er.recovery_ms(env, T, on, 0.0, 1.0, next_ms=nxt)
        assert r["censored"] is cens, (k, ret)
        if not cens:
            assert r["ms"] == pytest.approx(er.PERIOD_MS - er.L_MS - er.STAY_MS) and r["ms"] < ps.LB_MS


def per(n_cens: int) -> list[dict]:
    """10 pulses: n_cens censored (convention 530) and the rest uncensored at 10, 20, ... ms."""
    out = [{"ms": 10.0 * (k + 1), "censored": False, "lo": 10.0 * (k + 1), "hi": 10.0 * (k + 1)}
           for k in range(10 - n_cens)]
    return out + [{"ms": ps.CONV_MS, "censored": True, "lo": ps.LB_MS, "hi": math.inf}] * n_cens


@pytest.mark.parametrize("n_cens", [1, 2, 3, 4])
def test_run_median_exact_below_max_censored(n_cens):
    """Censored pulses are the largest values, so with at most MAX_CENSORED - 1 of them the median is exact and the
    seed stays in the run-level estimate."""
    r = ps.run_value(per(n_cens))
    assert r["lo"] == r["hi"] == r["ms"] and r["n_censored"] == n_cens
    row = {"run": {"pulse": r, "sham": ps.run_value(per(0))}}
    c = ps.contrasts({1: row}, {1: row}, "run", (1,))
    assert c["delta_pulse"]["d"] == [0.0] and c["delta_pulse"]["n"] == 1


def test_run_missing_at_max_censored():
    assert er.MAX_CENSORED == 5
    r = ps.run_value(per(5))
    assert r["ms"] is None and r["lo"] is None and r["hi"] is None
    row = {"run": {"pulse": r, "sham": ps.run_value(per(0))}}
    c = ps.contrasts({1: row}, {1: row}, "run", (1,))
    assert c["delta_pulse"]["n"] == 0 and c["delta_pulse"]["n_bounds"] == 0


def test_missing_seed_is_excluded_not_imputed():
    r0, r1 = rows(burst), rows(lambda e: e)
    r1[2] = ps.seed_core(None, None, None)
    c = ps.contrasts(r0, r1, "first", SEEDS)
    assert c["delta_pulse"]["d"][1] is None
    assert c["delta_pulse"]["n"] == len(SEEDS) - 1 and c["delta_pulse"]["n_bounds"] == len(SEEDS) - 1
    assert c["d0"]["n"] == len(SEEDS)  # d0 needs arm 0 only
    assert ps.area_contrast(r0, r1, "gamma", SEEDS)["n"] == len(SEEDS) - 1


def test_missing_pulsed_run_keeps_sham_contrasts():
    r0, r1 = rows(burst), rows(lambda e: e, offset=100)
    r1[3] = ps.seed_core(stationary(103), None, T)
    c = ps.contrasts(r0, r1, "first", SEEDS)
    assert c["delta_sham"]["n"] == len(SEEDS) and c["delta_sham"]["d"][2] is not None
    assert c["delta_pulse"]["d"][2] is None and c["d1"]["d"][2] is None and c["delta_p"]["d"][2] is None
    assert ps.area_contrast(r0, r1, "gamma", SEEDS)["d"][2] is None


def test_seed_row_causes_and_audit(monkeypatch, tmp_path):
    rng = np.random.default_rng(0)
    x = rng.standard_normal(N)
    present = {"eph1_rec_n4000_s1_T8", "eph1p_rec_n4000_s1_T8", "eph1_rec_n4000_s2_T8", "eph1p_rec_n4000_s3_T8"}
    monkeypatch.setattr(ps.an, "exists", lambda t, rd: t in present)
    monkeypatch.setattr(ps.an, "stopped", lambda t, rd: False)
    monkeypatch.setattr(ps.an, "x_unit", lambda t, rd: (x, T))
    r = {s: ps.seed_row("rec", s, tmp_path) for s in (1, 2, 3)}
    assert r[1]["missing"] == {"sham": None, "pulse": None} and r[1]["area"] is not None
    assert r[2]["missing"] == {"sham": None, "pulse": "absent"} and r[2]["first"]["sham"] is not None
    assert r[2]["first"]["pulse"] is None and r[2]["area"] is None
    assert r[3]["missing"] == {"sham": "absent", "pulse": "no stationary reference"}
    assert r[3]["first"] == {"pulse": None, "sham": None}
    assert ps.audit({"0": r}) == {"0": {"2": {"pulse": "absent"},
                                        "3": {"sham": "absent", "pulse": "no stationary reference"}}}
    monkeypatch.setattr(ps.an, "stopped", lambda t, rd: t.startswith("eph1p_"))
    assert ps.seed_row("rec", 1, tmp_path)["missing"] == {"sham": None, "pulse": "stop state"}
    monkeypatch.setattr(ps.an, "x_unit", lambda t, rd: (x, T + (t.startswith("eph1p_") * 1.0)))
    monkeypatch.setattr(ps.an, "stopped", lambda t, rd: False)
    with pytest.raises(ValueError, match="time bases differ"):
        ps.seed_row("rec", 1, tmp_path)


def test_build_writes_finite_json():
    r0, r1 = rows(stuck), rows(lambda e: e)
    res = ps._json_safe(ps.build({"0": r0, "1": r1}, {"steps": [{"m": 1.1, "n_exc": 7,
                                                               "stationary_false_excursions": 6}]},
                                 {"recovery": {"label": "x"}}))
    json.loads(json.dumps(res, allow_nan=False))
    assert res["schema"] == "jomission.eph1_pulse_sham.v1" and res["sealed_recovery"] == {"label": "x"}
    assert res["first"]["delta_pulse"]["bounds"][1] is None
    assert res["ladder"] == [{"m": 1.1, "n_exc": 7, "stationary_false_excursions": 6}]
    assert res["audit"]["0"]["1"] == {"pulse": "MAX_CENSORED"}


def test_main_preconditions(tmp_path):
    assert ps.main(tmp_path) == 2
    (tmp_path / "eph1_summary.json").write_text('{"stops": ["x"]}', encoding="utf-8")
    assert ps.main(tmp_path) == 2
