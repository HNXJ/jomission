"""Compare the phase-C table in docs/PROJECT_HANDOFF.md (HEAD) with the archived JSON.

Read-only. Prints one line per row and a final CHECKED line. Exit 1 on any mismatch
or if the examined set is empty.
"""
import hashlib
import json
import re
import subprocess
import sys

REPO = "/home/hamm/workspace/dev/jomission-lansa"
SRC = "/mnt/e/archive/unsaved_2026-10-26/E_jomission/untracked/results/phase_c_recurrent_gain_sweep_results.json"

# (json key, decimals) in table column order after g_R
COLS = [
    ("R_E_percent", 2),
    ("R_I_percent", 2),
    ("pop_rate", 2),
    ("rate_E", 2),
    ("rate_PV", 2),
    ("rate_SST", 2),
    ("rate_VIP", 2),
    ("cv_isi", 4),
    ("fano_median", 2),
    ("rho_late", 4),
    ("unitary_epsp_mV", 4),
    ("unitary_ipsp_mV", 4),
]


def main():
    with open(SRC, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    with open(SRC, encoding="utf-8") as fh:
        data = json.load(fh)
    doc = subprocess.run(
        ["git", "-C", REPO, "show", "HEAD:docs/PROJECT_HANDOFF.md"],
        capture_output=True, text=True, check=True,
    ).stdout
    rows = [ln for ln in doc.splitlines() if re.match(r"^\| \*\*\$\d", ln)]
    print(f"source sha256={sha}")
    print(f"json keys={len(data)} table rows={len(rows)}")
    n_cells = 0
    mismatches = []
    seen = set()
    for ln in rows:
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) != 14:
            mismatches.append(f"row has {len(cells)} cells: {ln[:60]}")
            continue
        gr = re.findall(r"\d+(?:\.\d+)?", cells[0])[0]
        entry = data.get(gr)
        if entry is None:
            mismatches.append(f"g_R {gr} not in JSON")
            continue
        seen.add(gr)
        for i, (key, dec) in enumerate(COLS):
            cell = cells[1 + i]
            nums = re.findall(r"[+-]?\d+(?:\.\d+)?", cell)
            if len(nums) != 1:
                mismatches.append(f"g_R {gr} col {key}: cell has {len(nums)} numbers: {cell}")
                continue
            got = nums[0].lstrip("+")
            want = f"{float(entry[key]):.{dec}f}"
            n_cells += 1
            if got != want:
                mismatches.append(f"g_R {gr} {key}: table {got} vs JSON {want} (raw {entry[key]})")
    if seen != set(data):
        mismatches.append(f"table g_R {sorted(seen)} != JSON keys {sorted(data)}")
    print(f"CHECKED cells={n_cells} rows={len(rows)} mismatches={len(mismatches)}")
    for m in mismatches:
        print("MISMATCH", m)
    if n_cells == 0 or len(rows) != 6:
        print("EMPTY OR UNEXPECTED EXAMINED SET")
        return 1
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
