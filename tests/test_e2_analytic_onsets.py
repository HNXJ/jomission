"""Tests for scripts/e2_analytic_onsets.py: the closed-form onsets and the gain dependence of the root, by named case."""
import math
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import e2_analytic_onsets as ao  # noqa: E402


def test_n3_equal_lags_gain_star_is_8():
    # three lags of 1 ms: omega*tau = sqrt(3), phase = 3*atan(sqrt(3)) = pi, K* = (1+3)^(3/2) = 8
    f = 1000.0 * math.sqrt(3.0) / (2.0 * math.pi)
    assert ao.phase(f, [1.0, 1.0, 1.0], 0.0) == pytest.approx(math.pi, abs=1e-9)
    assert ao.gain_star(f, [1.0, 1.0, 1.0]) == pytest.approx(8.0, rel=1e-9)


def test_n4_equal_lags_gain_star_is_4():
    # four lags of 1 ms: omega*tau = 1, K* = (1+1)^2 = 4
    f = 1000.0 / (2.0 * math.pi)
    assert ao.phase(f, [1.0] * 4, 0.0) == pytest.approx(math.pi, abs=1e-9)
    assert ao.gain_star(f, [1.0] * 4) == pytest.approx(4.0, rel=1e-9)


def test_four_lag_thresholds_m5_pv_and_sst():
    # Methods Synaptic lags: PV 35.2 Hz and SST 30.7 Hz at m = 5 ms, no delay
    assert ao.onset([2.0, 8.0, 5.0, 5.0], 0.0) == pytest.approx(35.15, abs=0.01)
    assert ao.onset([2.0, 15.0, 5.0, 5.0], 0.0) == pytest.approx(30.71, abs=0.01)


def test_phase_cap_onset_and_phase_at_50_hz():
    # E-PV loop, AMPA 2 ms, GABA 8 ms, 4 ms total delay, no membrane lag
    assert ao.onset([2.0, 8.0], 4.0) == pytest.approx(53.26, abs=0.01)
    assert ao.phase(50.0, [2.0, 8.0], 4.0) == pytest.approx(3.01, abs=0.001)


def test_pv_self_loop_with_and_without_membrane_lag():
    # PV self-loop: GABA 8 ms, delay 2 ms; passive PV membrane lag 20 ms
    assert ao.onset([8.0], 2.0) == pytest.approx(136.5, abs=0.05)
    assert ao.onset([8.0, 20.0], 2.0) == pytest.approx(46.1, abs=0.05)


def test_combined_delay_and_membrane_lag_below_e0_peak():
    # four-lag loop with the 4 ms delay, d = 8 ms: 24.8 Hz at m = 5 ms and 13.2 Hz at m = 20 ms
    assert ao.onset([2.0, 8.0, 5.0, 5.0], 4.0) == pytest.approx(24.78, abs=0.02)
    assert ao.onset([2.0, 8.0, 20.0, 20.0], 4.0) == pytest.approx(13.22, abs=0.02)


def test_root_frequency_rises_above_onset_gain():
    # linear root above onset: Im s grows with K (the onset is not a ceiling); four-lag loop, lags 2, 8, 5, 5
    lags = [2.0, 8.0, 5.0, 5.0]
    f_star = ao.onset(lags, 0.0)
    k_star = ao.gain_star(f_star, lags)
    _, f_105 = ao.root_above_onset(lags, 0.0, 1.05 * k_star, f_star)
    _, f_150 = ao.root_above_onset(lags, 0.0, 1.5 * k_star, f_star)
    assert f_105 > f_star
    assert f_150 > f_105


def test_unreachable_threshold_returns_none():
    # two lags of 1 ms never reach phase pi (the phase tends to pi only as f grows without bound)
    assert ao.onset([1.0, 1.0], 0.0) is None
