"""Planted-case tests for the EPH-1 readouts (spec section 5 and section 7 synthetic controls)."""
import numpy as np
import pytest

from jomission.laminar import eph1_readouts as r

DT = r.DT_MS
T = np.arange(0, 8000, DT)


def test_unit_rate_counts_only_after_discard():
    c = np.zeros(T.size)
    c[: int(2000 / DT)] = 5  # discarded burst
    k0 = int(2000 / DT)
    c[k0::10000] = 1  # 1 spike per s per cell-pool
    assert r.unit_rate_hz(c, n_cells=2) == pytest.approx(6 / (2 * 6.0))


def test_plv_planted_locking_and_null():
    rng = np.random.default_rng(1)
    x = np.sin(2 * np.pi * 20 * T / 1000) + 0.1 * rng.standard_normal(T.size)
    locked = np.zeros(T.size)
    peaks = np.flatnonzero((np.mod(T, 50.0) == 12.5) & (T >= 2000))  # 20 Hz peaks at phase 0
    locked[peaks] = 1
    rand = np.zeros(T.size)
    rand[rng.choice(np.arange(int(2000 / DT), T.size), size=peaks.size, replace=False)] = 1
    p_lock, p_rand = r.plv(locked, x, r.BANDS_HZ["ab"]), r.plv(rand, x, r.BANDS_HZ["ab"])
    assert peaks.size > 100
    assert p_lock > 0.95
    assert p_rand < 0.15
    assert np.isnan(r.plv(np.zeros(T.size), x, r.BANDS_HZ["ab"]))


def test_plv_reads_phase_at_spike_time():
    # 20 Hz to 4 s, 27 Hz after, phase continuous; spikes at every phase-0 crossing after the discard. A phase read
    # at the wrong sample (e.g. shifted by the discard) decorrelates the 27 Hz half.
    f = np.where(T < 4000, 20.0, 27.0)
    ph = 2 * np.pi * np.cumsum(f) * DT / 1000
    x = np.cos(ph)
    c = np.zeros(T.size)
    c[1:][(np.diff(np.mod(ph, 2 * np.pi)) < 0) & (T[1:] >= 2000)] = 1
    assert c.sum() > 100
    assert r.plv(c, x, r.BANDS_HZ["ab"]) > 0.9


def test_plv_ignores_spikes_before_discard():
    x = np.sin(2 * np.pi * 20 * T / 1000)
    c = np.zeros(T.size)
    c[np.flatnonzero((np.mod(T, 50.0) == 12.5) & (T < 2000))] = 1
    assert np.isnan(r.plv(c, x, r.BANDS_HZ["ab"]))


def _planted_env(bump_on, rec_end, level=10.0):
    """Smooth stationary envelope 1 + 0.1 sin(2 pi t / 1 s) (2 SD = 0.141 > 0.1, never outside the band), with a
    box excursion of height `level` from bump_on to rec_end. Envelopes are 50 ms boxcar means, so smooth."""
    env = 1.0 + 0.1 * np.sin(2 * np.pi * T / 1000.0)
    env[(T >= bump_on) & (T < rec_end)] += level
    return env


def test_recovery_known_excursion():
    env = _planted_env(2530.0, 2600.0)
    m, s = r.reference(_planted_env(0, 0), T)
    out = r.recovery_ms(env, T, 2500.0, m, s, next_ms=3050.0)
    assert out["excursion"] and not out["censored"]
    assert out["ms"] == pytest.approx(2600.0 - 2520.0, abs=DT)


def test_recovery_no_excursion_is_zero():
    m, s = r.reference(_planted_env(0, 0), T)
    out = r.recovery_ms(_planted_env(0, 0), T, 2500.0, m, s, next_ms=3050.0)
    assert out == {"ms": 0.0, "censored": False, "excursion": False}


def test_recovery_censored_when_no_stay_before_next_onset():
    env = _planted_env(2530.0, 3040.0)  # back inside 10 ms before next onset: 30 ms stay impossible
    m, s = r.reference(_planted_env(0, 0), T)
    out = r.recovery_ms(env, T, 2500.0, m, s, next_ms=3050.0)
    assert out["censored"] and out["ms"] == 530.0


