"""m_raw = min(-dlt[0], dlt[-1]), dlt = alpha_beta - gamma profile (image bands, sum over cells), per T8B run;
SDs per arm, paired differences vs ref, and the 2x2-style contrast spread."""
import json
import sys

import numpy as np

d = sys.argv[1]
arms = ["ref", "dflat", "rflat", "drev", "rrev"]
m = {}
for a in arms:
    vals = []
    for s in (1, 2, 3):
        j = json.load(open(f"{d}/t8b_{a}_n4000_s{s}_T8_motif.json"))
        sc = j["sum_over_cells"]["scores"]["image"]
        dl = np.array(sc["alpha_beta_profile"]) - np.array(sc["gamma_profile"])
        vals.append(min(-dl[0], dl[-1]))
    m[a] = np.array(vals)
    print(a, "m_raw", np.round(m[a], 4).tolist(), "SD", round(float(m[a].std(ddof=1)), 4))
for a in arms[1:]:
    x = m["ref"] - m[a]
    print("ref-" + a, np.round(x, 4).tolist(), "mean", round(float(x.mean()), 4), "SD", round(float(x.std(ddof=1)), 4))
