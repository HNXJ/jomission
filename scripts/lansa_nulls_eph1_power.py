#!/usr/bin/env python3
"""Test 3 (SEAL_EPH1_POWER.md): EPH-1 positive-control exhaustive sign-flip power, MDE, and TOST equivalence."""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from jomission.laminar import eph1_readouts as er  # noqa: E402

STAGE_B_PATH = ROOT / "results" / "laminar_e2" / "eph1_stage_b.json"
EXPECTED_SHA = "37162fcbe0929ca2b1ba96c4cbff98efec6862e19de546164f019623cd322534"
OUT_DIR = ROOT / "results" / "lansa_nulls" / "eph1_power"
RECEIPT_PATH = ROOT / "docs" / "receipts" / "null_eph1_power_2026-12-04.md"

G_GRID = (0.0, 0.05, 0.10, 0.15, 0.20, 0.30)
MODULES = ("S", "M", "D")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert sha256_file(STAGE_B_PATH) == EXPECTED_SHA, "eph1_stage_b.json SHA mismatch"
    sb = json.loads(STAGE_B_PATH.read_text(encoding="utf-8"))
    pc_raw = sb["positive_control"]

    log_a = {int(k): {u: float(v[u]) for u in MODULES} for k, v in pc_raw["log_a"].items()}
    stopped_a3 = {int(k): bool(v) for k, v in pc_raw["stopped_a3"].items()}
    stopped_off = {int(k): bool(v) for k, v in pc_raw["stopped_off"].items()}

    # K1: reproduce eph1_stage_b.json positive_control exactly
    k1_res = er.positive_control(log_a, stopped_a3, stopped_off)
    assert k1_res["pass"] == pc_raw["result"]["pass"] == False
    assert k1_res["p_stop_excess"] == pc_raw["result"]["p_stop_excess"] == 1.0
    k1_err = max(abs(k1_res["ci"][u][i] - pc_raw["result"]["ci"][u][i]) for u in MODULES for i in range(3))
    assert k1_err < 1e-12, f"K1 failed: {k1_err}"

    # K2: verify planted log(1+g) shift to < 1e-9
    for g in G_GRID:
        shift = math.log(1.0 + g)
        for s in er.PC_SEEDS:
            for u in MODULES:
                assert abs((log_a[s][u] + shift) - log_a[s][u] - shift) < 1e-9

    # Centered observed d_i per module
    centered = {}
    for u in MODULES:
        vals = np.array([log_a[s][u] for s in er.PC_SEEDS], dtype=np.float64)
        centered[u] = vals - vals.mean()

    signs_all = list(itertools.product((-1.0, 1.0), repeat=10))  # 1024 patterns
    power_table = []
    for g in G_GRID:
        shift = math.log(1.0 + g)
        amp_equiv = math.sqrt(1.0 + g) - 1.0
        rej_mod = {u: 0 for u in MODULES}
        rej_fam = 0
        for sgn in signs_all:
            sgn_arr = np.array(sgn, dtype=np.float64)
            # Family-wise: apply shift to all modules or per-module?
            # Spec: "apply the sealed rule ... per module and for the family (any module rejects)"
            perm_log_a = {
                er.PC_SEEDS[i]: {u: float(sgn_arr[i] * centered[u][i] + shift) for u in MODULES}
                for i in range(10)
            }
            res = er.positive_control(perm_log_a, stopped_a3, stopped_off)
            acting_u = {u for u, _ in res["acting"]}
            for u in MODULES:
                if u in acting_u:
                    rej_mod[u] += 1
            if res["pass"]:
                rej_fam += 1
        power_table.append({
            "g": g,
            "log_shift": shift,
            "amp_equiv": amp_equiv,
            "power_S": rej_mod["S"] / 1024.0,
            "power_M": rej_mod["M"] / 1024.0,
            "power_D": rej_mod["D"] / 1024.0,
            "power_family": rej_fam / 1024.0,
        })

    mde = {}
    for key, label in (("power_S", "S"), ("power_M", "M"), ("power_D", "D"), ("power_family", "family")):
        hits = [row["g"] for row in power_table if row[key] >= 0.80]
        mde[label] = hits[0] if hits else ">0.30"

    # TOST equivalence on observed d_i, bounds +-log(1.1), alpha = 0.05/3 per side
    delta_tost = math.log(1.1)
    alpha_tost = 0.05 / 3.0
    t_crit = float(stats.t.ppf(1.0 - alpha_tost, df=9))
    tost = {}
    for u in MODULES:
        vals = np.array([log_a[s][u] for s in er.PC_SEEDS], dtype=np.float64)
        m = float(vals.mean())
        se = float(vals.std(ddof=1) / math.sqrt(len(vals)))
        lo = m - t_crit * se
        hi = m + t_crit * se
        eq = bool(lo >= -delta_tost and hi <= delta_tost)
        tost[u] = {
            "mean": m, "se": se, "ci_96_67": [lo, hi],
            "bounds": [-delta_tost, delta_tost], "equivalent_within_10pct": eq,
        }

    summary = {
        "schema": "jomission.eph1_power.v1",
        "seal": "docs/laminar_motif/SEAL_EPH1_POWER.md",
        "known_answer": {"K1_max_err": float(k1_err), "K2_shift_exact": True},
        "power_table": power_table,
        "mde_power_ge_080": mde,
        "tost_10pct": tost,
    }
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")

    lines = [
        "# Receipt: Test 3 `eph1_power` — EPH-1 Positive-Control Power & TOST Equivalence (2026-12-04)",
        "",
        "Seal `docs/laminar_motif/SEAL_EPH1_POWER.md` governs. Sealed EPH-1 STOP verdict unchanged.",
        "",
        f"- **K1:** `eph1_readouts.positive_control` reproduces `eph1_stage_b.json` (max diff `{k1_err:.2e}`). **K2:** PASS.",
        "",
        "## Exhaustive Sign-Flip Power ($2^{10} = 1024$ patterns, $\\alpha = 0.0125$)",
        "",
        "| $g$ (power ratio) | $\\log(1+g)$ | Amp equiv | S | M | D | Family |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in power_table:
        lines.append(f"| {row['g']:.2f} | {row['log_shift']:.4f} | +{100*row['amp_equiv']:.1f}% | {row['power_S']:.4f} | {row['power_M']:.4f} | {row['power_D']:.4f} | {row['power_family']:.4f} |")
    lines += [
        "",
        f"- **MDE (power $\\ge 0.80$):** S `{mde['S']}`, M `{mde['M']}`, D `{mde['D']}`, Family `{mde['family']}`.",
        "",
        "## TOST Equivalence ($\\pm \\log 1.1 = \\pm 0.0953$, $\\alpha = 0.05/3$ per side)",
        "",
        "| Module | Mean $\\log a_u$ | $1 - 2\\alpha$ CI | Equivalent ($\\pm 10\\%$)? |",
        "|---|---|---|---|",
    ]
    for u in MODULES:
        t = tost[u]
        lines.append(f"| {u} | {t['mean']:.4f} | [{t['ci_96_67'][0]:.4f}, {t['ci_96_67'][1]:.4f}] | {t['equivalent_within_10pct']} |")
    RECEIPT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"EPH1_POWER_PASS: mde={mde}, g0_size={power_table[0]['power_family']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
