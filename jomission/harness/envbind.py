"""Bind a virtualenv to one jomission checkout. Stdlib only: loaded by file path, not through the package.

A binding is `<venv>/jomission_binding.json`: the checkout (realpath), the Python version, the versions of the
execution packages, a digest of the installed jaxfne sources, and a fingerprint over the versions. A pointer,
`<checkout>/.jomission_env.json` (gitignored), names the venv for each host, keyed by hostname. `project_check.py`
compares the running environment with its binding and with the jaxfne reference digest (REFERENCE).
`scripts/bind_env.py` writes the binding and the pointer and installs nothing; `--reference-from` prints the reference
manifest for a jaxfne wheel.
"""

from __future__ import annotations

import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import zipfile
from collections.abc import Mapping
from pathlib import Path


def resolve_compat_env(
    new_name: str,
    old_name: str,
    *,
    default: str | None = None,
    is_path: bool = False,
    environ: Mapping[str, str] | None = None,
) -> tuple[str | None, str | None]:
    """Resolve a renamed env var with legacy fallback, failing explicitly on conflict."""
    env = os.environ if environ is None else environ
    new_val = (env.get(new_name) or "").strip() or None
    old_val = (env.get(old_name) or "").strip() or None
    if new_val is not None and old_val is not None:
        disagree = (
            Path(new_val).resolve() != Path(old_val).resolve()
            if is_path
            else new_val != old_val
        )
        if disagree:
            raise ValueError(f"conflicting {new_name}={new_val!r} and {old_name}={old_val!r}")
        return new_val, new_name
    if new_val is not None:
        return new_val, new_name
    if old_val is not None:
        return old_val, old_name
    return default, None

PACKAGES = ("jax", "jaxlib", "numpy", "scipy", "jaxfne")
SCHEMA = "jomission-venv-binding/1"
POINTER_SCHEMA = "jomission-env-pointer/2"
LEGACY_POINTER_SCHEMA = "jomission-env-pointer/1"
BINDING = "jomission_binding.json"
POINTER = ".jomission_env.json"
REFERENCE = "manifests/harness/jaxfne_reference.json"
REQUIRED = ("schema", "checkout", "python", "versions", "jaxfne_sha256", "fingerprint", "adopted", "created")
REFERENCE_SCHEMA = "jomission-jaxfne-reference/1"
REFERENCE_ALGORITHM = ("jomission/harness/envbind.py PROBE: sha256 over the jaxfne/**/*.py members "
                       "sorted by posix relpath (string order), one line each: posix relpath, NUL, sha256 of the file "
                       "bytes, LF")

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
    files = sorted((p.relative_to(root).as_posix(), p) for p in root.rglob("*.py"))
    for rel, p in files:
        h.update(f"{rel}\0{hashlib.sha256(p.read_bytes()).hexdigest()}\n".encode())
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


def interpreter(venv: Path) -> Path | None:
    """The venv's interpreter: bin/python, or Scripts/python.exe on Windows. None when neither exists."""
    for rel in ("bin/python", "Scripts/python.exe"):
        if (venv / rel).exists():
            return venv / rel
    return None


def install_commands(venv: Path, checkout: Path) -> list[str]:
    """The command that installs this checkout into `venv`, run with the venv's interpreter. The tool installs nothing;
    venv creation is named only by bind()'s no-interpreter refusal."""
    py = interpreter(venv) or venv / "bin" / "python"
    return [f'cd {checkout} && {py} -m pip install -e ".[dev]"']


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


def read_hosts(path: Path) -> tuple[dict, str | None]:
    """The pointer's host entries, and a note when a legacy flat pointer is replaced. Raises ValueError when the
    file does not parse."""
    if not path.is_file():
        return {}, None
    doc = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(doc, dict) and doc.get("schema") == POINTER_SCHEMA and isinstance(doc.get("hosts"), dict):
        return dict(doc["hosts"]), None
    if isinstance(doc, dict) and doc.get("schema") == LEGACY_POINTER_SCHEMA and "venv" in doc:
        return {}, f"{path}: legacy flat pointer (venv {doc['venv']}, no host) replaced by this host's entry"
    raise ValueError(f"not a pointer: needs schema {POINTER_SCHEMA} with hosts")