def test_recovery_ignores_pre_peak_inside_stretch():
    # delayed excursion: inside from offset (2520) to 2600, then excursion 2600-2650. A stay starting before t_peak
    # must not count; recovery is from offset to 2650.
    env = _planted_env(2600.0, 2650.0)
    m, s = r.reference(_planted_env(0, 0), T)
    out = r.recovery_ms(env, T, 2500.0, m, s, next_ms=3050.0)
    assert out["ms"] == pytest.approx(130.0, abs=DT)


def test_run_recovery_median_max_band_and_censor_rule():
    m, s = r.reference(_planted_env(0, 0), T)
    ab, gm = _planted_env(0, 0), _planted_env(0, 0)
    for k, on in enumerate(r.ONSETS_MS):
        ab[(T >= on + 10) & (T < on + 20 + 40)] += 10  # ab recovers 40 ms after offset
        gm[(T >= on + 10) & (T < on + 20 + 10 * k)] += 10  # gamma 10 k ms (k = 0 still has an excursion)
    out = r.run_recovery({"ab": ab, "gamma": gm}, {"ab": (m, s), "gamma": (m, s)}, T)
    per = [p["ms"] for p in out["pulses"]]
    assert per == pytest.approx([max(40, 10 * k) for k in range(10)], abs=DT)
    assert out["scalar_ms"] == pytest.approx(np.median([max(40, 10 * k) for k in range(10)]), abs=DT)
    cens = _planted_env(0, 0)
    for on in r.ONSETS_MS[:5]:
        cens[(T >= on + 10) & (T < on + 545)] += 10
    out2 = r.run_recovery({"ab": cens}, {"ab": (m, s)}, T)
    assert out2["n_censored"] == 5 and out2["scalar_ms"] is None


def test_envelope_is_causal():
    x = np.zeros(T.size)
    x[int(3000 / DT)] = 1.0
    env = r.envelope(x, r.BANDS_HZ["gamma"])
    assert np.all(env[: int(3000 / DT)] == 0) and env[int(3000 / DT)] > 0


def test_ladder():
    rng = np.random.default_rng(3)
    trace = 5 + rng.standard_normal(T.size)
    z_small = r.ladder_z(np.full(10, 5.0), trace)
    z_big = r.ladder_z(np.full(10, 9.0), trace)
    assert abs(z_small) < 1 and z_big > 3
    exc, cen, ok = [10, 10, 10, 10], [0, 0, 0, 0], [False] * 4

    def ch(z, rate, n_exc=exc, n_cen=cen, stopped=ok, ref=False):
        return r.ladder_choice(z, rate, n_exc, n_cen, stopped, ref)

    assert ch([1, 3.5, 5, 6], [6, 8, 10, 10]) == 1
    assert ch([1, 3.5, 5, 6], [6, 8, 8, 10]) == 2  # step 1 saturates at the next step
    assert ch([1, 3.5, 5, 6], [6, 8, 8.3, 10]) == 2  # +3.75% is below the 5% margin
    assert ch([1, 3.5, 5, 6], [6, 8, 8.4, 10]) == 1  # +5% exactly passes
    assert ch([1, 3.5, 5, 6], [6, 8, 10, 12], n_exc=[0, 4, 5, 10]) == 2  # step 1 has 4 < 5 excursions
    assert ch([1, 2, 2.5, 3.5], [1, 2, 3, 4]) is None  # last step cannot be chosen
    assert ch([1, 3.5, 5, 6], [6, 8, 10, 12], stopped=[False, True, False, False]) == 2  # step 1 in a stop state
    assert ch([1, 3.5, 5, 6], [6, 8, 10, 12], n_cen=[0, 5, 4, 0]) == 2  # step 1 censored 5, step 2 censored 4 ok
    assert ch([1, 3.5, 5, 6], [6, 8, 10, 12], ref=True) is None  # seed-21 reference in a stop state
    with pytest.raises(ValueError):
        ch([1, 3.5, 5, 6], [6, 8, 10])  # one list short


