"""Bind a virtualenv to one jomission checkout. Stdlib only: loaded by file path, not through the package.

A binding is `<venv>/jomission_binding.json`: the checkout (realpath), the Python version, the versions of the
execution packages, a digest of the installed jaxfne sources, and a fingerprint over the versions. A pointer,
`<checkout>/.jomission_env.json` (gitignored), names the venv. `project_check.py` compares the running environment
with its binding. `scripts/bootstrap_env.py` writes both files and installs nothing.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

PACKAGES = ("jax", "jaxlib", "numpy", "scipy", "jaxfne")
SCHEMA = "jomission-venv-binding/1"
POINTER_SCHEMA = "jomission-env-pointer/1"
BINDING = "jomission_binding.json"
POINTER = ".jomission_env.json"
REQUIRED = ("schema", "checkout", "python", "versions", "jaxfne_sha256", "fingerprint", "adopted", "created")

# Run by the target interpreter from an empty directory with PYTHONPATH cleared, so `import jomission` means what a
# standalone script would see. Prints one JSON line.
PROBE = r'''
import hashlib, importlib.metadata as md, json, pathlib, sys
out = {"python": sys.version.split()[0], "prefix": sys.prefix, "versions": {}}
for n in ("jax", "jaxlib", "numpy", "scipy", "jaxfne"):
    try:
        out["versions"][n] = md.version(n)
    except md.PackageNotFoundError:
        out["versions"][n] = None
try:
    import jaxfne
    root = pathlib.Path(jaxfne.__file__).parent
    h = hashlib.sha256()
    for p in sorted(root.rglob("*.py")):
        h.update(f"{p.relative_to(root).as_posix()}\0{hashlib.sha256(p.read_bytes()).hexdigest()}\n".encode())
    out["jaxfne_sha256"] = h.hexdigest()
except Exception:
    out["jaxfne_sha256"] = None
try:
    import jomission
    out["jomission_file"] = str(pathlib.Path(jomission.__file__).resolve())
except Exception:
    out["jomission_file"] = None
print(json.dumps(out, sort_keys=True))
'''


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def probe(python: Path) -> dict:
    """What `python` sees, probed outside any checkout. Raises RuntimeError when the probe cannot run."""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    with tempfile.TemporaryDirectory() as cwd:
        r = subprocess.run([str(python), "-c", PROBE], cwd=cwd, env=env, capture_output=True, text=True,
                           timeout=600)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"probe of {python} failed: {r.stderr.strip()[-300:]}")
    return json.loads(r.stdout.strip().splitlines()[-1])


def fingerprint(versions: dict) -> str:
    text = "".join(f"{n}=={versions.get(n)}\n" for n in PACKAGES)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def record(checkout: Path, probed: dict, *, adopted: bool, created: str) -> dict:
    versions = {n: probed["versions"].get(n) for n in PACKAGES}
    return {"schema": SCHEMA, "checkout": str(checkout.resolve()), "python": probed["python"],
            "versions": versions, "jaxfne_sha256": probed["jaxfne_sha256"],
            "fingerprint": fingerprint(versions), "adopted": adopted, "created": created}


def dumps(obj: dict) -> str:
    return json.dumps(obj, indent=1, sort_keys=True) + "\n"


def read_binding(venv: Path) -> dict | None:
    """The binding in `venv`, None when there is none. Raises ValueError when it does not parse or lacks fields."""
    path = venv / BINDING
    if not path.is_file():
        return None
    rec = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rec, dict) or any(k not in rec for k in REQUIRED) or not isinstance(rec["versions"], dict):
        raise ValueError(f"not a binding: needs {', '.join(REQUIRED)}")
    return rec


def differences(bound: dict, current: dict) -> list[str]:
    """What differs between a recorded binding and the running environment; empty when they agree."""
    out = []
    bv = bound["versions"]
    for n in PACKAGES:
        a, b = bv.get(n), current["versions"].get(n)
        if a != b:
            out.append(f"{n} {a} bound, {b} running")
    if bound["python"] != current["python"]:
        out.append(f"python {bound['python']} bound, {current['python']} running")
    if bound["fingerprint"] != fingerprint(bv):
        out.append("binding fingerprint does not match its own versions")
    if bound["jaxfne_sha256"] != current.get("jaxfne_sha256"):
        out.append("jaxfne sources differ from the binding")
    return out


def binding_rows(checkout: Path, prefix: Path, current: dict,
                 env_checkout: str | None) -> list[tuple[str, str, str]]:
    """(check, status, detail) rows for the environment that runs project_check. status: ok, FAIL or warn."""
    rows = []
    if env_checkout is not None and Path(env_checkout).resolve() != checkout.resolve():
        rows.append(("checkout env", "FAIL",
                     f"JOMISSION_CHECKOUT is {env_checkout}, not this checkout {checkout.resolve()}"))
    try:
        bound = read_binding(prefix)
    except ValueError as e:
        return rows + [("venv binding", "FAIL", f"{prefix / BINDING} does not parse: {e}")]
    if bound is None:
        return rows + [("venv binding", "warn",
                        f"{prefix} has no binding; bind it: python scripts/bootstrap_env.py --venv {prefix} --adopt")]
    diffs = []
    if bound["schema"] != SCHEMA:
        diffs.append(f"schema {bound['schema']} is not {SCHEMA}")
    if bound["checkout"] != str(checkout.resolve()):
        diffs.append(f"bound to {bound['checkout']}, this checkout is {checkout.resolve()}")
    expected = checkout.resolve() / "jomission" / "__init__.py"
    if current.get("jomission_file") != str(expected):
        diffs.append(f"running jomission imports from {current.get('jomission_file')}, not {expected}")
    diffs += differences(bound, current)
    if diffs:
        return rows + [("venv binding", "FAIL", "; ".join(diffs))]
    return rows + [("venv binding", "ok", f"bound to this checkout; fingerprint {bound['fingerprint'][:12]}")]


def rebind_decision(bound_checkout: str | None, checkout: Path, *, rebind: bool, other_exists: bool,
                    live_pids: list[int] | None) -> tuple[bool, str]:
    """Whether a binding may be written over an existing one. live_pids None means the platform cannot list them."""
    me = str(checkout.resolve())
    if bound_checkout is None:
        return True, "new binding"
    if bound_checkout == me:
        return True, "same checkout: rewrite"
    if other_exists and not rebind:
        return False, f"bound to {bound_checkout}, which exists; pass --rebind to take it over"
    if live_pids is None:
        return False, "UNKNOWN: this platform cannot list running processes; refusing to rebind"
    if live_pids:
        return False, f"refusing to rebind: live processes run from this venv: {live_pids}"
    return True, f"rebinding from {bound_checkout}" + (" (--rebind)" if rebind else " (checkout missing)")


def _runs_from(proc: Path, prefix: str) -> bool:
    """Best effort. True when the process's argv names a path under `prefix`, it was activated there
    (VIRTUAL_ENV), or it holds an open file under it. Unreadable entries (other users) count as no evidence."""
    try:
        if any(a.decode("utf-8", "replace").startswith(prefix + os.sep)
               for a in (proc / "cmdline").read_bytes().split(b"\0") if a):
            return True
    except OSError:
        pass
    try:
        if f"VIRTUAL_ENV={prefix}".encode() in (proc / "environ").read_bytes().split(b"\0"):
            return True
    except OSError:
        pass
    try:
        for fd in (proc / "fd").iterdir():
            try:
                if os.readlink(fd).startswith(prefix + os.sep):
                    return True
            except OSError:
                continue
    except OSError:
        pass
    return False


def live_pids_in(venv: Path) -> list[int] | None:
    """PIDs that run from `venv` (see _runs_from; best effort). None where /proc is absent."""
    proc = Path("/proc")
    if not proc.is_dir():
        return None
    prefix = str(venv.resolve())
    return sorted(int(d.name) for d in proc.iterdir()
                  if d.name.isdigit() and int(d.name) != os.getpid() and _runs_from(d, prefix))


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def bind(checkout: Path, venv: Path, *, adopt: bool = False, rebind: bool = False, dry_run: bool = False,
         binding_dir: Path | None = None, pointer_dir: Path | None = None) -> tuple[int, list[str]]:
    """Verify that `venv` imports this checkout's jomission, then write its binding and the checkout's pointer.
    Installs nothing. Returns (exit code, messages): 0 bound or unchanged, 2 refused."""
    checkout = checkout.resolve()
    venv = venv.resolve()
    py = venv / "bin" / "python"
    if not py.exists():
        py = venv / "Scripts" / "python.exe"
    if not py.exists():
        return 2, [f"no interpreter under {venv}"]
    try:
        probed = probe(py)
    except RuntimeError as e:
        return 2, [str(e)]
    jf = probed["jomission_file"]
    own = checkout / "jomission" / "__init__.py"
    if jf is None or Path(jf) != own:
        return 2, [f"jomission imports from {jf}, not {own}: this venv is not bound to this checkout"]
    missing = [n for n in PACKAGES if not probed["versions"].get(n)]
    if missing or not probed["jaxfne_sha256"]:
        return 2, [f"missing {', '.join(missing) or 'jaxfne sources'}; this tool installs nothing"]
    binding_dir = binding_dir or venv
    pointer_dir = pointer_dir or checkout
    try:
        existing = read_binding(binding_dir)
    except ValueError as e:
        return 2, [f"{binding_dir / BINDING} does not parse: {e}"]
    bound = existing["checkout"] if existing else None
    other_exists = bool(bound) and bound != str(checkout) and Path(bound).exists()
    live = live_pids_in(venv) if bound not in (None, str(checkout)) else []
    ok, why = rebind_decision(bound, checkout, rebind=rebind, other_exists=other_exists, live_pids=live)
    if not ok:
        return 2, [why]
    msgs = [why]
    rec = record(checkout, probed, adopted=existing["adopted"] if existing else adopt,
                 created=existing["created"] if existing else now())
    pointer = {"schema": POINTER_SCHEMA, "venv": str(venv), "python": str(venv / "bin" / "python")}
    for path, text in ((binding_dir / BINDING, dumps(rec)), (pointer_dir / POINTER, dumps(pointer))):
        same = path.is_file() and path.read_text(encoding="utf-8") == text
        if same:
            msgs.append(f"{path}: unchanged")
            continue
        msgs.append(f"{path}: {'would write' if dry_run else 'written'}")
        if not dry_run:
            write_atomic(path, text)
    return 0, msgs
