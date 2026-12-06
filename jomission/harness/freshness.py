"""Checkout freshness and task authority, from git alone: no network, no writes.

`freshness_findings` answers four questions before a checkout is trusted: is the integration object (origin dev)
present locally; is the branch still live; is `dev` behind its remote; is the task this checkout would execute still
the one origin dev authorizes. `scripts/project_check.py` supplies the remote refs from `git ls-remote`.

Rows are (check, status, detail). Status is ok, FAIL, warn, info or unknown; only FAIL is a failure. warn marks a
deleted branch whose commits are on no remote. Under CI (`ci=True`) the rows that need origin dev as a local commit
(integration object, integration freshness, task authority) print info or unknown, never FAIL, except three rows that
FAIL under CI too: integration object "origin unreachable", integration freshness "cannot count commits against origin
dev", and branch standing "retired branch <branch>: published, deleted on origin". A CI checkout is detached, so its
branch standing reads "detached HEAD: not applicable" because project_check passes branch=None.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

PROTECTED = ("dev", "main")
STATE, TODO = "manifests/current_state.json", "manifests/todo.json"
CHECKS = ("integration object", "branch standing", "integration freshness", "task authority")
RETIRED_HINT = "; a new branch reusing a deleted name: git fetch --prune origin"


def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.returncode, r.stdout.strip()


def _has_commit(root: Path, sha: str) -> bool:
    return _git(root, "cat-file", "-e", f"{sha}^{{commit}}")[0] == 0


def _is_ancestor(root: Path, a: str, b: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", a, b)[0] == 0


def _count(root: Path, rng: str) -> int | None:
    rc, out = _git(root, "rev-list", "--count", rng)
    return int(out) if rc == 0 and out.isdigit() else None


def _published(root: Path, branch: str) -> bool:
    """Published: the upstream config names origin's branch of the same name, or a remote-tracking ref exists.
    Limit: pushed without -u and deleted in the same clone reads unpublished; with -u, FAIL if integrated, else warn."""
    if _git(root, "config", "--get", f"branch.{branch}.merge")[1] == f"refs/heads/{branch}":
        return True
    return _git(root, "show-ref", "--verify", "--quiet", f"refs/remotes/origin/{branch}")[0] == 0


def _manifest(root: Path, rev: str | None, path: str) -> str | None:
    """A manifest at `rev`, or the working-tree file when `rev` is None; None when unreadable."""
    if rev is None:
        try:
            return (root / path).read_text(encoding="utf-8")
        except (OSError, ValueError):
            return None
    rc, out = _git(root, "show", f"{rev}:{path}")
    return out if rc == 0 else None


def authority(root: Path, rev: str | None) -> dict | None:
    """The task authority at `rev` (None: the working tree); None when a manifest is missing or does not parse."""
    state_text, todo_text = _manifest(root, rev, STATE), _manifest(root, rev, TODO)
    if state_text is None or todo_text is None:
        return None
    try:
        state, todo = json.loads(state_text), json.loads(todo_text)
    except ValueError:
        return None
    if not isinstance(state, dict) or not isinstance(todo, dict):
        return None
    task = state.get("next_authorized_task")
    item = next((i for i in todo.get("items", []) if i.get("id") == task), {})
    gate = state.get("current_gate") or {}
    return {"task": task, "task_status": item.get("status"), "blocked_by": item.get("blocked_by"),
            "gate": gate.get("id"), "gate_status": gate.get("status"), "jaxfne": state.get("jaxfne_version")}


def _head_rev(root: Path, head: str) -> str | None:
    """The HEAD side reads the working tree (what a session reads) when `head` is checked out; else git."""
    return None if _git(root, "rev-parse", "HEAD")[1] == head else head


def _show(a: dict) -> str:
    blocked = f", blocked_by {a['blocked_by']}" if a["blocked_by"] else ""
    return (f"{a['task']} {a['task_status']} (gate {a['gate']} {a['gate_status']}, "
            f"jaxfne {a['jaxfne']}{blocked})")


def freshness_findings(root: Path, head: str, branch: str | None, remote: dict[str, str] | None,
                       *, offline: bool = False, ci: bool = False) -> list[tuple[str, str, str]]:
    """Rows for one checkout. `remote` maps each origin branch to its SHA; None means origin is unreachable."""
    if offline:
        limit = "offline: task authority freshness is UNKNOWN; this run cannot authorize scientific work"
        return [(c, "unknown", limit if c == "task authority" else "offline: origin is not read") for c in CHECKS]
    if remote is None:
        return [("integration object", "FAIL", "origin unreachable: ls-remote failed; no remote SHA")] + [
            (c, "unknown", "origin unreachable") for c in CHECKS[1:]]

    soft = " (CI: information)" if ci else ""
    rows = []
    rd = remote.get("dev")
    have = rd is not None and _has_commit(root, rd)
    if have:
        rows.append(("integration object", "ok", f"origin dev {rd[:7]} is a local commit"))
    else:
        where = rd[:7] if rd else "absent"
        rows.append(("integration object", "info" if ci else "FAIL",
                     f"origin dev {where} is not a local commit: git fetch origin dev{soft}"))

    if branch is None:
        rows.append(("branch standing", "ok", "detached HEAD: not applicable"))
    elif branch in remote:
        rows.append(("branch standing", "ok", f"published: origin {branch} {remote[branch][:7]}"))
    elif branch in PROTECTED or not _published(root, branch):
        rows.append(("branch standing", "ok", f"unpublished: {branch} is not on origin"))
    else:
        in_dev = have and _is_ancestor(root, head, rd)
        main_listed = "main" in remote
        main_local = main_listed and _has_commit(root, remote["main"])
        in_main = main_local and _is_ancestor(root, head, remote["main"])
        if in_dev:
            rows.append(("branch standing", "FAIL",
                         f"retired branch {branch}: published, deleted on origin, HEAD in origin dev; "
                         f"git switch dev, git merge --ff-only origin/dev, then git branch -d {branch}"
                         f"{RETIRED_HINT}"))
        elif not have or (main_listed and not main_local):  # the integration object is unread: no claim
            rows.append(("branch standing", "unknown",
                         f"origin deleted {branch}; origin dev or main is not a local commit, so integration is "
                         "unknown: git fetch origin"))
        elif in_main:
            rows.append(("branch standing", "FAIL",
                         f"retired branch {branch}: published, deleted on origin, HEAD in origin main only "
                         f"(origin dev does not contain it): report this; switch to dev before further work"
                         f"{RETIRED_HINT}"))
        else:
            rows.append(("branch standing", "warn",
                         f"origin deleted {branch}; HEAD is in neither origin dev nor origin main "
                         "(unmerged, or squash-merged)"))

    if not have:
        rows.append(("integration freshness", "unknown", "needs origin dev, which is not a local commit"))
        rows.append(("task authority", "unknown", "needs origin dev, which is not a local commit"))
        return rows

    behind, ahead = _count(root, f"{head}..{rd}"), _count(root, f"{rd}..{head}")
    if behind is None or ahead is None:
        rows.append(("integration freshness", "FAIL", "cannot count commits against origin dev"))
    elif branch == "dev":
        if behind > 0:
            fix = "diverged: rebase on origin/dev" if ahead else "git merge --ff-only origin/dev"
            rows.append(("integration freshness", "info" if ci else "FAIL",
                         f"behind origin dev {behind}, ahead {ahead}: {fix}{soft}"))
        else:
            rows.append(("integration freshness", "ok", f"behind origin dev 0, ahead {ahead}"))
    else:
        rows.append(("integration freshness", "info",
                     f"behind origin dev {behind}, ahead {ahead} (information on "
                     f"{branch or 'detached HEAD'})"))

    mb = _git(root, "merge-base", head, rd)
    if mb[0] != 0 or not mb[1]:
        rows.append(("task authority", "info" if ci else "FAIL",
                     f"cannot establish authority freshness: no merge-base between HEAD and origin dev; "
                     f"git fetch origin dev{soft}"))
        return rows
    hrev = _head_rev(root, head)
    aM, aR, aH = authority(root, mb[1]), authority(root, rd), authority(root, hrev)
    if aM is None or aR is None or aH is None:
        bad = [n for n, a in (("merge-base", aM), ("origin dev", aR), ("HEAD", aH)) if a is None]
        rows.append(("task authority", "info" if ci else "FAIL",
                     f"cannot read {STATE} or {TODO} at {', '.join(bad)}{soft}"))
    elif aR == aM:
        note = ""
        if aH != aM:  # HEAD checked out: aH is the working tree; the committed HEAD tells the two cases apart
            uncommitted = hrev is None and authority(root, head) == aM
            note = ("; changed in the working tree, uncommitted" if uncommitted
                    else "; changed on this branch, unmerged")
        rows.append(("task authority", "ok", f"{_show(aH)}{note}"))
    elif aH == aR:
        rows.append(("task authority", "ok", f"origin dev moved the authority to {aR['task']}; HEAD has it"))
    else:
        rows.append(("task authority", "info" if ci else "FAIL",
                     f"task authority stale: this checkout authorizes {_show(aH)}; origin dev authorizes "
                     f"{_show(aR)}; merge or rebase origin/dev{soft}"))
    return rows