def pointer_text(hosts: dict, host: str, venv: Path, py: Path) -> str:
    """The pointer with this host's entry replaced; other hosts' entries are kept as they are."""
    return dumps({"schema": POINTER_SCHEMA, "hosts": {**hosts, host: {"venv": str(venv), "python": str(py)}}})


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


def field_changes(old: dict, new: dict) -> list[tuple[str, object, object]]:
    """(field, old, new) for every recorded field whose content differs. adopted and created are not compared."""
    out = []
    for key in ("schema", "checkout", "python", "jaxfne_sha256", "fingerprint"):
        if old.get(key) != new.get(key):
            out.append((key, old.get(key), new.get(key)))
    for n in PACKAGES:
        a, b = old["versions"].get(n), new["versions"].get(n)
        if a != b:
            out.append((f"versions.{n}", a, b))
    return out


def micro_only(bound_py: str, current_py: str) -> bool:
    """True when the Python differs only in its micro release (3.14.4 to 3.14.5): warn, not FAIL."""
    return bound_py != current_py and bound_py.split(".")[:2] == current_py.split(".")[:2]


def reference_row(checkout: Path, current: dict) -> tuple[str, str, str]:
    """The running jaxfne sources against the reference digest for the version manifests/current_state.json names.
    ok when they agree. A mismatch or a missing reference is a warning, not a failure. A pinned version with no
    reference digest is a repository-state defect that tier 0 owns; this row stays warn because it reports host
    state."""
    try:
        want = json.loads((checkout / "manifests" / "current_state.json").read_text(encoding="utf-8"))["jaxfne_version"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        return ("jaxfne reference", "warn", f"cannot read the named jaxfne version from manifests/current_state.json: {e}")
    try:
        ref = json.loads((checkout / REFERENCE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        ref = None
    if not isinstance(ref, dict) or ref.get("jaxfne_version") != want:
        return ("jaxfne reference", "warn",
                f"no reference digest for jaxfne {want} in {REFERENCE}; the installed sources are unverified; "
                "make it with: python scripts/bind_env.py --reference-from <wheel>")
    running, expected = current.get("jaxfne_sha256"), ref.get("digest")
    if not running:
        return ("jaxfne reference", "warn",
                "jaxfne sources unreadable in the running environment (jaxfne did not import); not compared with "
                f"the reference {str(expected)[:12]} in {REFERENCE}")
    if running != expected:
        return ("jaxfne reference", "warn",
                f"running jaxfne sources {str(running)[:12]} differ from the reference {str(expected)[:12]} in "
                f"{REFERENCE} (an edited tree, another build, or another version)")
    return ("jaxfne reference", "ok", f"running sources match {running[:12]} (jaxfne {want})")


def wheel_reference(wheel: Path) -> dict:
    """The reference manifest for a jaxfne wheel: the PROBE digest over its jaxfne/**/*.py members, read with zipfile.
    Nothing is installed or imported. Raises ValueError when the wheel has no such members or no Version."""
    prefix = "jaxfne/"
    with zipfile.ZipFile(wheel) as z:
        names = z.namelist()
        files = sorted((n[len(prefix):], n) for n in names if n.startswith(prefix) and n.endswith(".py"))
        meta = [n for n in names if n.startswith("jaxfne-") and n.endswith(".dist-info/METADATA")]
        text = z.read(meta[0]).decode("utf-8") if len(meta) == 1 else ""
        h = hashlib.sha256()
        for rel, name in files:
            h.update(f"{rel}\0{hashlib.sha256(z.read(name)).hexdigest()}\n".encode())
    versions = [line[len("Version: "):].strip() for line in text.splitlines() if line.startswith("Version: ")]
    version = versions[0] if versions else None
    if not files or version is None:
        raise ValueError(f"{wheel}: needs jaxfne/**/*.py members and a Version in its METADATA")
    return {"schema": REFERENCE_SCHEMA, "jaxfne_version": version,
            "source": f"{wheel.name}, read with zipfile (never installed or imported)",
            "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(), "py_files": len(files),
            "digest": h.hexdigest(), "digest_algorithm": REFERENCE_ALGORITHM,
            "computed": time.strftime("%Y-%m-%d", time.gmtime())}


def binding_rows(checkout: Path, prefix: Path, current: dict,
                 env_checkout: str | None) -> list[tuple[str, str, str]]:
    """(check, status, detail) rows for the environment that runs project_check. status: ok, FAIL or warn."""
    return _binding_rows(checkout, prefix, current, env_checkout) + [reference_row(checkout, current)]


def _binding_rows(checkout: Path, prefix: Path, current: dict,
                  env_checkout: str | None) -> list[tuple[str, str, str]]:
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
                        f"{prefix} has no binding; bind it: python scripts/bind_env.py --venv {prefix} --adopt")]
    diffs = []
    if bound["schema"] != SCHEMA:
        diffs.append(f"schema {bound['schema']} is not {SCHEMA}")
    if bound["checkout"] != str(checkout.resolve()):
        diffs.append(f"bound to {bound['checkout']}, this checkout is {checkout.resolve()}")
    expected = checkout.resolve() / "jomission" / "__init__.py"
    if current.get("jomission_file") != str(expected):
        diffs.append(f"running jomission imports from {current.get('jomission_file')}, not {expected}")
        diffs += install_commands(prefix, checkout)
    warns = []
    micro = micro_only(bound["python"], current["python"])
    diffs += [d for d in differences(bound, current) if not (micro and d.startswith("python "))]
    if micro:
        warns.append(f"python {bound['python']} bound, {current['python']} running: micro release, warn only")
    if diffs:
        return rows + [("venv binding", "FAIL", "; ".join(diffs))]
    detail = f"bound to this checkout; fingerprint {bound['fingerprint'][:12]}" + "".join(f"; {w}" for w in warns)
    return rows + [("venv binding", "warn" if warns else "ok", detail)]


def write_decision(bound_checkout: str, checkout: Path, *, changed: bool, rebind: bool, accept_drift: bool,
                   live_pids: list[int] | None, manual: str = "") -> tuple[bool, str]:
    """Whether an existing binding may be rewritten. An unchanged binding is never refused here. Another checkout
    needs --rebind; this checkout with differences needs --accept-drift. Either needs a venv with no live process;
    live_pids None means the platform cannot list them, and `manual` says how to proceed by hand."""
    if not changed:
        return True, "unchanged content"
    me = str(checkout.resolve())
    if bound_checkout != me and not rebind:
        return False, f"bound to {bound_checkout}, not this checkout; pass --rebind to take it over"
    if bound_checkout == me and not accept_drift:
        return False, "this checkout's binding differs from the running environment; pass --accept-drift to rewrite it"
    if live_pids is None:
        return False, f"UNKNOWN: this platform cannot list running processes; refusing to rewrite the binding; {manual}"
    if live_pids:
        return False, f"refusing: live processes run from this venv: {live_pids}"
    return True, "rewrite"


def _evidence(proc: Path, prefix: str) -> set[str]:
    """Why a process counts as running from `prefix`: an argv path, VIRTUAL_ENV, an open file, or a mapped file.
    Best effort; unreadable entries (other users) count as no evidence."""
    found = set()
    try:
        if any(a.decode("utf-8", "replace").startswith(prefix + os.sep)
               for a in (proc / "cmdline").read_bytes().split(b"\0") if a):
            found.add("argv")
    except OSError:
        pass
    try:
        if f"VIRTUAL_ENV={prefix}".encode() in (proc / "environ").read_bytes().split(b"\0"):
            found.add("VIRTUAL_ENV")
    except OSError:
        pass
    try:
        for fd in (proc / "fd").iterdir():
            try:
                if os.readlink(fd).startswith(prefix + os.sep):
                    found.add("open file")
                    break
            except OSError:
                continue
    except OSError:
        pass
    try:
        for line in (proc / "maps").read_text(encoding="utf-8", errors="replace").splitlines():
            parts = line.split(None, 5)
            if len(parts) == 6 and parts[5].startswith(prefix + os.sep):
                found.add("mapped file")
                break
    except OSError:
        pass
    return found


def live_pids_in(venv: Path) -> list[int] | None:
    """PIDs that run from `venv` (see _evidence; best effort). None where /proc is absent."""
    proc = Path("/proc")
    if not proc.is_dir():
        return None
    prefix = str(venv.resolve())
    return sorted(int(d.name) for d in proc.iterdir()
                  if d.name.isdigit() and int(d.name) != os.getpid() and _evidence(d, prefix))


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def bind(checkout: Path, venv: Path, *, adopt: bool = False, rebind: bool = False, accept_drift: bool = False,
         dry_run: bool = False, binding_dir: Path | None = None, pointer_dir: Path | None = None,
         host: str | None = None) -> tuple[int, list[str]]:
    """Verify that `venv` imports this checkout's jomission, then write its binding and this host's pointer entry.
    Installs nothing. Returns (exit code, messages): 0 bound or unchanged, 2 refused. A write that changes the content
    of an existing binding is refused unless its flag is given and no process runs from the venv; an unchanged
    binding is a no-op. Two atomic writes, binding then pointer: a failure between them leaves no pointer entry, and
    a rerun writes it."""
    checkout = checkout.resolve()
    venv = venv.resolve()
    py = interpreter(venv)
    if py is None:
        return 2, [f"no interpreter under {venv}", f"{sys.executable} -m venv {venv}"]
    try:
        probed = probe(py)
    except RuntimeError as e:
        return 2, [str(e)]
    jf = probed["jomission_file"]
    own = checkout / "jomission" / "__init__.py"
    if jf is None or Path(jf) != own:
        return 2, [f"jomission imports from {jf}, not {own}: this venv is not bound to this checkout",
                   *install_commands(venv, checkout)]
    missing = [n for n in PACKAGES if not probed["versions"].get(n)]
    if missing or not probed["jaxfne_sha256"]:
        return 2, [f"missing {', '.join(missing) or 'jaxfne sources'}; this tool installs nothing"]
    binding_dir = binding_dir or venv
    pointer_dir = pointer_dir or checkout
    manual = f"confirm no run uses {venv}, delete {binding_dir / BINDING}, then bind again"
    try:
        existing = read_binding(binding_dir)
    except ValueError as e:
        return 2, [f"{binding_dir / BINDING} does not parse: {e}; {manual}"]
    try:
        hosts, note = read_hosts(pointer_dir / POINTER)
    except ValueError as e:
        return 2, [f"{pointer_dir / POINTER} does not parse: {e}; delete {pointer_dir / POINTER}, then bind again"]
    rebound = existing is not None and existing["checkout"] != str(checkout)
    rec = record(checkout, probed, adopted=existing["adopted"] if existing else adopt,
                 created=existing["created"] if existing and not rebound else now())
    msgs = []
    if adopt and existing is not None and not existing["adopted"]:
        msgs.append(f"--adopt ignored: this binding records adopted false since {existing['created']}")
    changes = field_changes(existing, rec) if existing else []
    msgs += [f"{f}: {old} -> {new}" for f, old, new in changes]
    if changes:
        live = live_pids_in(venv)
        ok, why = write_decision(existing["checkout"], checkout, changed=True, rebind=rebind,
                                 accept_drift=accept_drift, live_pids=live,
                                 manual=manual)
        if not ok:
            return 2, [why, *msgs]
    if note:
        msgs.append(note)
    pointer_out = pointer_text(hosts, host or socket.gethostname(), venv, py)
    for path, text in ((binding_dir / BINDING, dumps(rec)), (pointer_dir / POINTER, pointer_out)):
        same = path.is_file() and path.read_text(encoding="utf-8") == text
        if same:
            msgs.append(f"{path}: unchanged")
            continue
        msgs.append(f"{path}: {'would write' if dry_run else 'written'}")
        if not dry_run:
            write_atomic(path, text)
    return 0, msgs
