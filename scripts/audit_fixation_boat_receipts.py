#!/usr/bin/env python3
"""Read-only integrity and provenance audit of Plasticity Boat receipts (no simulations, no seed 2026)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PB_DIR = ROOT / "_temp_plasticity_boat" / "artifacts" / "programme" / "design" / "plans" / "plasticity_boat"
OUT_JSON = ROOT / "results" / "fixation_boat" / "receipt_integrity_audit.json"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_audit() -> dict:
    files_to_hash = {
        "criteria_v1_frozen.md": PB_DIR / "criteria_v1_frozen.md",
        "criteria_v2.md": PB_DIR / "criteria_v2.md",
        "dev100_model.py": PB_DIR / "code" / "dev100_model.py",
        "dev100_closed_loop.py": PB_DIR / "code" / "dev100_closed_loop.py",
        "dev100_v2.py": PB_DIR / "code" / "dev100_v2.py",
    }
    live_sha256 = {k: _sha256(p) for k, p in files_to_hash.items()}

    p1_n1 = json.loads((PB_DIR / "receipts" / "dev100" / "P1_N1_summary.json").read_text(encoding="utf-8"))
    r1_r4 = json.loads((PB_DIR / "receipts" / "dev100" / "R1_R4_resting_responsiveness.json").read_text(encoding="utf-8"))
    v0_reg = json.loads((PB_DIR / "receipts" / "dev100_v2" / "regression" / "V0_regression.json").read_text(encoding="utf-8"))
    v0_log = (PB_DIR / "receipts" / "dev100_v2" / "regression" / "V0_source_0.5.9.log").read_text(encoding="utf-8")

    resting_files = sorted((PB_DIR / "receipts" / "dev100_v2" / "resting").glob("*.json"))
    git_heads: dict[str, int] = {}
    r2_pass_count = 0
    r4_pass_count = 0
    for rp in resting_files:
        d = json.loads(rp.read_text(encoding="utf-8"))
        gh = str(d.get("git_head", "MISSING"))
        git_heads[gh] = git_heads.get(gh, 0) + 1
        if d.get("R2_pass"):
            r2_pass_count += 1
        if d.get("R4_pass"):
            r4_pass_count += 1

    # Bitwise check of start_00 between v1 and v2
    s0_v1 = json.loads((PB_DIR / "receipts" / "dev100" / "P1_pos_vel" / "start_00.json").read_text(encoding="utf-8"))
    s0_v2 = json.loads((PB_DIR / "receipts" / "dev100_v2" / "regression" / "V0_start00_sum_k5.json").read_text(encoding="utf-8"))
    v0_bitwise_equal = (s0_v1["errors"] == s0_v2["errors"]) and (s0_v1["positions"] == s0_v2["positions"])

    doc = {
        "schema": "jomission.fixation_boat_receipt_audit.v1",
        "zero_new_simulations": True,
        "held_out_seed_2026_touched": False,
        "live_sha256": live_sha256,
        "dev100_v1_checks": {
            "P1_pass_count": int(p1_n1["P1"]["n_pass"]),
            "N1_pass_count": int(p1_n1["N1"]["n_pass"]),
            "T05_pass_count": int(p1_n1["T05"]["n_pass"]),
            "R1_pass": bool(r1_r4["gates"]["R1"]["pass"]),
            "R2_pass": bool(r1_r4["gates"]["R2"]["pass"]),
            "R3_pass": bool(r1_r4["gates"]["R3"]["pass"]),
            "R4_pass": bool(r1_r4["gates"]["R4"]["pass"]),
            "R2_E_mean_hz": float(r1_r4["gates"]["R2"]["E_rate_Hz"]),
            "R4_max_hz": float(r1_r4["gates"]["R4"]["max_neuron_rate_R2_R3_Hz"]),
        },
        "dev100_v2_resting_audit": {
            "n_files": len(resting_files),
            "git_head_counts": git_heads,
            "r2_pass_count": r2_pass_count,
            "r4_pass_count": r4_pass_count,
        },
        "v0_regression": {
            "v0_exact_reported": bool(v0_reg.get("exact", False)),
            "start00_bitwise_equal_v1_vs_v2": bool(v0_bitwise_equal),
            "v0_log_records_jaxfne_sha": ("jaxfne_git_sha" in v0_log),
        },
        "provenance_defects_flagged": {
            "mixed_resting_git_heads": len(git_heads) > 1,
            "v0_log_missing_engine_sha": ("jaxfne_git_sha" not in v0_log),
            "dev100_closed_loop_sha_drifted_from_v1_receipt": live_sha256["dev100_closed_loop.py"] != p1_n1["provenance"]["code_sha256"],
            "ex28_10neuron_raw_receipts_absent_from_repo": not (PB_DIR / "receipts" / "10neuron").exists(),
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(doc, indent=1), encoding="utf-8")
    print(json.dumps({"written": str(OUT_JSON), "n_resting": len(resting_files), "v0_bitwise_equal": v0_bitwise_equal}, indent=1))
    return doc


if __name__ == "__main__":
    run_audit()