def test_pulse_window_rates_use_drive_window():
    from jomission.laminar import caminos_e0
    assert r.DRIVE_DELAY_MS == caminos_e0.DELAY_MS
    c = np.zeros(T.size)
    for on in r.ONSETS_MS:
        c[(T >= on + 2.0) & (T < on + 22.0)] = 1  # one spike per step inside the drive window
        c[(T >= on) & (T < on + 2.0)] = 100  # before the drive arrives: excluded
        c[(T >= on + 22.0) & (T < on + 24.0)] = 100  # after the window: excluded
    rates = r.pulse_window_rates(c, n_cells=10)
    assert rates == pytest.approx(np.full(10, 200 / (10 * 0.02)))


def test_recovery_ignores_samples_before_arrival():
    # a spontaneous excursion ending before onset + ARRIVAL_MS is not the pulse: no excursion in the window
    m, s = r.reference(_planted_env(0, 0), T)
    env = _planted_env(2500.0, 2500.0 + r.ARRIVAL_MS)
    assert r.recovery_ms(env, T, 2500.0, m, s, next_ms=3050.0)["excursion"] is False
    env2 = _planted_env(2500.0 + r.ARRIVAL_MS, 2600.0)
    assert r.recovery_ms(env2, T, 2500.0, m, s, next_ms=3050.0)["excursion"] is True


def _script_const(name):
    import ast
    from pathlib import Path
    src = (Path(__file__).resolve().parent.parent / "scripts/e2_motif_figure.py").read_text(encoding="utf-8")
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Tuple):
            for t, v in zip(node.targets[0].elts, node.value.elts):
                if t.id == name:
                    return ast.literal_eval(v)
        elif isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name:
            return ast.literal_eval(node.value)
    raise KeyError(name)


def test_arrival_bound_covers_every_path():
    # rws(t) = |I_ampa(t - RWS delay)| - 1.65 |I_gaba(t)|; the pulse drives S E; recurrent g carries DELAY_MS;
    # in the interneuron arms the field reaches PV/SOM after lag_steps (0.1 ms) with no synaptic delay
    from jomission.laminar import caminos_e0 as c0
    from jomission.laminar import eph1
    assert r.RWS_DELAY_MS == _script_const("RWS_DELAY_MS")
    assert r.DRIVE_DELAY_MS == c0.DELAY_MS
    gaba = r.DRIVE_DELAY_MS + 2 * c0.DELAY_MS  # drive, E->PV, PV->E
    ampa = r.DRIVE_DELAY_MS + c0.DELAY_MS + r.RWS_DELAY_MS  # drive, E->E, RWS shift
    ephaptic = r.DRIVE_DELAY_MS + 1 * c0.DT_MS + c0.DELAY_MS  # drive, q -> C on PV/SOM, PV/SOM->E
    assert eph1.K_EPH_MM["E"] > 0  # E feels the field in every arm; E's own spike change still needs the drive
    assert r.ARRIVAL_MS <= min(gaba, ampa, ephaptic) and r.ARRIVAL_MS == r.DRIVE_DELAY_MS + c0.DELAY_MS == 4.0
    np.testing.assert_allclose(r.rws_time_ms(3), [6.0, 6.1, 6.2], rtol=1e-12)


def test_first_diff_step():
    a = np.zeros((50, 3), dtype=np.float32)
    b = a.copy()
    assert r.first_diff_step(a, b) is None
    b[17, 2] = -0.0  # bitwise, not numeric: -0.0 differs from 0.0
    assert r.first_diff_step(a, b) == 17
    b[9, 0] = 1.0
    assert r.first_diff_step(a, b) == 9
    n = np.full((4, 2), np.nan)
    assert r.first_diff_step(n, n.copy()) is None
    with pytest.raises(ValueError):
        r.first_diff_step(a, b.astype(np.float64))
    with pytest.raises(ValueError):
        r.first_diff_step(a, b[:10])
    assert r.first_diff_step(a[:0], b[:0]) is None


