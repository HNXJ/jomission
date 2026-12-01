"""Tests for scripts/e1_exact_permutation.py: exact enumeration of the E1 mean-slope permutation null, by named case."""
import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import e1_exact_permutation as ep  # noqa: E402


def test_unique_most_extreme_ordering_gives_one_over_total():
    # three seeds of four points, each seed monotone decreasing in rho: only the identity reaches the minimum mean
    rhos = [0.25, 0.5, 1.0, 2.0]
    per_seed = [(rhos, [46.0, 40.0, 34.0, 26.0]), (rhos, [45.0, 39.0, 34.0, 27.0]), (rhos, [47.0, 40.0, 34.0, 28.0])]
    res = ep.exact_permutation(per_seed)
    assert res["total"] == 24 ** 3
    assert res["count_le"] == 1
    assert res["p_exact"] == pytest.approx(1.0 / 13824.0, rel=1e-12)


def test_ties_in_frequency_are_counted_with_multiplicity():
    # one seed, values 30, 30, 10 at rho 0.25, 0.5, 1.0: observed slope -10 is reached by both orderings of the two 30s
    res = ep.exact_permutation([([0.25, 0.5, 1.0], [30.0, 30.0, 10.0])])
    assert res["total"] == 6
    assert res["count_le"] == 2
    assert res["p_exact"] == pytest.approx(2.0 / 6.0, rel=1e-12)


def test_null_mean_slope_is_zero_for_each_seed():
    # averaging the seed slope over all orderings of its frequencies gives zero, the null expectation
    xs = [-2.0, -1.0, 0.0, 1.0]
    ys = [46.0, 40.0, 34.0, 26.0]
    vals = [ep.slope(xs, list(p)) for p in ep.itertools.permutations(ys)]
    assert sum(vals) / len(vals) == pytest.approx(0.0, abs=1e-12)


def test_e1_record_reproduces_exact_count():
    # the saved E1 record: the observed ordering is the unique most extreme of the 13,824 joint permutations
    record = json.loads((REPO / "results" / "laminar_e1" / "e1_result.json").read_text(encoding="utf-8"))
    pts = ep.oscillating_points(record)
    seeds = sorted(pts)
    per_seed = [([r for r, _ in pts[s]], [f for _, f in pts[s]]) for s in seeds]
    res = ep.exact_permutation(per_seed)
    assert res["points_per_seed"] == [4, 4, 4]
    assert res["total"] == 13824
    assert res["count_le"] == 1
    assert res["t_obs"] == pytest.approx(-6.266666666666667, abs=1e-9)
