"""Per-member, first-step power of the H05a 'effect' class and of the H03 I_u test, and run wall times.

Power: one-sample paired t on n seeds at the first Holm step (two-sided 0.05/family), true mean mu, seed SD sigma;
the upper rejection tail only, P(t > t_crit) under the noncentral t (conservative: the lower tail and later Holm
steps are ignored; the SESOI condition on the sample mean is modelled only in the Monte Carlo class-power block). H05a: family 6, sigma = SD of the
paired ΔB_u change. H03: family 3, n = 8, 12 and 16, sigma(I_u) = sqrt(2) x paired SD (I sums four independent cells; a paired
difference has sqrt(2) x the cell SD). SD upper bound: the one-sided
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

for s in (0.14, 0.32, 0.413):
    sig, out = math.sqrt(2) * s, []
    for n in (8, 12, 16):
        tc = t.ppf(1 - ALPHA / (2 * 3), n - 1)
        out.append(f"n={n}: power mu0.5 {1 - nct.cdf(tc, n - 1, 0.5 * math.sqrt(n) / sig):.2f} "
                   f"mu1.0 {1 - nct.cdf(tc, n - 1, 1.0 * math.sqrt(n) / sig):.2f}")
    print(f"H03 I_u, paired SD {s}, sigma(I_u) {sig:.3f} | " + " | ".join(out))

# Class power: P(rejected at the first Holm step and sample mean >= SESOI), Monte Carlo, seed 0.
rng = np.random.default_rng(0)
for lab, fam, sig in (("H05a SD 0.413", 6, 0.413), ("H03 I_u SD(I_u) 0.584", 3, math.sqrt(2) * 0.413)):
    out = []
    for n in (8, 12, 16):
        tc = t.ppf(1 - ALPHA / (2 * fam), n - 1)
        for mu in (0.5, 0.75, 1.0):
            x = rng.normal(mu, sig, (200000, n))
            m, se = x.mean(1), x.std(1, ddof=1) / math.sqrt(n)
            out.append(f"n={n} mu{mu} {np.mean((m / se > tc) & (m >= SESOI)):.2f}")
    print(f"class power {lab} | " + " ".join(out))

# 95% t half-widths at n = 16 quoted in the design.
for lab, sd in (("I_u SD sqrt2*0.413", math.sqrt(2) * 0.413), ("m_raw I SD 2*0.0087", 2 * 0.0087),
                ("r_gm I SD sqrt2*0.154", math.sqrt(2) * 0.154)):
    print(f"half-width n=16 {lab}: {t.ppf(0.975, 15) * sd / math.sqrt(16):.3f}")

walls = []
for f in sorted(glob.glob(f"{sys.argv[1]}/t8b_*_n4000_s?_T8.json")):
    r = json.load(open(f))
    walls.append(r["wall_s"]["total"])
w = np.array(walls)
print(f"T8B walls n={w.size}: min {w.min():.0f} median {np.median(w):.0f} max {w.max():.0f} s")

# Run counts and wall per stage at 11 parallel workers; a batch takes one run's wall (ASSUMED: no inflation at 11).
N, W = 16, 11
# The 1 s cross-engine smokes are costed as full 8 s runs (upper bound).
STAGES = [("stage 0 identity smokes (dflat, rflat, wsp x1, ipv 0; seed 1, 8 s)", 4, None),
          ("stage 0 cross-engine smokes (ref, wsp0, wsp2, wpp0, ipvS100, ipvSm100, dd x 2 engines; seed 1, 1 s)",
           14, None),
          ("shared ref", N, None), ("H03 dflat, rflat, dd", 3 * N, None),
          ("H05a A pc pre-check, seeds 41-42", 2, None), ("H05a A pc", N, None),
          ("H05a B sp0, sp2, spD0", 3 * N, None),
          ("H05a C calibration (sp0 + ref, outer end, 8 rounds; 2 seeds each; serial rounds)", 22, 10),
          ("H05a C dc", N, None)]
tot_r = tot_b = 0
for lab, runs, batches in STAGES:
    b = batches if batches is not None else -(-runs // W)
    tot_r, tot_b = tot_r + runs, tot_b + b
    print(f"cost {lab}: {runs} runs, {b} batches, {b * np.median(w) / 60:.0f}-{b * w.max() / 60:.0f} min")
print(f"cost total: {tot_r} runs, {tot_b} batches, {tot_b * np.median(w) / 3600:.1f}-{tot_b * w.max() / 3600:.1f} h wall, "
      f"{tot_r * w.mean() / 3600:.1f} run-hours at the mean wall")