def test_twin_verdict():
    good = {"counts": 5029, "lfp_pA": 5049, "g_nS": 5049, "q": 5020}
    ras = {"S_E": True, "D_SOM": True}

    def v(first=good, arrival=5020, n=10000, raster=ras, n_pre=900, eph1=True):
        return r.twin_verdict(first, arrival, n, raster, n_pre, eph1)

    assert v()["ok"] is True and v()["first"] == 5020  # a change exactly at arrival passes
    assert v(first={**good, "q": 5019})["ok"] is False  # one step before arrival fails
    assert v(first={k: x for k, x in good.items() if k != "q"})["ok"] is False  # EPH-1 run without q
    assert v(first={k: x for k, x in good.items() if k != "q"}, eph1=False)["ok"] is True  # off-arm pair
    assert v(first={k: x for k, x in good.items() if k != "g_nS"})["ok"] is False
    assert v(first={k: None for k in good})["ok"] is False  # the pulse changed nothing
    assert v(arrival=0)["ok"] is False and v(arrival=10000)["ok"] is False
    assert v(n_pre=0)["ok"] is False and v(raster={})["ok"] is False  # empty examined set
    assert v(raster={"S_E": True, "D_SOM": False})["ok"] is False


def test_in_vivo_field_check():
    E = np.zeros((T.size, 3))
    E[:, 0] = 1.0 * np.sign(np.sin(2 * np.pi * 10 * T / 1000))  # |dev| ~ 1 throughout
    E[np.arange(T.size) % 50 == 0, 1] = 10.0  # 2% of samples: p99 sees them, p95 does not
    E[T < 2000.0, 1] = 1e3  # discarded
    E[:, 2] = 30.0 * (np.arange(T.size) % 2)  # |dev| 15
    p = r.field_p99(E)
    assert p[0] == pytest.approx(1.0, abs=0.01) and p[1] == pytest.approx(9.8) and p[2] == pytest.approx(15.0)
    assert r.in_vivo_field_ok({"S": 1.0, "M": 0.236, "D": 23.6}) is True  # inclusive bounds
    assert r.in_vivo_field_ok({"S": 1.0, "M": 0.235, "D": 2.0}) is False
    assert r.in_vivo_field_ok({"S": 23.7, "M": 1.0, "D": 2.0}) is False
    with pytest.raises(ValueError):
        r.in_vivo_field_ok({"S": 1.0, "M": 1.0})


def test_d_pipe_is_the_declared_envelope_delay():
    # spec section 5: unit impulse in x_S to envelope peak, 61.7 ms (10-30 Hz) and 50.5 ms (50-150 Hz)
    for band, d_pipe in (("ab", 61.7), ("gamma", 50.5)):
        x = np.zeros(T.size)
        x[int(3000 / DT)] = 1.0
        env = r.envelope(x, r.BANDS_HZ[band])
        assert T[np.argmax(env)] - 3000.0 == pytest.approx(d_pipe, abs=0.05)
    with pytest.raises(ValueError):
        r.envelope(x, r.BANDS_HZ["ab"], dt_ms=0.2)


def test_onset_phase_planted():
    rng = np.random.default_rng(7)
    for f in (12.0, 20.0, 28.0):
        for ph0 in (0.0, 1.0, -2.0):
            x = np.cos(2 * np.pi * f * T / 1000 + ph0) + 0.2 * rng.standard_normal(T.size)
            expect = 2 * np.pi * f * 3050.0 / 1000 + ph0
            got = r.onset_phase(x, T, 3050.0)
            assert abs(np.angle(np.exp(1j * (got - expect)))) < 0.1
    x = np.cos(2 * np.pi * 20 * T / 1000)
    assert abs(np.angle(np.exp(1j * (r.onset_phase(x, T) - 2 * np.pi * 20 * r.ONSETS_MS[0] / 1000)))) < 0.05
    with pytest.raises(ValueError):
        r.onset_phase(x, T, 7500.0)  # too close to the trace end
    with pytest.raises(ValueError):
        r.onset_phase(x, T, 500.0)  # too close to the trace start
    run = {"pulses": [{"bands": {"ab": {"excursion": k % 2 == 0}, "gamma": {"excursion": k < 2}}} for k in range(10)]}
    assert r.n_pulses_with_excursion(run) == 6


