"""Venv binding (jomission/harness/envbind.py): the pure rules, bind() against a fake interpreter, and bind() on the
interpreter that runs the tests when that interpreter imports this checkout's jomission.

A fake venv is a shell script that prints a canned probe, so the refusal paths need no jax. Nothing is written into
the checkout: bindings and pointers go to tmp_path.
"""

import contextlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from jomission.harness import envbind

REPO = Path(__file__).resolve().parents[1]
OWN = REPO / "jomission" / "__init__.py"
VERS = {"jax": "0.10.2", "jaxlib": "0.10.2", "numpy": "2.5.5", "scipy": "1.18.1", "jaxfne": "0.5.8"}
BOUND_PY = "3.14.0"


def current(versions=None, jaxfne_sha="a" * 64, python=BOUND_PY, jomission_file=OWN):
    return {"python": python, "versions": dict(versions or VERS), "jaxfne_sha256": jaxfne_sha,
            "jomission_file": str(jomission_file)}


def bound_record(checkout, versions=None, jaxfne_sha="a" * 64, python=BOUND_PY, adopted=True,
                 created="2026-12-05T00:00:00Z"):
    v = dict(versions or VERS)
    return {"schema": envbind.SCHEMA, "checkout": str(checkout), "python": python, "versions": v,
            "jaxfne_sha256": jaxfne_sha, "fingerprint": envbind.fingerprint(v), "adopted": adopted,
            "created": created}


def write_binding(venv, rec):
    venv.mkdir(parents=True, exist_ok=True)
    (venv / envbind.BINDING).write_text(json.dumps(rec), encoding="utf-8")


def fake_venv(root, *, jomission_file, versions=None, jaxfne_sha="a" * 64, python=BOUND_PY):
    """A venv whose bin/python prints a canned probe; envbind.probe passes `-c PROBE`, which the script ignores."""
    venv = root / "venv"
    (venv / "bin").mkdir(parents=True)
    canned = venv / "probe.json"
    canned.write_text(json.dumps({"python": python, "prefix": str(venv), "versions": dict(versions or VERS),
                                  "jaxfne_sha256": jaxfne_sha, "jomission_file": str(jomission_file)}),
                      encoding="utf-8")
    py = venv / "bin" / "python"
    py.write_text(f"#!/bin/sh\ncat '{canned}'\n", encoding="utf-8")
    py.chmod(0o755)
    return venv


def checkout_at(root):
    ck = root / "ck"
    (ck / "jomission").mkdir(parents=True)
    return ck


def real_venv_imports_this_checkout():
    if sys.prefix == sys.base_prefix:
        return False
    try:
        return envbind.probe(Path(sys.executable))["jomission_file"] == str(OWN)
    except RuntimeError:
        return False


REAL = pytest.mark.skipif(not real_venv_imports_this_checkout(),
                          reason="sys.prefix is not a venv that imports this checkout's jomission")


@contextlib.contextmanager
def running(argv, **kw):
    proc = subprocess.Popen(argv, **kw)
    try:
        time.sleep(0.2)
        yield proc.pid
    finally:
        proc.kill()
        proc.wait()


# --- fingerprint and differences ---------------------------------------------------------------------------

def test_fingerprint_is_order_free_and_sensitive_to_each_version():
    base = envbind.fingerprint(VERS)
    assert base == envbind.fingerprint(dict(reversed(list(VERS.items()))))
    for name in envbind.PACKAGES:
        assert envbind.fingerprint(dict(VERS, **{name: "9.9.9"})) != base, name
    assert envbind.fingerprint({k: v for k, v in VERS.items() if k != "scipy"}) != base


def test_differences_agree_when_nothing_moved():
    assert envbind.differences(bound_record("/x"), current()) == []


def test_differences_name_a_moved_package_and_a_changed_jaxfne_source():
    moved = envbind.differences(bound_record("/x"), current(dict(VERS, jax="0.11.0")))
    assert any(d.startswith("jax 0.10.2 bound, 0.11.0 running") for d in moved)
    src = envbind.differences(bound_record("/x"), current(jaxfne_sha="b" * 64))
    assert src == ["jaxfne sources differ from the binding"]


def test_differences_name_a_python_change():
    diffs = envbind.differences(bound_record("/x"), current(python="3.15.0"))
    assert diffs == ["python 3.14.0 bound, 3.15.0 running"]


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
    assert [r[1] for r in envbind.binding_rows(REPO, tmp_path, current(), None)] == ["ok"]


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


