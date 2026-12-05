"""Bind a virtualenv to this jomission checkout. Writes two JSON files and installs nothing.

    python scripts/bootstrap_env.py --venv <path> [--adopt] [--rebind] [--dry-run]

--venv     the environment to bind (required; there is no default environment)
--adopt    record that the environment was not created by this tool
--rebind   allow taking over a binding that names another checkout which still exists (a live process
           running from the venv always blocks it)
--dry-run  print what would be written and write nothing

Writes <venv>/jomission_binding.json and <checkout>/.jomission_env.json (gitignored). Idempotent: a second run
over the same state writes identical bytes. Standard library only: jomission/__init__ imports jax, so the module
is loaded by file path.
Exit: 0 bound or unchanged, 2 refused (the reason is printed).
"""

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_envbind():
    spec = importlib.util.spec_from_file_location("envbind", ROOT / "jomission" / "harness" / "envbind.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--venv", required=True, type=Path)
    ap.add_argument("--adopt", action="store_true")
    ap.add_argument("--rebind", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    rc, msgs = load_envbind().bind(ROOT, a.venv, adopt=a.adopt, rebind=a.rebind, dry_run=a.dry_run)
    print("\n".join(msgs))
    return rc


if __name__ == "__main__":
    sys.exit(main())
