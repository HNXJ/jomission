"""Archive finished items of manifests/todo.json into manifests/todo_done.json, byte for byte.

Finished: DONE, RETIRED, SUPERSEDED, VOID. Live: OPEN, OPEN_AFTER_HARNESS, BLOCKED, LOCKED
(validate.py treats OPEN and OPEN_AFTER_HARNESS as live; LOCKED items are required by locked_gates;
BLOCKED items are held). A finished item that another file under manifests/ names (any file except
the two todo files) is pinned: it stays live and its references are printed. Item text is moved as
raw bytes, using the spans that sort_todo.py reads. Re-running changes nothing.
Usage: python scripts/archive_todo.py [--check | --apply]   (default --check writes nothing)
Exit: 0 nothing pending, or applied; 1 moves pending under --check; 2 refused.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sort_todo import split_items  # noqa: E402  raw item spans, shared with sort_todo

ROOT = Path(__file__).resolve().parents[1]
TODO = "manifests/todo.json"
DONE_FILE = "manifests/todo_done.json"
STATE = "manifests/current_state.json"
FINISHED = ("DONE", "RETIRED", "SUPERSEDED", "VOID")
LIVE = ("OPEN", "OPEN_AFTER_HARNESS", "BLOCKED", "LOCKED")
SCHEMA = "jomission.todo_done.v1"


def raw_items(text: str) -> list[tuple[int, int, dict]]:
    """Raw (start, end, item) spans of the top-level items array; empty array -> []."""
    if json.loads(text)["items"] == []:
        return []
    _, spans, _ = split_items(text)
    return spans


def separator(text: str) -> str:
    spans = raw_items(text)
    return text[spans[0][1] : spans[1][0]] if len(spans) > 1 else ",\n  "


def references(root: Path) -> dict[str, list[str]]:
    """Map each finished id to the manifests/ lines that name it (todo files excluded)."""
    files = {}
    for p in sorted((root / "manifests").rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and rel not in (TODO, DONE_FILE):
            files[rel] = p.read_text(encoding="utf-8", errors="replace").splitlines()
    todo = json.loads((root / TODO).read_text(encoding="utf-8"))
    found: dict[str, list[str]] = {}
    for it in todo["items"]:
        if it["status"] not in FINISHED:
            continue
        pat = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(it["id"]) + r"(?![A-Za-z0-9_-])")
        found[it["id"]] = [
            f"{rel}:{n}" for rel, lines in files.items() for n, line in enumerate(lines, 1) if pat.search(line)
        ]
    return found


def run(root: Path, apply: bool, out=print) -> int:
    live_text = (root / TODO).read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in live_text else "\n"
    todo = json.loads(live_text)
    if set(todo["statuses"]) != set(FINISHED) | set(LIVE):
        out(f"REFUSED: statuses {todo['statuses']} differ from FINISHED + LIVE")
        return 2
    by_id = {i["id"]: i for i in todo["items"]}
    if any(i["status"] not in FINISHED + LIVE for i in todo["items"]):
        out("REFUSED: an item has a status outside FINISHED + LIVE")
        return 2
    nxt = json.loads((root / STATE).read_text(encoding="utf-8"))["next_authorized_task"]
    if nxt in by_id and by_id[nxt]["status"] in FINISHED:
        out(f"REFUSED: next_authorized_task {nxt} is {by_id[nxt]['status']}; nothing archived")
        return 2

    old_raw, old_ids = [], []
    done_path = root / DONE_FILE
    if done_path.exists():
        old_text = done_path.read_bytes().decode("utf-8")
        for s, e, it in raw_items(old_text):
            old_raw.append(old_text[s:e])
            old_ids.append(it["id"])
    if len(set(old_ids)) != len(old_ids):
        out("REFUSED: duplicate ids inside the archive")
        return 2
    clash = sorted(set(old_ids) & set(by_id))
    if clash:
        out(f"REFUSED: ids both live and archived: {clash}")
        return 2

    refs = references(root)
    spans = raw_items(live_text)
    move = [s for s in spans if s[2]["status"] in FINISHED and not refs[s[2]["id"]]]
    pinned = [s[2]["id"] for s in spans if s[2]["status"] in FINISHED and refs[s[2]["id"]]]
    for pid in pinned:
        for r in refs[pid]:
            out(f"PINNED {pid}: {r}")

    n_total = len(spans) + len(old_ids)
    n_live_after = len(spans) - len(move)
    n_arch_after = len(old_ids) + len(move)
    out(
        f"COUNTS before: total={n_total} live={len(spans)} archive={len(old_ids)} | "
        f"after: live={n_live_after} archive={n_arch_after} sum={n_live_after + n_arch_after} | "
        f"moved={len(move)} pinned={len(pinned)}"
    )
    if not move:
        out("no change: nothing to move")
        return 0
    if not apply:
        out(f"would move {len(move)} items (--apply to write)")
        return 1
    if n_live_after < 1:
        out("REFUSED: no live item would remain")
        return 2

    moved_raw = [live_text[s:e] for s, e, _ in move]
    keep_raw = [live_text[s:e] for s, e, _ in spans if (s, e) not in {(m[0], m[1]) for m in move}]
    sep = separator(live_text)
    head, tail = live_text[: spans[0][0]], live_text[spans[-1][1] :]
    archive_text = (
        "{" + nl + ' "schema": "' + SCHEMA + '",' + nl + ' "items": [' + nl + "  "
        + sep.join(old_raw + moved_raw) + nl + " ]" + nl + "}" + nl
    )
    live_new = head + sep.join(keep_raw) + tail
    arch_check = json.loads(archive_text)["items"]
    live_check = json.loads(live_new)["items"]
    if [i["id"] for i in arch_check] != old_ids + [s[2]["id"] for s in move]:
        out("REFUSED: archive readback differs from the planned ids")
        return 2
    if [i["id"] for i in live_check] != [s[2]["id"] for s in spans if (s[0], s[1]) not in {(m[0], m[1]) for m in move}]:
        out("REFUSED: live readback differs from the planned ids")
        return 2
    (root / DONE_FILE).write_bytes(archive_text.encode("utf-8"))
    (root / TODO).write_bytes(live_new.encode("utf-8"))
    out(f"applied: moved {len(move)} items to {DONE_FILE}")
    return 0


def main(argv: list[str]) -> int:
    if set(argv) - {"--check", "--apply"}:
        print(__doc__)
        return 2
    return run(ROOT, apply="--apply" in argv)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