def test_python_drift_fails_even_when_every_package_matches(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(python="3.15.0"), None)
    assert rows[0][1] == "FAIL" and "python 3.14.0 bound, 3.15.0 running" in rows[0][2]


@pytest.mark.parametrize("content", ["{not json", '{"schema": 1}', "[]"])
def test_unparseable_or_partial_binding_fails_closed(tmp_path, content):
    (tmp_path / envbind.BINDING).write_text(content, encoding="utf-8")
    rows = envbind.binding_rows(REPO, tmp_path, current(), None)
    assert rows[0][1] == "FAIL" and "does not parse" in rows[0][2]


def test_running_jomission_from_elsewhere_fails_even_with_a_matching_binding(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(jomission_file="/elsewhere/jomission/__init__.py"), None)
    assert rows[0][1] == "FAIL" and "imports from /elsewhere" in rows[0][2]


def test_running_copy_inside_the_checkout_venv_fails(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    copy = REPO / ".venv" / "lib" / "python3.14" / "site-packages" / "jomission" / "__init__.py"
    rows = envbind.binding_rows(REPO, tmp_path, current(jomission_file=copy), None)
    assert rows[0][1] == "FAIL"


def test_jomission_checkout_env_must_equal_this_checkout(tmp_path):
    write_binding(tmp_path, bound_record(REPO.resolve()))
    rows = envbind.binding_rows(REPO, tmp_path, current(), str(tmp_path))
    assert ("checkout env", "FAIL") in [(r[0], r[1]) for r in rows]
    assert all(r[1] != "FAIL" for r in envbind.binding_rows(REPO, tmp_path, current(), str(REPO)))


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


# --- live processes ------------------------------------------------------------------------------------

@pytest.mark.skipif(not Path("/proc").is_dir(), reason="needs /proc")
@pytest.mark.parametrize("mode", ["argv", "virtualenv", "open_file"])
def test_live_pids_finds_a_process_that_runs_from_the_venv(tmp_path, mode):
    venv = (tmp_path / "venv").resolve()
    (venv / "bin").mkdir(parents=True)
    kw = {}
    if mode == "argv":  # started by full path under the venv
        link = venv / "bin" / "sleep"
        link.symlink_to(shutil.which("sleep"))
        argv = [str(link), "30"]
    elif mode == "virtualenv":  # activated there: argv is relative, only the environment names the venv
        argv = ["sleep", "30"]
        kw["env"] = {"PATH": os.environ.get("PATH", ""), "VIRTUAL_ENV": str(venv)}
    else:  # argv and environment are plain; an open file under the venv is the only link
        argv = ["sleep", "30"]
        out = open(venv / "held.log", "w", encoding="utf-8")
        kw["stdout"] = out
    try:
        with running(argv, **kw) as pid:
            if mode == "open_file":
                out.close()
            assert pid in (envbind.live_pids_in(venv) or [])
        assert pid not in (envbind.live_pids_in(venv) or [])
    finally:
        if mode == "open_file" and not out.closed:
            out.close()


@pytest.mark.skipif(not Path("/proc").is_dir(), reason="needs /proc")
def test_unrelated_process_is_not_listed(tmp_path):
    venv = (tmp_path / "venv").resolve()
    venv.mkdir()
    with running(["sleep", "30"]) as pid:
        assert pid not in (envbind.live_pids_in(venv) or [])


# --- bind() against a fake interpreter ------------------------------------------------------------------

def test_bind_accepts_a_venv_that_imports_this_checkout(tmp_path):
    ck = checkout_at(tmp_path)
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py")
    rc, msgs = envbind.bind(ck, venv, adopt=True, binding_dir=tmp_path / "bind", pointer_dir=ck)
    assert rc == 0, msgs
    assert json.loads((tmp_path / "bind" / envbind.BINDING).read_text())["checkout"] == str(ck.resolve())


def test_bind_refuses_a_copy_of_jomission_inside_the_checkout_venv(tmp_path):
    ck = checkout_at(tmp_path)
    copy = ck / ".venv" / "lib" / "python3.14" / "site-packages" / "jomission" / "__init__.py"
    venv = fake_venv(tmp_path, jomission_file=copy)
    rc, msgs = envbind.bind(ck, venv, binding_dir=tmp_path / "bind", pointer_dir=ck)
    assert rc == 2 and "not bound to this checkout" in msgs[0]
    assert not (tmp_path / "bind" / envbind.BINDING).exists()


def test_bind_refuses_missing_jaxfne(tmp_path):
    ck = checkout_at(tmp_path)
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py",
                     versions=dict(VERS, jaxfne=None))
    rc, msgs = envbind.bind(ck, venv, binding_dir=tmp_path / "bind", pointer_dir=ck)
    assert rc == 2 and "missing jaxfne" in msgs[0]


