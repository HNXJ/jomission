"""Exact one-sided permutation p for the E1 mean slope, by full enumeration (descriptive; not the frozen test).

The frozen test (jomission/laminar/e1_verdict.py, permutation_p_val) draws 10,000 random permutations. This script
enumerates every permutation of the oscillating points within each seed and reports the exact fraction of joint
permutations whose mean slope is at most the observed mean slope.

Null: within each seed, the peak frequencies of the oscillating rho points are permuted over those points; the seed
slope is the least-squares slope on log2(rho); the statistic is the mean over seeds.

Usage: python scripts/e1_exact_permutation.py results/laminar_e1/e1_result.json
"""
import itertools
import json
import math
import sys

TOL = 1e-9


def slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0.0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx


def oscillating_points(record):
    """Per seed, the (rho, peak_freq) pairs of the oscillating points, sorted by rho."""
    out = {}
    for seed, block in record["per_seed"].items():
        rows = []
        for rho_key, v in block.items():
            if v.get("oscillates") and v.get("peak_freq_E_Hz") is not None:
                rows.append((float(rho_key), float(v["peak_freq_E_Hz"])))
        out[seed] = sorted(rows)
    return out


def exact_permutation(per_seed_xy):
    """per_seed_xy: list of (rhos, freqs) per seed. Returns a dict with the exact count and p."""
    xs = [[math.log2(r) for r in rhos] for rhos, _ in per_seed_xy]
    ys = [list(freqs) for _, freqs in per_seed_xy]
    n_seeds = len(ys)
    t_obs = sum(slope(x, y) for x, y in zip(xs, ys)) / n_seeds
    perm_slopes = []
    for x, y in zip(xs, ys):
        perm_slopes.append([slope(x, list(p)) for p in itertools.permutations(y)])
    total = 1
    for vals in perm_slopes:
        total *= len(vals)
    count_le = 0
    for combo in itertools.product(*perm_slopes):
        if sum(combo) / n_seeds <= t_obs + TOL:
            count_le += 1
    return {
        "t_obs": t_obs,
        "count_le": count_le,
        "total": total,
        "p_exact": count_le / total,
        "points_per_seed": [len(y) for y in ys],
    }


def main(argv):
    with open(argv[1], "r", encoding="utf-8") as fh:
        record = json.load(fh)
    pts = oscillating_points(record)
    seeds = sorted(pts)
    per_seed_xy = [([r for r, _ in pts[s]], [f for _, f in pts[s]]) for s in seeds]
    res = exact_permutation(per_seed_xy)
    print("record", argv[1])
    for s in seeds:
        print("seed", s, "oscillating points (rho, f_pk Hz)", pts[s])
    print("observed mean slope %.6f Hz per octave" % res["t_obs"])
    print("joint permutations %d" % res["total"])
    print("permutations with mean slope <= observed %d" % res["count_le"])
    print("exact one-sided p %.10f" % res["p_exact"])
    print("frozen Monte Carlo test unchanged: alpha 0.05, 10000 draws, rng seed 0")


if __name__ == "__main__":
    main(sys.argv)