def test_classify_interval_rule():
    assert r.classify([0.10, 0.11, 0.09, 0.10, 0.12], 0.05)["label"] == "enhances"
    assert r.classify([-0.10, -0.11, -0.09, -0.10, -0.12], 0.05)["label"] == "disrupts"
    assert r.classify([0.001, -0.002, 0.0, 0.002, -0.001], 0.05)["label"] == "no change"
    assert r.classify([0.05, -0.05, 0.1, -0.1, 0.0], 0.05)["label"] == "inconclusive"
    assert r.classify([0.1, None, 0.1], 0.05)["label"] == "inconclusive"
    wide = r.classify([0.0, 0.2, 0.05, 0.15], 0.05)  # mean 0.1 > delta, interval reaches below +delta
    assert wide["mean"] > 0.05 and wide["ci"][0] < 0.05 and wide["label"] == "inconclusive"
    m, lo, hi = r.t_interval([1.0, 2.0, 3.0])
    assert (m, round(hi - m, 6)) == (2.0, round(4.302653 * 1 / np.sqrt(3), 6))


def test_classify_recovery():
    assert r.classify_recovery([100.0] * 5, [80.0, 81, 79, 80, 80])["label"] == "shortens"
    assert r.classify_recovery([100.0] * 5, [120.0, 121, 119, 120, 120])["label"] == "lengthens"
    assert r.classify_recovery([0.0] * 5, [1.0] * 5)["label"] == "STOP"
    assert r.classify_recovery([100.0, None], [90.0, 90.0])["label"] == "inconclusive"
    with pytest.raises(ValueError):
        r.classify_recovery([100.0] * 5, [90.0] * 4)
    with pytest.raises(ValueError):
        r.classify_recovery([100.0] * 5, [90.0] * 4 + [float("nan")])


def test_stop_state_and_band_peak():
    assert r.is_stop_state({"S": 10.0, "M": 5.0, "D": 2.0}) is False
    assert r.is_stop_state({"S": 50.1, "M": 5.0, "D": 2.0}) is True
    assert r.is_stop_state({"S": 50.0, "M": 5.0, "D": 0.1}) is False  # both bounds strict
    assert r.is_stop_state({"S": 10.0, "M": 5.0, "D": 0.09}) is True
    assert r.is_stop_state({"S": 10.0, "M": 0.05, "D": 2.0}) is False  # low bound only on the deep unit
    with pytest.raises(ValueError):
        r.is_stop_state({"S": 10.0, "M": 5.0})
    with pytest.raises(ValueError):
        r.is_stop_state({"S": 10.0, "D": 5.0})  # a missing non-deep unit is refused too
    rng = np.random.default_rng(8)
    x = np.cos(2 * np.pi * 17 * T / 1000) + 3 * np.cos(2 * np.pi * 90 * T / 1000) + 0.5 * rng.standard_normal(T.size)
    x[T < 2000.0] += 20 * np.cos(2 * np.pi * 25 * T[T < 2000.0] / 1000)  # discarded
    assert r.band_peak_hz(x, r.BANDS_HZ["ab"]) == 17.0 and r.band_peak_hz(x, r.BANDS_HZ["gamma"]) == 90.0


def test_qualifier_side_and_states():
    assert r.qualifier(+1, [0.1, 0.12, 0.09]) == "held"
    assert r.qualifier(-1, [0.1, 0.12, 0.09]) == "not held"
    assert r.qualifier(-1, [-0.1, -0.12, -0.09]) == "held"
    assert r.qualifier(+1, [0.1, -0.1, 0.0]) == "not held"
    assert r.qualifier(+1, [0.1, None, 0.1]) == "inconclusive"
    assert r.qualifier(+1, [0.1, float("nan"), 0.1]) == "inconclusive"
    assert r.qualifier(+1, [0.1]) == "inconclusive"
    with pytest.raises(ValueError):
        r.qualifier(0, [0.1, 0.12])


def _pc(vals_s, vals_m=None, vals_d=None):
    n = len(vals_s)
    z = [0.01 * ((-1) ** i) * (1 + i % 3) for i in range(n)]  # zero-mean jitter
    return {s + 1: {"S": vals_s[s], "M": (vals_m or z)[s], "D": (vals_d or z)[s]} for s in range(n)}