@pytest.mark.parametrize("content", ["{not json", '{"schema": 1}', "[]"])
def test_bind_refuses_an_unparseable_or_partial_existing_binding(tmp_path, content):
    ck = checkout_at(tmp_path)
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py")
    bind_dir = tmp_path / "bind"
    bind_dir.mkdir()
    (bind_dir / envbind.BINDING).write_text(content, encoding="utf-8")
    rc, msgs = envbind.bind(ck, venv, binding_dir=bind_dir, pointer_dir=ck)
    assert rc == 2 and "does not parse" in msgs[0]
    assert (bind_dir / envbind.BINDING).read_text(encoding="utf-8") == content


def test_bind_is_idempotent_on_bytes_and_keeps_recorded_created_and_adopted(tmp_path):
    ck = checkout_at(tmp_path)
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py")
    bind_dir = tmp_path / "bind"
    write_binding(bind_dir, bound_record(ck.resolve(), adopted=False, created="2000-01-01T00:00:00Z"))
    rc, msgs = envbind.bind(ck, venv, adopt=True, binding_dir=bind_dir, pointer_dir=ck)
    assert rc == 0, msgs
    rec = json.loads((bind_dir / envbind.BINDING).read_text(encoding="utf-8"))
    assert rec["created"] == "2000-01-01T00:00:00Z" and rec["adopted"] is False
    first = (bind_dir / envbind.BINDING).read_bytes(), (ck / envbind.POINTER).read_bytes()
    rc2, msgs2 = envbind.bind(ck, venv, binding_dir=bind_dir, pointer_dir=ck)
    assert rc2 == 0 and all(m.endswith("unchanged") for m in msgs2[1:]), msgs2
    assert ((bind_dir / envbind.BINDING).read_bytes(), (ck / envbind.POINTER).read_bytes()) == first


def test_bind_dry_run_names_the_writes_and_writes_nothing(tmp_path):
    ck = checkout_at(tmp_path)
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py")
    rc, msgs = envbind.bind(ck, venv, dry_run=True, binding_dir=tmp_path / "bind", pointer_dir=ck)
    assert rc == 0 and all(m.endswith("would write") for m in msgs[1:]), msgs
    assert not (tmp_path / "bind").exists() and not (ck / envbind.POINTER).exists()


def test_live_process_blocks_rebind_through_bind_until_it_stops(tmp_path):
    ck = checkout_at(tmp_path)
    other = tmp_path / "other"
    other.mkdir()
    bind_dir = tmp_path / "bind"
    write_binding(bind_dir, bound_record(other.resolve()))
    venv = fake_venv(tmp_path, jomission_file=ck / "jomission" / "__init__.py")
    with open(venv / "held.log", "w", encoding="utf-8") as out, \
            running(["sleep", "30"], stdout=out):
        rc, msgs = envbind.bind(ck, venv, rebind=True, binding_dir=bind_dir, pointer_dir=ck)
        assert rc == 2 and "live processes" in msgs[0], msgs
    rc2, msgs2 = envbind.bind(ck, venv, rebind=True, binding_dir=bind_dir, pointer_dir=ck)
    assert rc2 == 0, msgs2
    assert json.loads((bind_dir / envbind.BINDING).read_text())["checkout"] == str(ck.resolve())


def test_bootstrap_cli_refuses_a_missing_venv_and_writes_nothing(tmp_path):
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "bootstrap_env.py"),
                        "--venv", str(tmp_path / "nope"), "--dry-run"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 2 and "no interpreter" in r.stdout


# --- bind() on the interpreter running the tests ---------------------------------------------------------

def test_bind_refuses_a_checkout_the_venv_does_not_import_and_writes_nothing(tmp_path):
    not_a_checkout = tmp_path / "empty_checkout"
    not_a_checkout.mkdir()
    bind_dir = tmp_path / "bind"
    rc, msgs = envbind.bind(not_a_checkout, Path(sys.prefix), binding_dir=bind_dir, pointer_dir=not_a_checkout)
    assert rc == 2 and "not bound to this checkout" in msgs[0]
    assert not (bind_dir / envbind.BINDING).exists()
    assert not (not_a_checkout / envbind.POINTER).exists()


@REAL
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
    assert ((bind_dir / envbind.BINDING).read_bytes(), (ptr / envbind.POINTER).read_bytes()) == first
