"""Checkout freshness and task authority (jomission/harness/freshness.py).

Each case builds a throwaway bare origin and clones in tmp_path. No network, no writes outside tmp_path.
A FAIL row must name the stale fact; an accepted state must print no FAIL row.
"""

import json
import subprocess

import pytest

from jomission.harness import freshness

OLD, NEW = "SCI-OLD", "SCI-NEW"


def git(cwd, *args):
    r = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(cwd), *args],
                       capture_output=True, text=True, check=True)
    return r.stdout.strip()


def write_authority(path, task):
    (path / "manifests").mkdir(exist_ok=True)
    state = {"next_authorized_task": task, "current_gate": {"id": "GATE_X", "status": "FAIL"},
             "jaxfne_version": "0.5.8"}
    todo = {"items": [{"id": OLD, "status": "OPEN"}, {"id": NEW, "status": "OPEN"}]}
    (path / "manifests" / "current_state.json").write_text(json.dumps(state), encoding="utf-8")
    (path / "manifests" / "todo.json").write_text(json.dumps(todo), encoding="utf-8")


def commit(path, msg, task=None):
    if task is not None:
        write_authority(path, task)
    (path / "log.txt").write_text(msg + "\n", encoding="utf-8")
    git(path, "add", "--", "log.txt", "manifests")
    git(path, "commit", "-q", "-m", msg)


class World:
    def __init__(self, base):
        self.origin, self.repo, self.other = base / "origin.git", base / "repo", base / "other"
        git(base, "init", "-q", "--bare", "-b", "dev", str(self.origin))
        git(base, "init", "-q", "-b", "dev", str(self.repo))
        git(self.repo, "remote", "add", "origin", str(self.origin))
        write_authority(self.repo, OLD)
        commit(self.repo, "seed")
        git(self.repo, "push", "-q", "origin", "dev", "dev:main")
        git(base, "clone", "-q", str(self.origin), str(self.other))


@pytest.fixture
def world(tmp_path):
    return World(tmp_path)


def upstream(world, msg, task=None):
    """Another clone moves origin dev."""
    git(world.other, "pull", "-q", "--ff-only", "origin", "dev")
    commit(world.other, msg, task)
    git(world.other, "push", "-q", "origin", "dev")


def remote_heads(world):
    out = git(world.repo, "ls-remote", "--heads", "origin")
    return {line.split("\t")[1].removeprefix("refs/heads/"): line.split("\t")[0] for line in out.splitlines()}


def rows(world, *, offline=False, ci=False, remote="live", fetch=True):
    if fetch:  # a check-in fetches before it reads origin; the object must be local for the counts
        git(world.repo, "fetch", "-q", "origin")
    head = git(world.repo, "rev-parse", "HEAD")
    branch = git(world.repo, "rev-parse", "--abbrev-ref", "HEAD")
    branch = None if branch == "HEAD" else branch
    heads = remote_heads(world) if remote == "live" else remote
    return freshness.freshness_findings(world.repo, head, branch, heads, offline=offline, ci=ci)


def status_of(found, check):
    hits = [(s, d) for c, s, d in found if c == check]
    assert hits, f"no {check!r} row in {found}"
    return hits[0]


def no_fail(found):
    return [r for r in found if r[1] == "FAIL"] == []


# --- must FAIL -------------------------------------------------------------------------------------

def test_merged_and_deleted_branch_with_moved_upstream_authority_fails(world):
    git(world.repo, "switch", "-q", "-c", "_temp_feature")
    commit(world.repo, "feature")
    git(world.repo, "push", "-q", "origin", "_temp_feature")
    git(world.repo, "switch", "-q", "dev")
    git(world.repo, "merge", "-q", "--ff-only", "_temp_feature")
    git(world.repo, "push", "-q", "origin", "dev")
    upstream(world, "moves authority", task=NEW)
    git(world.repo, "switch", "-q", "_temp_feature")
    git(world.repo, "push", "-q", "origin", "--delete", "_temp_feature")
    found = rows(world)
    assert status_of(found, "branch standing")[0] == "FAIL"
    assert "retired branch" in status_of(found, "branch standing")[1]
    state, detail = status_of(found, "task authority")
    assert state == "FAIL" and OLD in detail and NEW in detail


