"""Venv binding (jomission/harness/envbind.py): the pure rules, and bind() on the interpreter that runs the tests.

Pure cases build their inputs by hand. The bind cases probe sys.prefix, which must be a virtualenv that has the
execution packages (the project venv, or CI's .venv). Nothing is written into the checkout: the pointer and the
binding go to tmp_path.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

from jomission.harness import envbind

REPO = Path(__file__).resolve().parents[1]
VERS = {"jax": "0.10.2", "jaxlib": "0.10.2", "numpy": "2.5.5", "scipy": "1.18.1", "jaxfne": "0.5.8"}


def current(versions=None, jaxfne_sha="a" * 64):
    return {"versions": dict(versions or VERS), "jaxfne_sha256": jaxfne_sha}


def bound_record(checkout, versions=None, jaxfne_sha="a" * 64):
    v = dict(versions or VERS)
    return {"schema": envbind.SCHEMA, "checkout": str(checkout), "python": "3.14.0", "versions": v,
            "jaxfne_sha256": jaxfne_sha, "fingerprint": envbind.fingerprint(v), "adopted": True,
            "created": "2026-12-05T00:00:00Z"}


def write_binding(venv, rec):
    venv.mkdir(parents=True, exist_ok=True)
    (venv / envbind.BINDING).write_text(json.dumps(rec), encoding="utf-8")


# --- fingerprint and differences ---------------------------------------------------------------------------

def test_fingerprint_is_order_free_and_sensitive_to_each_version():
    base = envbind.fingerprint(VERS)
    assert base == envbind.fingerprint(dict(reversed(list(VERS.items()))))
    for name in envbind.PACKAGES:
        changed = dict(VERS, **{name: "9.9.9"})
        assert envbind.fingerprint(changed) != base, name
    without = {k: v for k, v in VERS.items() if k != "scipy"}
    assert envbind.fingerprint(without) != base


def test_differences_agree_when_nothing_moved():
    assert envbind.differences(bound_record("/x"), current()) == []


def test_differences_name_a_moved_package_and_a_changed_jaxfne_source():
    moved = envbind.differences(bound_record("/x"), current(dict(VERS, jax="0.11.0")))
    assert any(d.startswith("jax 0.10.2 bound, 0.11.0 running") for d in moved)
    src = envbind.differences(bound_record("/x"), current(jaxfne_sha="b" * 64))
    assert src == ["jaxfne sources differ from the binding"]


def test_differences_catch_a_binding_whose_fingerprint_does_not_match_its_versions():
    rec = bound_record("/x")
    rec["fingerprint"] = "0" * 64
    assert "binding fingerprint does not match its own versions" in envbind.differences(rec, current())


# --- binding_rows: the truth table for project_check -----------------------------------------------------

def test_no_binding_is_a_warning_with_the_adopt_command_not_a_failure(tmp_path):
    rows = envbind.binding_rows(REPO, tmp_path, current(), None)
    assert [r[1] for r in rows] == ["warn"]
    assert "--adopt" in rows[0][2]


def test_binding_to_this_checkout_with_matching_versions_is_ok(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(), None)
    assert [r[1] for r in rows] == ["ok"]


def test_binding_to_another_checkout_fails_and_names_both_paths(tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    write_binding(tmp_path, bound_record(other.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(), None)
    assert rows[0][1] == "FAIL" and str(other.resolve()) in rows[0][2] and str(REPO.resolve()) in rows[0][2]


def test_version_drift_fails_and_names_the_package(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(dict(VERS, numpy="2.6.0")), None)
    assert rows[0][1] == "FAIL" and "numpy" in rows[0][2]


def test_unparseable_binding_fails_closed(tmp_path):
    (tmp_path / envbind.BINDING).write_text("{not json", encoding="utf-8")
    rows = envbind.binding_rows(REPO, tmp_path, current(), None)
    assert rows[0][1] == "FAIL" and "does not parse" in rows[0][2]


def test_jomission_checkout_env_must_equal_this_checkout(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(), str(tmp_path))
    assert ("checkout env", "FAIL") in [(r[0], r[1]) for r in rows]
    ok = envbind.binding_rows(REPO, tmp_path, current(), str(REPO))
    assert all(r[1] != "FAIL" for r in ok)


# --- rebind_decision: the refusal table ------------------------------------------------------------------

@pytest.mark.parametrize("bound, rebind, other_exists, live, allowed", [
    (None, False, False, [], True),                  # new binding
    (str(REPO.resolve()), False, False, [], True),   # same checkout: rewrite
    ("/elsewhere", False, True, [], False),          # other exists, no flag
    ("/elsewhere", True, True, [], True),            # other exists, flag, nothing running
    ("/elsewhere", True, True, [4242], False),       # other exists, flag, live process in the venv
    ("/elsewhere", True, True, None, False),         # cannot list processes: UNKNOWN, refuse
    ("/elsewhere", False, False, [], True),          # other missing, no flag needed
    ("/elsewhere", False, False, [7], False),        # other missing, live process in the venv
])
def test_rebind_decision_table(bound, rebind, other_exists, live, allowed):
    ok, _ = envbind.rebind_decision(bound, REPO, rebind=rebind, other_exists=other_exists, live_pids=live)
    assert ok is allowed


@pytest.mark.skipif(not Path("/proc").is_dir(), reason="needs /proc")
def test_live_pids_finds_a_process_started_from_the_venv(tmp_path):
    venv = (tmp_path / "venv").resolve()
    (venv / "bin").mkdir(parents=True)
    link = venv / "bin" / "sleep"
    link.symlink_to(Path("/bin/sleep") if Path("/bin/sleep").exists() else Path("/usr/bin/sleep"))
    proc = subprocess.Popen([str(link), "30"])
    try:
        time.sleep(0.2)
        assert proc.pid in (envbind.live_pids_in(venv) or [])
    finally:
        proc.kill()
        proc.wait()
    assert proc.pid not in (envbind.live_pids_in(venv) or [])


# --- bind(): the real probe on sys.prefix ----------------------------------------------------------------

def in_project_venv():
    return sys.prefix != sys.base_prefix


@pytest.mark.skipif(not in_project_venv(), reason="needs a virtualenv with the execution packages")
def test_bind_writes_once_then_leaves_identical_bytes(tmp_path):
    bind_dir, ptr = tmp_path / "bind", tmp_path / "ptr"
    rc, msgs = envbind.bind(REPO, Path(sys.prefix), adopt=True, binding_dir=bind_dir, pointer_dir=ptr)
    assert rc == 0, msgs
    first = (bind_dir / envbind.BINDING).read_bytes(), (ptr / envbind.POINTER).read_bytes()
    rec = json.loads(first[0])
    assert rec["checkout"] == str(REPO.resolve()) and rec["adopted"] is True
    assert rec["fingerprint"] == envbind.fingerprint(rec["versions"])
    rc2, msgs2 = envbind.bind(REPO, Path(sys.prefix), adopt=False, binding_dir=bind_dir, pointer_dir=ptr)
    assert rc2 == 0 and all(m.endswith("unchanged") for m in msgs2[1:]), msgs2
    assert (bind_dir / envbind.BINDING).read_bytes() == first[0]
    assert (ptr / envbind.POINTER).read_bytes() == first[1]
    assert json.loads(first[0])["created"] == json.loads(bind_dir.joinpath(envbind.BINDING).read_text())["created"]


@pytest.mark.skipif(not in_project_venv(), reason="needs a virtualenv with the execution packages")
def test_bind_refuses_a_checkout_the_venv_does_not_import_and_writes_nothing(tmp_path):
    not_a_checkout = tmp_path / "empty_checkout"
    not_a_checkout.mkdir()
    bind_dir = tmp_path / "bind"
    rc, msgs = envbind.bind(not_a_checkout, Path(sys.prefix), binding_dir=bind_dir, pointer_dir=not_a_checkout)
    assert rc == 2 and "not bound to this checkout" in msgs[0]
    assert not (bind_dir / envbind.BINDING).exists()
    assert not (not_a_checkout / envbind.POINTER).exists()


@pytest.mark.skipif(not in_project_venv(), reason="needs a virtualenv with the execution packages")
def test_bind_dry_run_names_the_writes_and_writes_nothing(tmp_path):
    bind_dir, ptr = tmp_path / "bind", tmp_path / "ptr"
    rc, msgs = envbind.bind(REPO, Path(sys.prefix), dry_run=True, binding_dir=bind_dir, pointer_dir=ptr)
    assert rc == 0 and all(m.endswith("would write") for m in msgs[1:]), msgs
    assert not (bind_dir / envbind.BINDING).exists() and not (ptr / envbind.POINTER).exists()


@pytest.mark.skipif(not in_project_venv(), reason="needs a virtualenv with the execution packages")
def test_bind_refuses_to_take_over_an_existing_other_checkout_without_rebind(tmp_path):
    other = tmp_path / "other_checkout"
    other.mkdir()
    bind_dir = tmp_path / "bind"
    write_binding(bind_dir, bound_record(other.resolve()))
    rc, msgs = envbind.bind(REPO, Path(sys.prefix), binding_dir=bind_dir, pointer_dir=tmp_path / "ptr")
    assert rc == 2 and "--rebind" in msgs[0]
    assert json.loads((bind_dir / envbind.BINDING).read_text())["checkout"] == str(other.resolve())
