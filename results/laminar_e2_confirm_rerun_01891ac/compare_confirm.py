"""Compare clean rerun receipts/verdicts with the original dirty-tree confirmation runs (seeds 4-6, 12 s).

Usage: compare_confirm.py ORIG_DIR NEW_DIR
Reads <TAG>.json (run receipt) and <TAG>_verdict.json (scorer verdict) for each seed. Prints one row per seed and
field; never writes into either directory. Exit 0 always; the reader decides.
"""
import json
import sys
from pathlib import Path

TAG = "t1_confirm_kd1p41_sst15_sstd21_n4000_s{s}_T12"
VERDICT_KEYS = ["pass", "r_ab", "r_gm", "r_proto", "crossing_2se", "perm_rank", "identity_r", "smooth_p95",
                "n_windows", "n_freq_used", "discard_s", "reason"]
RECEIPT_KEYS = ["layout", "seed", "T_s", "dt_ms", "edge_delivery", "git_dirty", "git_sha", "jaxfne_git_sha",
                "jaxfne_version", "jax_devices", "sizes", "modifiers", "rho", "tau_sst_e_ms", "p_local"]


def load(d: Path, tag: str):
    out = {}
    for name, suffix in (("rec", ".json"), ("ver", "_verdict.json")):
        p = d / f"{tag}{suffix}"
        out[name] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
    return out


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def main(orig_dir: str, new_dir: str) -> None:
    od, nd = Path(orig_dir), Path(new_dir)
    print("seed | field | original | new | identical")
    for s in (4, 5, 6):
        tag = TAG.format(s=s)
        o, n = load(od, tag), load(nd, tag)
        if n["ver"] is None or n["rec"] is None:
            print(f"{s} | MISSING new receipt or verdict | - | - | -")
            continue
        for k in VERDICT_KEYS:
            ov, nv = o["ver"].get(k), n["ver"].get(k)
            print(f"{s} | verdict.{k} | {ov} | {nv} | {same(ov, nv)}")
        for k in RECEIPT_KEYS:
            ov, nv = o["rec"].get(k), n["rec"].get(k)
            print(f"{s} | receipt.{k} | {ov} | {nv} | {same(ov, nv)}")
        d_ab = n["ver"]["r_ab"] - o["ver"]["r_ab"]
        d_gm = n["ver"]["r_gm"] - o["ver"]["r_gm"]
        d_pr = n["ver"]["r_proto"] - o["ver"]["r_proto"]
        print(f"{s} | delta r_ab, r_gm, r_proto (new - orig) | {d_ab:+.6f} | {d_gm:+.6f} | {d_pr:+.6f} | -")
        print(f"{s} | wall_s total | {o['rec']['wall_s']['total']:.1f} | {n['rec']['wall_s']['total']:.1f} | -")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: compare_confirm.py ORIG_DIR NEW_DIR")
    main(sys.argv[1], sys.argv[2])
