"""Archive finished items of manifests/todo.json into manifests/todo_done.json, byte for byte.

Finished (todo_store.FINISHED): DONE, RETIRED, SUPERSEDED, VOID. Live: OPEN, OPEN_AFTER_HARNESS, BLOCKED, LOCKED.
Every finished item moves; no reference pins an item, because validate.py resolves ids against both files.
Item text moves as raw bytes, using the spans that sort_todo.py reads. Re-running changes nothing.
An existing archive keeps its other top-level keys as raw bytes.
Interrupted apply: the archive is written first. A finished live item whose raw bytes equal its archived copy is
removed from live and not appended again; the same id with other bytes is refused.
Usage: python scripts/archive_todo.py [--check | --apply]   (default --check writes nothing)
Exit: 0 nothing pending, or applied; 1 moves pending under --check; 2 refused; 3 error.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT))
from sort_todo import split_items  # noqa: E402  raw item spans, shared with sort_todo
from jomission.harness import todo_store  # noqa: E402  the one home of the archive

TODO = "manifests/todo.json"
DONE_FILE = todo_store.ARCHIVE
STATE = "manifests/current_state.json"
FINISHED = todo_store.FINISHED
LIVE = ("OPEN", "OPEN_AFTER_HARNESS", "BLOCKED", "LOCKED")
SCHEMA = todo_store.SCHEMA


def raw_items(text: str) -> list[tuple[int, int, dict]]:
    """Raw (start, end, item) spans of the top-level items array; empty array -> []."""
    if json.loads(text)["items"] == []:
        return []
    _, spans, _ = split_items(text)
    return spans


def separator(text: str) -> str:
    spans = raw_items(text)
    return text[spans[0][1] : spans[1][0]] if len(spans) > 1 else ",\n  "


def _archive_frame(text: str, nl: str) -> tuple[str, str]:
    """Raw text before the first archived item and after the last; an append keeps both (D2-F2)."""
    spans = raw_items(text)
    if spans:
        return text[: spans[0][0]], text[spans[-1][1] :]
    open_at = text.index("[", text.index('"items"')) + 1
    close_at = text.index("]", open_at)
    return text[:open_at] + nl + "  ", nl + " " + text[close_at:]


def _result(code: int, msgs: list[str], **kw) -> dict:
    base = {"code": code, "msgs": msgs, "move": 0, "keep": 0, "appended": 0, "recovered": 0,
            "archive": None, "live": None}
    base.update(kw)
    return base


def plan(root: Path) -> dict:
    """Read-only plan. code 0: nothing pending; 1: moves pending; 2: refused. archive/live hold the new texts."""
    live_text = (root / TODO).read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in live_text else "\n"
    todo = json.loads(live_text)
    if set(todo["statuses"]) != set(FINISHED) | set(LIVE):
        return _result(2, [f"REFUSED: statuses {todo['statuses']} differ from FINISHED + LIVE"])
    if any(i["status"] not in FINISHED + LIVE for i in todo["items"]):
        return _result(2, ["REFUSED: an item has a status outside FINISHED + LIVE"])
    spans = raw_items(live_text)
    live_ids = [it["id"] for _, _, it in spans]
    if len(set(live_ids)) != len(live_ids):
        return _result(2, ["REFUSED: duplicate ids inside todo.json"])
    status_of = {i["id"]: i["status"] for i in todo["items"]}
    status_of.update({i["id"]: i["status"] for i in todo_store.items(root)})
    nxt = json.loads((root / STATE).read_text(encoding="utf-8"))["next_authorized_task"]
    if nxt is not None and status_of.get(nxt) in FINISHED:
        return _result(2, [f"REFUSED: next_authorized_task {nxt} is {status_of[nxt]}; nothing archived"])

    old_text = (root / DONE_FILE).read_bytes().decode("utf-8") if (root / DONE_FILE).exists() else None
    old_raw, old_ids = [], []
    for s, e, it in (raw_items(old_text) if old_text is not None else []):
        old_raw.append(old_text[s:e])
        old_ids.append(it["id"])
    if len(set(old_ids)) != len(old_ids):
        return _result(2, ["REFUSED: duplicate ids inside the archive"])
    archived = dict(zip(old_ids, old_raw))
    clash = sorted(
        it["id"] for s, e, it in spans
        if it["id"] in archived and (live_text[s:e] != archived[it["id"]] or it["status"] not in FINISHED)
    )
    if clash:
        return _result(2, [f"REFUSED: ids in both files with differing bytes or a live status: {clash}"])

    move = [sp for sp in spans if sp[2]["status"] in FINISHED]
    recovered = [sp for sp in move if sp[2]["id"] in archived]
    appended = [sp for sp in move if sp[2]["id"] not in archived]
    keep = [sp for sp in spans if sp[2]["status"] not in FINISHED]
    msgs = [
        f"COUNTS before: total={len(set(live_ids) | set(old_ids))} live={len(spans)} archive={len(old_ids)} | "
        f"after: live={len(keep)} archive={len(old_ids) + len(appended)} "
        f"sum={len(keep) + len(old_ids) + len(appended)} | moved={len(move)} recovered={len(recovered)}"
    ]
    if not move:
        return _result(0, msgs + ["no change: nothing to move"], keep=len(keep))

    sep = separator(live_text)
    archive_text = None
    if appended:
        if old_text is None:
            head = "{" + nl + ' "schema": "' + SCHEMA + '",' + nl + ' "items": [' + nl + "  "
            tail = nl + " ]" + nl + "}" + nl
        else:
            head, tail = _archive_frame(old_text, nl)  # an existing archive keeps its other top-level keys
        archive_text = head + sep.join(old_raw + [live_text[s:e] for s, e, _ in appended]) + tail
    head, tail = live_text[: spans[0][0]], live_text[spans[-1][1] :]
    live_new = head + sep.join(live_text[s:e] for s, e, _ in keep) + tail
    planned_archive = old_ids + [it["id"] for _, _, it in appended]
    if archive_text is not None and [i["id"] for i in json.loads(archive_text)["items"]] != planned_archive:
        return _result(2, ["REFUSED: archive readback differs from the planned ids"])
    if [i["id"] for i in json.loads(live_new)["items"]] != [it["id"] for _, _, it in keep]:
        return _result(2, ["REFUSED: live readback differs from the planned ids"])
    return _result(1, msgs, move=len(move), keep=len(keep), appended=len(appended), recovered=len(recovered),
                   archive=archive_text, live=live_new)


def _write_atomic(path: Path, data: bytes) -> None:
    """Write through a temporary file in the same directory, then os.replace."""
    tmp = path.with_name("_temp_" + path.name)
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def run(root: Path, apply: bool, out=print) -> int:
    p = plan(root)
    for m in p["msgs"]:
        out(m)
    if p["code"] != 1:
        return p["code"]
    if not apply:
        out(f"would move {p['move']} items (--apply to write)")
        return 1
    if p["keep"] < 1:
        out("REFUSED: no live item would remain")
        return 2
    if p["archive"] is not None:
        _write_atomic(root / DONE_FILE, p["archive"].encode("utf-8"))
    _write_atomic(root / TODO, p["live"].encode("utf-8"))
    out(f"applied: moved {p['move']} items to {DONE_FILE} ({p['appended']} appended, "
        f"{p['recovered']} already archived)")
    return 0


def pending(root: Path) -> tuple[int, int]:
    """(1, n) when a dry run would move n finished items; (0, 0) or (2, 0) otherwise; (3, 0) on error."""
    try:
        p = plan(root)
    except Exception:  # read-only caller: report, never raise
        return 3, 0
    return (1, p["move"]) if p["code"] == 1 else (p["code"], 0)


def main(argv: list[str]) -> int:
    if set(argv) - {"--check", "--apply"}:
        print(__doc__)
        return 2
    try:
        return run(ROOT, apply="--apply" in argv)
    except Exception as exc:  # any failure is exit 3; an interrupted apply is finished by the rerun
        print(f"ERROR: {type(exc).__name__}: {exc}")
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
