"""Qualification of the Test 1 null pipeline (docs/laminar_motif/QUAL_NULL_POISSON_2026-12-04.md).

run:   python scripts/lansa_nulls_qual.py run     one 8 s off-arm run at seed 1 through run_e2_stack.main, full spikes kept
check: python scripts/lansa_nulls_qual.py check   Q1-Q5 in a separate process; writes qual_report.json
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
QDIR = ROOT / "results" / "lansa_nulls" / "qual"
TAG = "qual_t8bref_s1_T8"
LAYOUT = "e2_3unit_n4000_dens_k1_kd1_sst15"
SEED, T_S = 1, 8.0
REF_SHA = "fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836"
REF_REC = ROOT / "results" / "laminar_e2" / "eph1_off_n4000_s1_T8.json"
SPK = QDIR / "qual_full_spikes.npz"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run() -> None:
    import run_e2_stack as rs  # sets sys.path for JAXFNE_SITE at import

    import jax

    QDIR.mkdir(parents=True, exist_ok=True)
    rs.OUT = QDIR
    orig, seen = jax.block_until_ready, {}

    def capture(x):
        y = orig(x)
        seen["spikes"] = np.asarray(y, dtype=bool)
        return y

    jax.block_until_ready = capture
    try:
        rs.main(SEED, T_S, TAG, LAYOUT)
    finally:
        jax.block_until_ready = orig
    s = seen["spikes"]
    np.savez_compressed(SPK, packed=np.packbits(s, axis=1), shape=np.array(s.shape))
    print(json.dumps({"spikes_shape": list(s.shape), "spikes_sha256": sha256(SPK)}))


def g_from(spikes: np.ndarray, W: np.ndarray, tau: np.ndarray, dt: float, delay_ms: float) -> np.ndarray:
    """Own recursion, written apart from the runner: y[t] = e^{-dt/tau} y[t-1] + x[t-d]."""
    x = np.zeros((spikes.shape[0], W.shape[1]))
    for a in range(0, spikes.shape[0], 5000):
        x[a:a + 5000] = spikes[a:a + 5000].astype(np.float64) @ W
    d = int(round(delay_ms / dt))
    xd = np.vstack([np.zeros((d, W.shape[1])), x[:-d]])
    from scipy.signal import lfilter

    return np.stack([lfilter([1.0], [1.0, -np.exp(-dt / tau[c])], xd[:, c]) for c in range(W.shape[1])], axis=1)


def build(seed: int):
    from jomission.laminar import caminos_stack as cs

    sizes, rho, p_inter, depth = cs.layout(LAYOUT)
    mods = cs.variant(LAYOUT)[1]
    model, rows = cs.construct(seed, sizes, p_inter, cs.local_p(LAYOUT, sizes),
                               tau_sst_e_ms=cs.sst_taus(LAYOUT, sizes), k_scale=mods.get("k", 1.0),
                               deep_size=mods.get("dsz", 1.0), gaba_scale=mods.get("gi", 1.0),
                               triple_drive=cs.drive_entries(LAYOUT, sizes), w_scales=mods.get("w"))
    return cs, model, rows, sizes


def check() -> None:
    import run_e2_stack as rs  # same sys.path setup as the run
    from jomission.laminar import caminos_e0 as c0

    rep: dict = {"git_sha": subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True,
                                           text=True).stdout.strip()}
    rec = json.loads(REF_REC.read_text(encoding="utf-8"))
    qrec = json.loads((QDIR / f"{TAG}.json").read_text(encoding="utf-8"))
    rep["engine_source"] = qrec.get("jaxfne_source")
    src = qrec.get("jaxfne_source")
    rep["Q0_source_equal"] = bool(src) and "41beee6" in src and src == rec.get("jaxfne_source")
    import jaxfne  # the check process must load the same engine site

    site_src = Path(jaxfne.__file__).resolve().parent.parent / "SOURCE.txt"
    rep["Q0_check_engine_equal"] = site_src.is_file() and site_src.read_text(encoding="utf-8") == src
    npz = QDIR / f"{TAG}.npz"
    rep["Q1_npz_sha256"] = sha256(npz)
    rep["Q1"] = rep["Q1_npz_sha256"] == REF_SHA
    z = np.load(npz)
    p = np.load(SPK)
    spikes = np.unpackbits(p["packed"], axis=1)[:, : int(p["shape"][1])].astype(bool)
    rep["spikes_sha256"] = sha256(SPK)

    cs, model, rows, sizes = build(SEED)
    sl = cs.block_slices(sizes)
    names = list(sizes)
    keys = [(m, t) for m in names for t in cs.POPS]
    cnt = np.stack([spikes[:, sl[k]].sum(axis=1) for k in keys], axis=1)
    rep["Q2_counts_equal"] = bool(np.array_equal(cnt, z["counts"]))
    rng = np.random.default_rng(0)  # the runner's raster sampler
    ok = True
    for k in keys:
        idx = np.arange(sl[k].start, sl[k].stop)
        pick = np.sort(rng.choice(idx, size=min(rs.RASTER_N[k[1]], idx.size), replace=False))
        st, cell = np.nonzero(spikes[:, pick])
        ok &= np.array_equal(st, z[f"{k[0]}_{k[1]}_t"]) and np.array_equal(cell, z[f"{k[0]}_{k[1]}_c"])
    rep["Q2_raster_equal"] = bool(ok)
    rep["Q2"] = rep["Q2_counts_equal"] and rep["Q2_raster_equal"]

    rep["Q3_edges_equal"] = cs.edge_table(model) == rec["edges"]
    rep["Q3"] = rep["Q3_edges_equal"]

    t0 = int(round(2000 / c0.DT_MS))
    gs = z["g_nS"].astype(np.float64)[t0:]

    def relerr(seed_model) -> list[float]:
        W, _, tau, _ = cs.lfp_weights(seed_model[1], seed_model[2], names)
        g = g_from(spikes, W.astype(np.float32).astype(np.float64), tau, c0.DT_MS, c0.DELAY_MS)[t0:]
        return (np.abs(g - gs).max(axis=0) / np.maximum(np.abs(gs).max(axis=0), 1e-30)).tolist()

    rep["Q4_max_relerr"] = relerr((cs, model, rows))
    rep["Q4"] = max(rep["Q4_max_relerr"]) <= 1e-5
    _, m2, r2, _ = build(2)
    rep["Q5_seed2_max_relerr"] = relerr((cs, m2, r2))
    rep["Q5"] = max(rep["Q5_seed2_max_relerr"]) > 1e-3
    rep["PASS"] = all(rep[q] for q in ("Q0_source_equal", "Q0_check_engine_equal", "Q1", "Q2", "Q3", "Q4", "Q5"))
    (QDIR / "qual_report.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if not k.endswith("relerr")}))
    print("max Q4", max(rep["Q4_max_relerr"]), "min-of-max Q5", max(rep["Q5_seed2_max_relerr"]))


if __name__ == "__main__":
    {"run": run, "check": check}[sys.argv[1]]()