def _null_pc():
    rng = np.random.default_rng(5)
    d = _pc(list(0.02 * rng.standard_normal(10)))
    return {s: {u: v - np.mean([d[k][u] for k in d]) for u, v in x.items()} for s, x in d.items()}  # means exactly 0


def _pcrun(vals, a3=(), off=()):
    return r.positive_control(vals, {s: s in a3 for s in r.PC_SEEDS}, {s: s in off for s in r.PC_SEEDS})


def test_positive_control_interval_route():
    rng = np.random.default_rng(4)
    acting = _pc(list(0.10 + 0.02 * rng.standard_normal(10)))
    out = _pcrun(acting)
    assert out["pass"] is True and out["acting"] == [("S", 1)] and out["n_free"] == 10
    assert out["alpha_per_test"] == pytest.approx(0.05 / 4) and out["by_stop_excess"] is False
    assert out["sign_confounded"] is False
    assert _pcrun(_null_pc())["pass"] is False
    neg = _pc(list(-0.10 + 0.02 * rng.standard_normal(10)))
    assert _pcrun(neg)["acting"] == [("S", -1)]
    assert _pcrun(acting, a3=(1,))["sign_confounded"] is True  # interval over a truncated seed set


def test_positive_control_bonferroni_level_matters():
    # mean/SE = 2.6, between t_0.975,9 = 2.262 and t_(1-0.05/8),9 = 3.10: 95% excludes 0, 98.75% does not
    z = np.array([-1.5, -1.0, -0.6, -0.3, 0.0, 0.1, 0.4, 0.7, 1.0, 1.2])
    z = (z - z.mean()) / z.std(ddof=1)
    d = list(0.1 * (z + 2.6 / np.sqrt(10)))
    _, lo95, _ = r.t_interval(d, 0.95)
    _, lob, _ = r.t_interval(d, 1 - 0.05 / 4)
    assert lo95 > 0 > lob
    one = {s + 1: {"S": d[s], "M": 0.01 * (-1) ** s, "D": 0.01 * (-1) ** s} for s in range(10)}
    one = {s: {"S": v["S"], "M": v["M"] - 0.0, "D": v["D"]} for s, v in one.items()}
    assert _pcrun(one)["pass"] is False


def test_positive_control_stop_excess_route():
    # paired sign test, one-sided: k = 6 gives 1/64 = 0.0156 > 0.0125, k = 7 gives 1/128 = 0.0078
    assert r.stop_excess_p(6) == 1 / 64 and r.stop_excess_p(7) == 1 / 128 and r.stop_excess_p(0) == 1.0
    base = _null_pc()
    out6 = _pcrun(base, a3=range(1, 7))
    assert out6["pass"] is False and out6["by_stop_excess"] is False and out6["n_free"] == 4
    out7 = _pcrun(base, a3=range(1, 8))
    assert out7["pass"] is True and out7["by_stop_excess"] is True and out7["n_free"] == 3
    out9 = _pcrun(base, a3=range(1, 10))  # one free seed: interval route skipped
    assert out9["pass"] is True and out9["ci"] == {}


def test_positive_control_gates():
    base = _null_pc()
    off = _pcrun(base, a3=range(1, 10), off=(3,))
    assert off["pass"] is False and off["stop"] is True  # an off stop state is a lineage STOP, never a pass
    short = {s: v for s, v in base.items() if s <= 2}
    assert _pcrun(short)["pass"] is False  # fewer than 10 seeds never passes
    full = {s: s in range(1, 10) for s in r.PC_SEEDS}
    assert r.positive_control(base, full, {})["pass"] is False  # an omitted off stop dict never passes
    assert r.positive_control(base, {}, {s: False for s in r.PC_SEEDS})["pass"] is False
    bad = _pc([0.1] * 9 + [float("nan")])
    assert _pcrun(bad)["pass"] is False
    assert _pcrun(bad, a3=(10,))["stop_seeds"] == [10]  # a stopped seed's value is ignored
    none_off = {s: (None if s == 3 else False) for s in r.PC_SEEDS}  # unknown stop state is not "not stopped"
    assert r.positive_control(base, {s: s in range(1, 8) for s in r.PC_SEEDS}, none_off)["pass"] is False
