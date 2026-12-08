#!/usr/bin/env python3
"""Extract Chen et al. (2023) quantitative anatomy summary to results/anatomy/chen2023_summary.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from jomission.anatomy.chen2023 import (
    DEFAULT_PORTAL_CSV,
    DEFAULT_SOURCE_DIR,
    build_chen2023_summary,
)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "results/anatomy/chen2023_summary.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract Chen et al. (2023) macaque cortical anatomy summary.")
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--portal-csv", type=Path, default=DEFAULT_PORTAL_CSV)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    summary = build_chen2023_summary(args.source_dir, args.portal_csv)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tax = summary["taxonomy_reconciliation"]
    xc = summary["monkey_f001_vs_mmc5_crosscheck"]
    print(
        f"CHEN2023_EXTRACT_PASS: regions={tax['n_regions']} mmc5_types={tax['mmc5_observed_types']}/{tax['mmc2_total_types']} "
        f"crosscheck_r={xc['pearson_r']:.4f} rho={xc['spearman_rho']:.4f} out={args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
