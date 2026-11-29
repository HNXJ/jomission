import json
import numpy as np

base = "/home/hamm/workspace/dev/jomission-lansa/results/laminar_e2/"
DT_MS = 0.1
DISCARD_S = 2.0
out = {}
for seed in (2, 3):
    z = np.load(base + "lfs_n4000_s%d_T8.npz" % seed, allow_pickle=True)
    rec = json.load(open(base + "lfs_n4000_s%d_T8.json" % seed))
    keys = [str(k) for k in z["block_keys"]]
    counts = z["counts"]
    n_steps = counts.shape[0]
    i0 = int(DISCARD_S * 1000.0 / DT_MS)
    T_s = (n_steps - i0) * DT_MS / 1000.0
    sizes = rec["sizes"]
    per_block = {}
    for j, k in enumerate(keys):
        unit, typ = k.split("_")
        n = sizes[unit][typ]
        per_block[k] = {"rate_hz": float(counts[i0:, j].sum() / (n * T_s)), "N": n}
    E_keys = [k for k in keys if k.endswith("_E")]
    nE = sum(sizes[k.split("_")[0]]["E"] for k in E_keys)
    E_total = float(sum(counts[i0:, keys.index(k)].sum() for k in E_keys) / (nE * T_s))
    out["seed%d" % seed] = {"T_s_analysis": T_s, "E_mean_rate_hz_all_units": E_total,
                            "per_block_rate_hz": per_block, "n_steps": n_steps}
print(json.dumps(out, indent=1))
