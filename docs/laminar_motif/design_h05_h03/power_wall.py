"""Power of the H05a 'effect' class and run wall times for the design.

Power: one-sample paired t on n seeds, Bonferroni first step of Holm over 6 (two-sided 0.05/6), true mean change
mu, seed SD sigma; P(reject and sample |mean| >= SESOI) is approximated by P(t > t_crit) under the noncentral t
(the SESOI condition is checked separately: at mu >= SESOI + 0.1 it binds rarely). SD upper bound: the one-sided
95% chi-square bound on an SD estimated with 2 df, sigma_hi = s * sqrt(2 / chi2_0.05(2)).
Wall: wall_s.total of the 15 T8B run records (vlix, 8 s, n4000, event delivery), the engine and host of the
planned runs.
Usage: python power_wall.py RESULTS_DIR
"""
import glob
import json
import math
import sys

import numpy as np
from scipy.stats import chi2, nct, t

ALPHA, FAMILY, SESOI = 0.05, 6, 0.5
for s in (0.14, 0.32, 0.413):
    s_hi = s * math.sqrt(2 / chi2.ppf(0.05, 2))
    for sig, tag in ((s, "point"), (s_hi, "upper95")):
        out = []
        for n in (8, 12, 16):
            tc = t.ppf(1 - ALPHA / (2 * FAMILY), n - 1)
            pw = {mu: 1 - nct.cdf(tc, n - 1, mu * math.sqrt(n) / sig) for mu in (0.5, 0.75, 1.0)}
            # smallest mu with 80% power
            lo, hi = 0.0, 20.0
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if 1 - nct.cdf(tc, n - 1, mid * math.sqrt(n) / sig) < 0.8 else (lo, mid)
            out.append(f"n={n}: power mu0.5 {pw[0.5]:.2f} mu0.75 {pw[0.75]:.2f} mu1.0 {pw[1.0]:.2f}; mu80 {hi:.2f}")
        print(f"SD {s} {tag} {sig:.3f} | " + " | ".join(out))

walls = []
for f in sorted(glob.glob(f"{sys.argv[1]}/t8b_*_n4000_s?_T8.json")):
    r = json.load(open(f))
    walls.append(r["wall_s"]["total"])
w = np.array(walls)
print(f"T8B walls n={w.size}: min {w.min():.0f} median {np.median(w):.0f} max {w.max():.0f} s")
