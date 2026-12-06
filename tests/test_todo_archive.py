"""scripts/archive_todo.py, run on copies of manifests/ under tmp_path (the real manifests are never written)."""
from __future__ import annotations

import importlib.util
import json
import shutil
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("archive_todo", ROOT / "scripts" / "archive_todo.py")
at = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(at)
FINISHED = set(at.FINISHED)


def _copy(tmp_path: Path) -> Path:
    shutil.copytree(ROOT / "manifests", tmp_path / "manifests")
    return tmp_path


def _raw(text: str) -> list[bytes]:
    return [text[s:e].encode("utf-8") for s, e, _ in at.raw_items(text)]


def _snapshot(root: Path) -> tuple[bytes, bytes | None]:
    done = root / at.DONE_FILE
    return (root / at.TODO).read_bytes(), (done.read_bytes() if done.exists() else None)


def _quiet(_line: str) -> None:
    return None


def test_archive_items_are_byte_identical_and_complete(tmp_path):
    root = _copy(tmp_path)
    before = (root / at.TODO).read_bytes().decode("utf-8")
    refs = at.references(root)
    lines: list[str] = []
    assert at.run(root, apply=True, out=lines.append) == 0
    live_text = (root / at.TODO).read_bytes().decode("utf-8")
    done_text = (root / at.DONE_FILE).read_bytes().decode("utf-8")
    live_raw, done_raw = _raw(live_text), _raw(done_text)
    original = _raw(before)
    # live + archive, concatenated, are the original items byte for byte (as a multiset: order interleaves)
    assert Counter(live_raw + done_raw) == Counter(original)
    assert len(live_raw) + len(done_raw) == len(original) > 0
    # every archived item is a verbatim slice of the original file
    assert all(raw in before.encode("utf-8") for raw in done_raw)
    # archived items are finished and unpinned; live finished items are pinned
    done_ids = [json.loads(r)["id"] for r in done_raw]
    live_items = json.loads(live_text)["items"]
    assert all(json.loads(r)["status"] in FINISHED and not refs[json.loads(r)["id"]] for r in done_raw)
    assert all(i["status"] not in FINISHED or refs[i["id"]] for i in live_items)
    assert len(done_ids) == len(set(done_ids))
    total = len(original)
    assert any(f"sum={total}" in line for line in lines if line.startswith("COUNTS before"))


def test_second_run_changes_nothing(tmp_path):
    root = _copy(tmp_path)
    assert at.run(root, apply=True, out=_quiet) == 0
    first = _snapshot(root)
    lines: list[str] = []
    assert at.run(root, apply=True, out=lines.append) == 0
    assert _snapshot(root) == first
    assert "no change: nothing to move" in lines


def test_check_mode_writes_nothing(tmp_path):
    root = _copy(tmp_path)
    before = _snapshot(root)
    lines: list[str] = []
    assert at.run(root, apply=False, out=lines.append) == 1
    assert _snapshot(root) == before
    assert any(line.startswith("would move") for line in lines)


def test_refuses_when_next_task_is_finished(tmp_path):
    root = _copy(tmp_path)
    todo = json.loads((root / at.TODO).read_text(encoding="utf-8"))
    finished = next(i["id"] for i in todo["items"] if i["status"] in FINISHED)
    state_path = root / at.STATE
    state = json.loads(state_path.read_text(encoding="utf-8"))
    state["next_authorized_task"] = finished
    state_path.write_text(json.dumps(state), encoding="utf-8")
    before = _snapshot(root)
    lines: list[str] = []
    assert at.run(root, apply=True, out=lines.append) == 2
    assert _snapshot(root) == before
    assert any(f"next_authorized_task {finished}" in line and "REFUSED" in line for line in lines)


def test_new_reference_pins_an_item_live(tmp_path):
    root = _copy(tmp_path)
    refs = at.references(root)
    unpinned = next(i for i, r in refs.items() if not r)
    (root / "manifests" / "scratch_reference.md").write_text(f"names {unpinned}.\n", encoding="utf-8")
    assert at.run(root, apply=True, out=_quiet) == 0
    live_ids = {i["id"] for i in json.loads((root / at.TODO).read_text(encoding="utf-8"))["items"]}
    done_ids = {json.loads(r)["id"] for r in _raw((root / at.DONE_FILE).read_text(encoding="utf-8"))}
    assert unpinned in live_ids and unpinned not in done_ids


def test_unknown_status_is_refused(tmp_path):
    root = _copy(tmp_path)
    todo_path = root / at.TODO
    todo = json.loads(todo_path.read_text(encoding="utf-8"))
    todo["items"][0]["status"] = "MAYBE"
    todo_path.write_text(json.dumps(todo, indent=1), encoding="utf-8")
    before = _snapshot(root)
    assert at.run(root, apply=True, out=_quiet) == 2
    assert _snapshot(root) == before
