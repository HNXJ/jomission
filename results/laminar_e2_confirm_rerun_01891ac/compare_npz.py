"""Array-level comparison of two runs per seed (seeds 4-6), e.g. the clean rerun against its control.

Usage: compare_npz.py A_TEMPLATE B_TEMPLATE
Each template holds {s} for the seed, e.g. /x/pree_01891ac_s{s}/results/laminar_e2 .
Compares the arrays inside <TAG>.npz (counts, lfp_pA, g_nS, block_keys) for exact equality. Zip container bytes differ
between runs (timestamps), so the comparison is on array contents. Read-only; prints one line per array.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np

TAG = "t1_confirm_kd1p41_sst15_sstd21_n4000_s{s}_T12"


def main(a_tpl: str, b_tpl: str) -> None:
    for s in (4, 5, 6):
        tag = TAG.format(s=s)
        za = np.load(Path(a_tpl.format(s=s)) / f"{tag}.npz")
        zb = np.load(Path(b_tpl.format(s=s)) / f"{tag}.npz")
        for key in ("counts", "lfp_pA", "g_nS", "block_keys"):
            xa, xb = za[key], zb[key]
            same = xa.shape == xb.shape and np.array_equal(xa, xb)
            digest = hashlib.sha256(np.ascontiguousarray(xa).tobytes()).hexdigest()[:16]
            extra = ""
            if not same and xa.shape == xb.shape and xa.dtype.kind == "f":
                extra = f" max_abs_diff={float(np.max(np.abs(xa.astype(np.float64) - xb.astype(np.float64)))):.6g}"
            print(f"s{s} {key} shape={xa.shape} dtype={xa.dtype} equal={same} sha256_a={digest}{extra}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: compare_npz.py A_TEMPLATE B_TEMPLATE")
    main(sys.argv[1], sys.argv[2])
