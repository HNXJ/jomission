"""Single home of the finished-item archive, manifests/todo_done.json.

scripts/archive_todo.py writes the archive. validate.py, scripts/build_dash.py and
scripts/build_series_dashboard.py read it through this module. An absent file reads as an empty archive.
Standard library only: the dashboard builders load this file by path, without the jomission package (D2-F1).
"""

from __future__ import annotations

import json
from pathlib import Path

ARCHIVE = "manifests/todo_done.json"
SCHEMA = "jomission.todo_done.v1"
FINISHED = ("DONE", "RETIRED", "SUPERSEDED", "VOID")


def document(root: Path) -> dict:
    """Parsed archive; {"schema", "items": []} when the file is absent."""
    path = Path(root) / ARCHIVE
    if not path.exists():
        return {"schema": SCHEMA, "items": []}
    return json.loads(path.read_text(encoding="utf-8"))


def items(root: Path) -> list[dict]:
    """Archived items, [] when the file is absent."""
    return document(root).get("items", [])


def validate_archive(root: Path, live_items: list[dict], required_keys: tuple[str, ...]) -> list[str]:
    """Archive coverage: schema string, required keys, FINISHED statuses, no id twice, no id also live."""
    doc = document(root)
    err = []
    if doc.get("schema") != SCHEMA:
        err.append(f"todo_done schema {doc.get('schema')} != {SCHEMA}")
    if "items" not in doc:
        err.append("todo_done has no items array")
    arch = doc.get("items", [])
    ids = [i.get("id") for i in arch]
    if len(ids) != len(set(ids)):
        err.append("duplicate ids inside todo_done.json")
    for it in arch:
        for k in required_keys:
            if k not in it:
                err.append(f"{it.get('id')}: archived item missing {k}")
        if it.get("status") not in FINISHED:
            err.append(f"{it.get('id')}: archived status {it.get('status')} not in FINISHED")
    live_ids = {i.get("id") for i in live_items}
    err += [f"{i}: in both todo.json and todo_done.json" for i in sorted(set(ids) & live_ids, key=str)]
    return err
