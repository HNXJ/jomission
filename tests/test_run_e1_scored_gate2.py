"""Gate 2 of scripts/run_e1_scored.py must run the E0 tests, fail when they fail, and print [ok] only after they pass.

gate2_e0_tests(test_path) -> (ok, returncode, tail) runs pytest on a file; _gate2_e0() is the gate block that
_check_gates calls.
"""

import importlib.util
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_e1_scored.py"
_spec = importlib.util.spec_from_file_location("run_e1_scored", _SCRIPT)
run_e1_scored = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(run_e1_scored)


def _gate2_e0_tests(test_path):
    fn = getattr(run_e1_scored, "gate2_e0_tests", None)
    assert fn is not None, "scripts/run_e1_scored.py has no gate2_e0_tests(test_path) (Gate 2 runs no tests)"
    return fn(test_path)


def test_gate2_fails_when_e0_tests_fail(tmp_path):
    failing = tmp_path / "test_e0_probe_fail.py"
    failing.write_text("def test_x():\n    assert False\n", encoding="utf-8")
    ok, _rc, _tail = _gate2_e0_tests(failing)
    assert ok is False


def test_gate2_passes_when_e0_tests_pass(tmp_path):
    passing = tmp_path / "test_e0_probe_pass.py"
    passing.write_text("def test_x():\n    assert True\n", encoding="utf-8")
    ok, _rc, _tail = _gate2_e0_tests(passing)
    assert ok is True


def test_gate2_block_refuses_and_prints_no_ok_when_e0_fails(monkeypatch, capsys):
    import pytest

    monkeypatch.setattr(run_e1_scored, "gate2_e0_tests", lambda: (False, 1, "probe failed"))
    with pytest.raises(AssertionError, match="Gate 2 failed"):
        run_e1_scored._gate2_e0()
    assert "[ok] Gate 2" not in capsys.readouterr().out


def test_gate2_block_prints_ok_only_after_pass(monkeypatch, capsys):
    monkeypatch.setattr(run_e1_scored, "gate2_e0_tests", lambda: (True, 0, ""))
    run_e1_scored._gate2_e0()
    assert "[ok] Gate 2" in capsys.readouterr().out
