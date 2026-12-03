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
    assert r.ladder_choice([1, 3.5, 5, 6], [6, 8, 10, 10]) == 1
    assert r.ladder_choice([1, 3.5, 5, 6], [6, 8, 8, 10]) == 2  # step 1 saturates at the next step
    assert r.ladder_choice([1, 2, 2.5, 3.5], [1, 2, 3, 4]) is None  # last step cannot be chosen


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


def test_qualifier_side():
    assert r.qualifier(+1, [0.1, 0.12, 0.09]) is True
    assert r.qualifier(-1, [0.1, 0.12, 0.09]) is False
    assert r.qualifier(+1, [0.1, -0.1, 0.0]) is False


def test_positive_control():
    null = {"S": [0.1, -0.2], "M": [0.05], "D": [0.3]}
    ok = {1: {"S": 0.5, "M": 0.0, "D": 0.0}, 2: {"S": 0.4, "M": 0.2, "D": 0.0}}
    assert r.positive_control(ok, null, {})["pass"] is True
    assert r.positive_control(ok, null, {})["common"] == [("S", 1)]
    sign_flip = {1: {"S": 0.5, "M": 0, "D": 0}, 2: {"S": -0.5, "M": 0, "D": 0}}
    assert r.positive_control(sign_flip, null, {})["pass"] is False
    module_split = {1: {"S": 0.5, "M": 0, "D": 0}, 2: {"S": 0, "M": 0.5, "D": 0}}
    assert r.positive_control(module_split, null, {})["pass"] is False
    one_null = {1: {"S": 0.5, "M": 0, "D": 0}, 2: {"S": 0.1, "M": 0, "D": 0}}
    assert r.positive_control(one_null, null, {})["pass"] is False
    stop_seed = {1: {"S": 0.5, "M": 0, "D": 0}, 2: {"S": 0, "M": 0, "D": 0}}
    out = r.positive_control(stop_seed, null, {2: True})
    assert out["pass"] is True and out["stop_seeds"] == [2]