def test_dev_behind_remote_dev_fails_and_unchanged_authority_passes(world):
    upstream(world, "unrelated upstream")
    found = rows(world)
    state, detail = status_of(found, "integration freshness")
    assert state == "FAIL" and "behind origin dev 1" in detail
    assert status_of(found, "task authority")[0] == "ok"


def test_temp_branch_whose_base_authority_was_superseded_fails(world):
    git(world.repo, "switch", "-q", "-c", "_temp_x")
    commit(world.repo, "x work")
    git(world.repo, "push", "-q", "origin", "_temp_x")
    upstream(world, "pointer moves", task=NEW)
    found = rows(world)
    assert status_of(found, "branch standing")[0] == "ok"
    assert status_of(found, "integration freshness")[0] == "info"
    state, detail = status_of(found, "task authority")
    assert state == "FAIL" and OLD in detail and NEW in detail


def test_remote_dev_object_missing_fails_with_or_without_ci(world):
    for ci in (False, True):
        found = rows(world, ci=ci, remote={"dev": "0" * 40, "main": git(world.repo, "rev-parse", "HEAD")})
        assert status_of(found, "integration object")[0] == "FAIL"


def test_upstream_not_fetched_fails_with_the_fetch_command(world):
    upstream(world, "unfetched upstream")
    found = rows(world, fetch=False)
    state, detail = status_of(found, "integration object")
    assert state == "FAIL" and "git fetch origin dev" in detail


def test_unreachable_origin_fails_integration_object(world):
    found = rows(world, remote=None)
    assert status_of(found, "integration object")[0] == "FAIL"
    assert status_of(found, "task authority")[0] == "unknown"


def test_unreadable_upstream_authority_fails(world):
    git(world.other, "pull", "-q", "--ff-only", "origin", "dev")
    git(world.other, "rm", "-q", "manifests/current_state.json")
    git(world.other, "commit", "-q", "-m", "drop state")
    git(world.other, "push", "-q", "origin", "dev")
    state, detail = status_of(rows(world), "task authority")
    assert state == "FAIL" and "cannot read" in detail


# --- must pass (no FAIL row) -----------------------------------------------------------------------

def test_dev_at_remote_head_passes(world):
    found = rows(world)
    assert no_fail(found)
    assert status_of(found, "integration freshness")[0] == "ok"
    assert status_of(found, "task authority")[0] == "ok"


def test_unpublished_temp_branch_with_local_commits_passes(world):
    git(world.repo, "switch", "-q", "-c", "_temp_y")
    commit(world.repo, "y local")
    found = rows(world)
    assert no_fail(found)
    assert "unpublished" in status_of(found, "branch standing")[1]
    assert status_of(found, "integration freshness")[0] == "info"


def test_temp_branch_thirty_behind_with_authority_unchanged_passes(world):
    git(world.repo, "switch", "-q", "-c", "_temp_z")
    commit(world.repo, "z")
    git(world.repo, "push", "-q", "origin", "_temp_z")
    for i in range(30):
        upstream(world, f"upstream {i}")
    found = rows(world)
    assert no_fail(found)
    assert "behind origin dev 30" in status_of(found, "integration freshness")[1]
    assert status_of(found, "task authority")[0] == "ok"


def test_temp_branch_changing_pointer_passes_with_note(world):
    git(world.repo, "switch", "-q", "-c", "_temp_p")
    commit(world.repo, "p pointer", task=NEW)
    found = rows(world)
    assert no_fail(found)
    state, detail = status_of(found, "task authority")
    assert state == "ok" and "changed on this branch, unmerged" in detail


def test_detached_head_at_remote_dev_passes(world):
    git(world.repo, "checkout", "-q", "--detach", "dev")
    found = rows(world)
    assert no_fail(found)
    assert "detached" in status_of(found, "branch standing")[1]


def test_ci_run_on_stale_main_reports_information_not_failure(world):
    git(world.repo, "branch", "main", "dev")
    git(world.repo, "switch", "-q", "main")
    upstream(world, "pointer moves", task=NEW)
    assert status_of(rows(world), "task authority")[0] == "FAIL"
    found = rows(world, ci=True)
    assert no_fail(found)
    assert status_of(found, "task authority")[0] == "info"


# --- null: offline is unknown, never ok -------------------------------------------------------------

def test_offline_reports_every_check_unknown_and_states_the_limit(world):
    found = rows(world, offline=True)
    assert no_fail(found)
    assert all(s == "unknown" for _, s, _ in found)
    assert any("cannot authorize scientific work" in d for _, _, d in found)
