"""Localise where the original (dirty-tree, cowork copy) and the clean rerun first differ, seeds 4-6.

Usage: localise_orig_vs_rerun.py ORIG_DIR RERUN_DIR
ORIG_DIR holds the original <TAG>.npz, <TAG>_motif.json, <TAG>_similarity.json. RERUN_DIR holds the same from the
clean rerun. Read-only. Prints: per seed, per array, the first differing time (s) and per-block counts of differing
rows; spike totals per block; the largest leaf differences in the motif and similarity JSON.
"""
import json
import sys
from pathlib import Path

import numpy as np

TAG = "t1_confirm_kd1p41_sst15_sstd21_n4000_s{s}_T12"
DT_S = 1e-4


def leaves(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from leaves(v, f"{prefix}.{k}" if prefix else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{prefix}[{i}]")
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield prefix, float(obj)


def json_diff(a_path, b_path, top=8):
    a = json.loads(a_path.read_text(encoding="utf-8"))
    b = json.loads(b_path.read_text(encoding="utf-8"))
    la, lb = dict(leaves(a)), dict(leaves(b))
    common = sorted(set(la) & set(lb))
    only_a, only_b = len(set(la) - set(lb)), len(set(lb) - set(la))
    diffs = sorted(((abs(la[k] - lb[k]), k, la[k], lb[k]) for k in common), reverse=True)
    n_diff = sum(1 for d, *_ in diffs if d > 0)
    print(f"  json {a_path.name}: numeric leaves common={len(common)} differing={n_diff} only_orig={only_a} only_rerun={only_b}")
    for d, k, va, vb in diffs[:top]:
        if d > 0:
            print(f"    {k}: orig={va:.6g} rerun={vb:.6g} |diff|={d:.3g}")


def npz_diff(oz, rz):
    print(f"  block_keys equal={np.array_equal(oz['block_keys'], rz['block_keys'])} keys={list(oz['block_keys'])}")
    co, cr = oz["counts"].astype(np.int64), rz["counts"].astype(np.int64)
    print(f"  counts shape orig={co.shape} rerun={cr.shape}")
    neq = co != cr
    rows = np.flatnonzero(neq.any(axis=1))
    if rows.size:
        print(f"  counts first differing time={rows[0] * DT_S:.4f} s (row {rows[0]}); differing rows={rows.size} of {co.shape[0]}")
    else:
        print("  counts identical")
    for j, key in enumerate(oz["block_keys"]):
        tot_o, tot_r = int(co[:, j].sum()), int(cr[:, j].sum())
        r = np.flatnonzero(neq[:, j])
        first = f"{r[0] * DT_S:.4f} s" if r.size else "none"
        print(f"    block {key}: spikes orig={tot_o} rerun={tot_r} first_diff={first} differing_rows={r.size}")
    for key in ("lfp_pA", "g_nS"):
        xo, xr = oz[key].astype(np.float64), rz[key].astype(np.float64)
        d = np.abs(xo - xr)
        rows = np.flatnonzero((d > 0).reshape(d.shape[0], -1).any(axis=1))
        first = f"{rows[0] * DT_S:.4f} s" if rows.size else "none"
        print(f"  {key}: first_diff={first} max_abs_diff={d.max():.6g} max_abs_orig={np.abs(xo).max():.6g}")


def main(orig_dir, rerun_dir):
    od, rd = Path(orig_dir), Path(rerun_dir)
    for s in (4, 5, 6):
        tag = TAG.format(s=s)
        print(f"== seed {s}")
        oz, rz = np.load(od / f"{tag}.npz"), np.load(rd / f"{tag}.npz")
        npz_diff(oz, rz)
        json_diff(od / f"{tag}_motif.json", rd / f"{tag}_motif.json")
        json_diff(od / f"{tag}_similarity.json", rd / f"{tag}_similarity.json")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: localise_orig_vs_rerun.py ORIG_DIR RERUN_DIR")
    main(sys.argv[1], sys.argv[2])
