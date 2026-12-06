"""Bind a virtualenv to this jomission checkout. Writes two JSON files and installs nothing.

    python scripts/bind_env.py --venv <path> [--adopt] [--rebind] [--accept-drift] [--dry-run]
    python scripts/bind_env.py --reference-from <wheel>

--venv          the environment to bind (one of --venv or --reference-from is required; no default environment)
--adopt         record that the environment was not created by this tool (kept once recorded)
--rebind        take over a binding that names another checkout (a live process running from the venv always
                blocks it)
--accept-drift  rewrite this checkout's binding when the running environment differs from it; old -> new is printed
--dry-run       print what would be written and write nothing
--reference-from <wheel>  print the jaxfne reference manifest for a jaxfne wheel (read with zipfile, nothing installed)
                to stdout and write nothing; the other flags are ignored

Writes <venv>/jomission_binding.json and this checkout's pointer <checkout>/.jomission_env.json (gitignored; one
entry per host, keyed by hostname). Idempotent: a second run over the same state writes identical bytes. Standard
library only: jomission/__init__ imports jax, so the module is loaded by file path.
Exit: 0 bound or unchanged, 2 refused (the reason is printed).
"""

import argparse
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_envbind():
    spec = importlib.util.spec_from_file_location("envbind", ROOT / "jomission" / "harness" / "envbind.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    which = ap.add_mutually_exclusive_group(required=True)
    which.add_argument("--venv", type=Path)
    which.add_argument("--reference-from", type=Path, metavar="WHEEL")
    ap.add_argument("--adopt", action="store_true")
    ap.add_argument("--rebind", action="store_true")
    ap.add_argument("--accept-drift", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    envbind = load_envbind()
    if a.reference_from:
        try:
            print(json.dumps(envbind.wheel_reference(a.reference_from), indent=1))
        except (OSError, ValueError, zipfile.BadZipFile) as e:
            print(f"{a.reference_from}: {e}", file=sys.stderr)
            return 2
        return 0
    rc, msgs = envbind.bind(ROOT, a.venv, adopt=a.adopt, rebind=a.rebind, accept_drift=a.accept_drift,
                            dry_run=a.dry_run)
    print("\n".join(msgs))
    return rc


if __name__ == "__main__":
    sys.exit(main())
