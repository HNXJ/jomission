"""Test 1 (lineage null_poisson): independent-spike floor of the gamma map. Governed by
docs/laminar_motif/SEAL_NULL_POISSON.md (sealed 5d15bf7); every constant below is the seal's.

prep  SITE WORK   under JAXFNE_SITE=SITE: engine blobs vs the site's commit, rebuild each run's model, edge check
                  (K2), save W, tau, reversal to WORK/weights_<commit>.npz. Run once with the 351f6048 site (all
                  21 runs) and once with the 41beee6 site (run 4 only, for K6).
nulls WORK        K1, K6, K5, then run 4 (B draws, K3, K4), then the other 20 runs in parallel (K3 each), Holm,
                  outputs in results/lansa_nulls/poisson/. Pure NumPy; no engine import.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
OUT = ROOT / "results" / "lansa_nulls" / "poisson"
SEAL_COMMIT = "5d15bf7"
ENGINE = "351f6048c2f80b32dcaf27d47e59c3c22507eef6"
QUAL_ENGINE = "41beee6"
JAXFNE_REPO = Path("/mnt/d/repos/jaxfne")
B = 500
SEED, SEED_ALT = 20261205, 20261206
N_RUNS = 21
K3_Z = 4.5
K4_HZ, K4_DEPTH, K4_N = 80.0, 0.5, 20
DISCARD_S = 2.0
ALPHA = 0.05
WORKERS = 11
SCORER_FILES = ["scripts/e2_scorer.py", "scripts/e2_motif_figure.py", "scripts/e2_mid_gamma.py",
                "jomission/laminar/caminos_stack.py", "scripts/lansa_nulls_qual.py"]
L2 = ROOT / "results" / "laminar_e2"
WR = ROOT / "paper" / "jomission_lansa" / "data" / "weight_runs"
RUNS = [  # (tag, npz SHA-256), seal table order
    ("t8_ref_n4000_s1_T8", "b46bffb77e27048159681077cd8dd605781b038faae3d29f3a7a7fd43e83b152"),
    ("t8_ref_n4000_s2_T8", "6761f9f894dfc6a27c0b975ec0a0529405c61d654e616f92195e887694b507c0"),
    ("t8_ref_n4000_s3_T8", "be030b165ccc133ff7fcf9c60bbabd4cfb353e7bec0a50150ae4d7ce3cf37039"),
    ("t8b_ref_n4000_s1_T8", "fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836"),
    ("t8b_ref_n4000_s2_T8", "7a0440e170bb8fa09d3a0a6c77c1fade8ed0c6f7f99ba10068060edaf59e92d2"),
    ("t8b_ref_n4000_s3_T8", "2a158d0f80effc6e1c568246d0d57feabbd7803f82bcdfbd3d15f4b35fcf6bd6"),
    ("t8b_dflat_n4000_s1_T8", "0e3cb18c0401ab0508b17e4e00e9c8fa500ac52c6274e009c1189a44e4cd5a84"),
    ("t8b_dflat_n4000_s2_T8", "474c933f476078b17060ed5dfd4dddec327941a957ff0ed506b4e57596fec7fb"),
    ("t8b_dflat_n4000_s3_T8", "b9f014fb4a5c6022f71cbaf886f11d58ce62d4f12ec31e320ed76b9b88437170"),
    ("t8b_drev_n4000_s1_T8", "c6da6012f56ef86c044f55c2467ec007153725d2b716ca631802b72a152f18fd"),
    ("t8b_drev_n4000_s2_T8", "3155341ea26a2e2b8c8cfb7d846f1b6752166da67f67c6ecd41a8dc538744ca8"),
    ("t8b_drev_n4000_s3_T8", "5b0bbde2624b6cb274e3432e63adaf840e8f1c69e381002dec3333fb87f67528"),
    ("t8b_rflat_n4000_s1_T8", "314eb6a33c527a192f56ecf2823d31706dbaacff3f206a159e32acf416e33753"),
    ("t8b_rflat_n4000_s2_T8", "6ad14a2996b8d5c6168066175d96bdd1862e2d876066afa8bff7b13db5a933fe"),
    ("t8b_rflat_n4000_s3_T8", "fa552394ba4d51e217b4c43316c6262b7f7c2c1ae2f87c3c52ed3f33b5769614"),
    ("t8b_rrev_n4000_s1_T8", "79517c4f2e546dada6bd87023550efab53ecb8c36b4abfe751b33cad0260343e"),
    ("t8b_rrev_n4000_s2_T8", "3e295fab7f74be93471cabbf9a01a892ec7b3c32b1744df4b0b7488eb10fe7ce"),
    ("t8b_rrev_n4000_s3_T8", "aae7f6ab56b3bf53f7cb6dca36aeb8ecc6c702e8c97712db9e56a608b34260c9"),
    ("e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8",
     "18913696469592b9b88f0bc190671e64e522da0a5eb4b3873c45f5f5bc36b10e"),
    ("e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8",
     "fcbda0f35870c9fd5a068987b759ce96f7366cd99f9e7f0a77c56255755fec44"),
    ("e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8",
     "07f518b99b11bdf3c60f32235063d0db65dba6a4b38c11a3e62b53bbe2119f2b"),
]
RUN4 = 3  # 0-based index of t8b_ref_n4000_s1_T8
OUTCOMES = ("r_ab", "r_gm", "mid_gamma")


class Stop(RuntimeError):
    pass


def stop(msg: str):
    raise Stop(msg)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def git(*a: str, cwd: Path = ROOT) -> str:
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, check=True).stdout.strip()


def npz_dir(i: int) -> Path:
    return WR if i >= 18 else L2


def load(i: int) -> tuple[dict, dict]:
    tag, want = RUNS[i]
    p = npz_dir(i) / f"{tag}.npz"
    if sha256(p) != want:
        stop(f"input hash mismatch: {p}")
    rec = json.loads((npz_dir(i) / f"{tag}.json").read_text(encoding="utf-8"))
    z = np.load(p)
    return {k: z[k] for k in ("counts", "block_keys", "g_nS")}, rec


def tracked_at_seal(rel: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), "show", f"{SEAL_COMMIT}:{rel}"], capture_output=True,
                          check=True).stdout


def check_scorers() -> None:
    for rel in SCORER_FILES:
        if (ROOT / rel).read_bytes() != tracked_at_seal(rel):
            stop(f"scorer file changed after the seal: {rel}")


def check_inputs_unchanged() -> None:
    """npz by the seal hash; records and verdicts by their blob at the seal commit."""
    for i, (tag, want) in enumerate(RUNS):
        if sha256(npz_dir(i) / f"{tag}.npz") != want:
            stop(f"npz changed: {tag}")
        for p in (npz_dir(i) / f"{tag}.json", L2 / f"{tag}_verdict.json"):
            if p.read_bytes() != tracked_at_seal(str(p.relative_to(ROOT))):
                stop(f"input changed after the seal: {p}")


# ---------------------------------------------------------------- prep (engine import)

def check_site(site: Path) -> str:
    src = (site / "SOURCE.txt").read_text(encoding="utf-8").split()  # "jaxfne <sha> (git archive ...)"
    if src[0] != "jaxfne":
        stop(f"unexpected SOURCE.txt in {site}")
    sha = git("rev-parse", src[1], cwd=JAXFNE_REPO)
    tree = {}
    for ln in git("ls-tree", "-r", sha, "jaxfne", cwd=JAXFNE_REPO).splitlines():
        meta, path = ln.split("\t")
        tree[path] = meta.split()[2]
    files = {str(p.relative_to(site)): p for p in (site / "jaxfne").rglob("*") if p.is_file()
             and "__pycache__" not in p.parts}
    if set(files) != set(tree):
        stop(f"engine site file set differs from {sha}: {sorted(set(files) ^ set(tree))[:5]}")
    bad = [k for k, p in files.items() if git_blob(p.read_bytes()) != tree[k]]
    if bad:
        stop(f"engine site blobs differ from {sha}: {bad[:5]}")
    return sha


def prep(site_arg: str, work_arg: str, only: str | None = None) -> None:
    site, work = Path(site_arg).resolve(), Path(work_arg)
    if Path(os.environ.get("JAXFNE_SITE", "")).resolve() != site:
        stop("set JAXFNE_SITE to the site argument")
    sha = check_site(site)
    import run_e2_stack as rs  # puts JAXFNE_SITE first on sys.path
    import jaxfne

    if not Path(jaxfne.__file__).resolve().is_relative_to(site):
        stop(f"loaded jaxfne {jaxfne.__file__} is not from {site}")
    cs = rs.cs
    idx = range(N_RUNS) if only is None else [int(only)]
    work.mkdir(parents=True, exist_ok=True)
    out = {}
    report = {"engine_commit": sha, "site": str(site), "n_site_files": None, "edges_equal": {}}
    for i in idx:
        tag = RUNS[i][0]
        _, rec = load(i)
        lay, seed = rec["layout"], int(rec["seed"])
        sizes, rho, p_inter, depth = cs.layout(lay)
        if json.loads(json.dumps(sizes)) != rec["sizes"]:
            stop(f"{tag}: rebuilt sizes differ from the record")
        mods = cs.variant(lay)[1]
        model, rows = cs.construct(seed, sizes, p_inter, cs.local_p(lay, sizes),
                                   tau_sst_e_ms=cs.sst_taus(lay, sizes), k_scale=mods.get("k", 1.0),
                                   deep_size=mods.get("dsz", 1.0), gaba_scale=mods.get("gi", 1.0),
                                   triple_drive=cs.drive_entries(lay, sizes), w_scales=mods.get("w"))
        eq = cs.edge_table(model) == rec["edges"]
        report["edges_equal"][tag] = eq
        if not eq:
            stop(f"K2: {tag} edge table differs from the record")
        W, cols, tau, rev = cs.lfp_weights(model, rows, list(sizes))
        if [list(c) for c in cols] != rec["g_columns"]:
            stop(f"{tag}: lfp_weights columns differ from the record's g_columns")
        sl = cs.block_slices(sizes)
        bk = [f"{m}_{t}" for (m, t) in sl]
        out[f"{i}_W"] = np.asarray(W, dtype=np.float32)
        out[f"{i}_W64"] = np.asarray(W, dtype=np.float64)
        out[f"{i}_tau"] = np.asarray(tau, dtype=np.float64)
        out[f"{i}_rev"] = np.asarray(rev, dtype=np.float64)
        out[f"{i}_start"] = np.array([sl[k].start for k in sl])
        out[f"{i}_n"] = np.array([sl[k].stop - sl[k].start for k in sl])
        out[f"{i}_keys"] = np.array(bk)
        print(tag, "edges equal; W", out[f"{i}_W"].shape, flush=True)
    np.savez(work / f"weights_{sha[:8]}.npz", **out)
    report["weights_sha256"] = sha256(work / f"weights_{sha[:8]}.npz")
    (work / f"prep_{sha[:8]}.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- nulls (NumPy only)

def score_g(g: np.ndarray, rec: dict) -> dict:
    """Score a conductance trace exactly as the stored g_nS is scored (e2_scorer.unit_spectra + verdict)."""
    import e2_mid_gamma as mg
    import e2_motif_figure as mf
    import e2_scorer as sc

    units = list(rec["units"]) if "units" in rec else list(rec["sizes"])
    depth = rec.get("depth_rel_L4") or mf.cs.layout("e2_3unit")[3]
    dt_ms = rec["dt_ms"]
    x = mf.rws(g.astype(np.float64), dt_ms, rec, units)[int(round(DISCARD_S * 1000.0 / dt_ms)):]
    k = int(round(1.0 / dt_ms))
    n1 = x.shape[0] // k
    x = x[: n1 * k].reshape(n1, k, -1).mean(axis=1)
    zu = np.array([depth[u] for u in units])
    K = np.exp(-((mf.CHANNELS[:, None] - zu[None, :]) ** 2) / (2 * mf.SIGMA ** 2))
    f, S = mf.cross_spectra(x, 1000.0, 1000)
    R = sc.rp_map(S.mean(axis=0), K)
    rab, rgm = sc.band_r(R, mf.BANDS[mf.FIG_BANDS])
    cross = mf.score(f, S, K, mf.CHANNELS, mf.BANDS[mf.FIG_BANDS])["crossing_2se"]
    return {"r_ab": float(rab), "r_gm": float(rgm), "r_proto": float(sc.r_proto(R)), "crossing_2se": cross,
            "mid_gamma": mg.band_means(R)["mid [-0.2,0]"]}


def g_of(X: np.ndarray, tau: np.ndarray, dt: float, delay_ms: float) -> np.ndarray:
    """The Q4-qualified recursion (lansa_nulls_qual.g_from) applied to X = spikes @ W."""
    from scipy.signal import lfilter

    d = int(round(delay_ms / dt))
    xd = np.vstack([np.zeros((d, X.shape[1])), X[:-d]])
    return np.stack([lfilter([1.0], [1.0, -np.exp(-dt / tau[c])], xd[:, c]) for c in range(X.shape[1])], axis=1)


def draw(rng, wt: dict, rates: np.ndarray, T: int, dt: float, delay_ms: float, mod_block: int | None = None):
    """One null draw: per block (block_keys order), per-step Poisson counts, uniform cells with replacement."""
    W = wt["W"].astype(np.float64)
    X = np.zeros((T, W.shape[1]))
    steps_all = np.arange(T)
    totals = []
    for b, (start, n) in enumerate(zip(wt["start"], wt["n"])):
        lam = np.full(T, n * rates[b] * dt / 1000.0)
        if b == mod_block:
            lam = lam * (1.0 + K4_DEPTH * np.sin(2 * np.pi * K4_HZ * steps_all * dt / 1000.0))
        cnt = rng.poisson(lam)
        tot = int(cnt.sum())
        totals.append(tot)
        cells = rng.integers(start, start + n, size=tot)
        st = np.repeat(steps_all, cnt)
        Wc = W[cells]
        for c in range(W.shape[1]):
            X[:, c] += np.bincount(st, weights=Wc[:, c], minlength=T)
    g = g_of(X, wt["tau"], dt, delay_ms).astype(np.float32)
    return g, np.array(totals)


def run_setup(i: int, weights: Path):
    data, rec = load(i)
    w = np.load(weights)
    wt = {k: w[f"{i}_{k}"] for k in ("W", "tau", "rev", "start", "n", "keys")}
    if list(wt["keys"]) != [str(k) for k in data["block_keys"]]:
        stop(f"{RUNS[i][0]}: block order differs from the npz block_keys")
    from jomission.laminar import caminos_e0 as c0

    dt = float(rec["dt_ms"])
    t0 = int(round(DISCARD_S * 1000.0 / dt))
    span_s = (data["counts"].shape[0] - t0) * dt / 1000.0
    rates = data["counts"][t0:].sum(axis=0) / (wt["n"] * span_s)
    return data, rec, wt, rates, dt, c0.DELAY_MS


def null_run(args) -> dict:
    i, weights, n_draw = args
    data, rec, wt, rates, dt, delay = run_setup(i, Path(weights))
    T = data["g_nS"].shape[0]
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(N_RUNS)[i])
    vals = {k: [] for k in (*OUTCOMES, "r_proto", "crossing_2se")}
    totals = []
    for _ in range(n_draw):
        g, tot = draw(rng, wt, rates, T, dt, delay)
        s = score_g(g, rec)
        for k in vals:
            vals[k].append(s[k])
        totals.append(tot)
    totals = np.array(totals)
    lam = wt["n"] * rates * T * dt / 1000.0
    dev = np.abs(totals.mean(axis=0) - lam)
    k3 = bool(np.all(dev <= K3_Z * np.sqrt(lam / n_draw)))
    return {"i": i, "vals": vals, "totals_mean": totals.mean(axis=0).tolist(), "lambda": lam.tolist(),
            "rates_hz": rates.tolist(), "K3": k3, "K3_max_dev_over_se":
                float(np.max(dev / np.sqrt(np.maximum(lam, 1e-300) / n_draw)))}


def holm(p: list[float]) -> list[float]:
    m = len(p)
    order = np.argsort(p)
    adj, run = np.empty(m), 0.0
    for r, j in enumerate(order):
        run = max(run, min(1.0, (m - r) * p[j]))
        adj[j] = run
    return adj.tolist()


def nulls(work_arg: str) -> None:
    import e2_mid_gamma as mg
    import e2_scorer as sc

    work = Path(work_arg)
    OUT.mkdir(parents=True, exist_ok=True)
    check_scorers()
    weights = work / f"weights_{ENGINE[:8]}.npz"
    report = {"seal": SEAL_COMMIT, "git_head": git("rev-parse", "HEAD"),
              "code_blob": git_blob((ROOT / "scripts/lansa_nulls_poisson.py").read_bytes()),
              "git_dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
              "weights_sha256": sha256(weights), "B": B, "seed": SEED, "checks": {}}

    # K2: recorded by prep under the 351f6048 site
    prep_rep = json.loads((work / f"prep_{ENGINE[:8]}.json").read_text(encoding="utf-8"))
    report["checks"]["K2"] = prep_rep["engine_commit"] == ENGINE and len(prep_rep["edges_equal"]) == N_RUNS \
        and all(prep_rep["edges_equal"].values()) and prep_rep.get("weights_sha256") == report["weights_sha256"]
    report["aux_blobs"] = {rel: git_blob((ROOT / rel).read_bytes()) for rel in
                           ("scripts/e2_motif_similarity.py", "jomission/laminar/caminos_e0.py")}
    report["rng_layout"] = ("per run one generator; per draw, blocks in block_keys order; per block, Poisson "
                            "counts for all steps in time order, then that block's cell indices")
    if not report["checks"]["K2"]:
        stop("K2 failed")

    # K1: scoring path on stored g_nS vs stored verdicts; mid gamma vs e2_mid_gamma on a scratch copy
    obs, k1 = {}, {}
    scratch = work / "k1_copy"
    scratch.mkdir(exist_ok=True)
    for i, (tag, _) in enumerate(RUNS):
        data, rec = load(i)
        s = score_g(data["g_nS"], rec)
        v = json.loads((L2 / f"{tag}_verdict.json").read_text(encoding="utf-8"))
        for ext in (".npz", ".json"):
            shutil.copyfile(npz_dir(i) / f"{tag}{ext}", scratch / f"{tag}{ext}")
        f, S, K = sc.unit_spectra(tag, DISCARD_S, scratch)
        mid_ref = mg.band_means(sc.rp_map(S.mean(axis=0), K))["mid [-0.2,0]"]
        diffs = {k: abs(s[k] - v[k]) for k in ("r_ab", "r_gm", "r_proto")}
        diffs["mid_gamma"] = abs(s["mid_gamma"] - mid_ref)
        ok = all(d <= 1e-9 for d in diffs.values()) and s["crossing_2se"] == v["crossing_2se"]
        k1[tag] = {"ok": ok, "max_abs_diff": max(diffs.values())}
        obs[i] = s
        if not ok:
            stop(f"K1 failed for {tag}: {diffs}, crossing {s['crossing_2se']} vs {v['crossing_2se']}")
    report["checks"]["K1"] = k1

    # K6: run 4 readout under 351f6048 equals the qualified 41beee6 build
    wq = list(work.glob(f"weights_{QUAL_ENGINE}*.npz"))
    if len(wq) != 1:
        stop("K6: need exactly one weights file from the 41beee6 site")
    a, b = np.load(weights), np.load(wq[0])
    k6 = all(np.array_equal(a[f"{RUN4}_{k}"], b[f"{RUN4}_{k}"]) for k in ("W", "W64", "tau", "rev", "start", "n"))
    report["checks"]["K6"] = k6
    if not k6:
        stop("K6: run 4 W/tau/rev differ between 351f6048 and 41beee6")

    # K5: draw 1 of run 4 under the alternate seed differs from draw 1 under the sealed seed
    data, rec, wt, rates, dt, delay = run_setup(RUN4, weights)
    T = data["g_nS"].shape[0]
    g1, _ = draw(np.random.default_rng(np.random.SeedSequence(SEED).spawn(N_RUNS)[RUN4]), wt, rates, T, dt, delay)
    g2, _ = draw(np.random.default_rng(np.random.SeedSequence(SEED_ALT).spawn(N_RUNS)[RUN4]), wt, rates, T, dt,
                 delay)
    m1, m2 = score_g(g1, rec)["mid_gamma"], score_g(g2, rec)["mid_gamma"]
    report["checks"]["K5"] = {"ok": m1 != m2, "sealed_draw1_mid": m1, "alt_draw1_mid": m2}
    if m1 == m2:
        stop("K5: seed change did not change draw 1")
    print("K1 K2 K5 K6 pass", flush=True)

    # run 4 first: B draws, K3, then K4
    res = {RUN4: null_run((RUN4, str(weights), B))}
    # diagnostic only (owner 2026-12-04 "Demote to diagnostic"): recorded, never a STOP
    report["diagnostics"] = {"run4_draw1_equals_K5_sealed_draw1": res[RUN4]["vals"]["mid_gamma"][0] == m1}
    if not res[RUN4]["K3"]:
        stop(f"K3 failed on run 4 (max |dev|/SE {res[RUN4]['K3_max_dev_over_se']:.2f})")
    mod_block = [str(k) for k in wt["keys"]].index("M_E")
    rng4 = np.random.default_rng(np.random.SeedSequence(SEED).spawn(N_RUNS + 1)[N_RUNS])
    mod = [score_g(draw(rng4, wt, rates, T, dt, delay, mod_block)[0], rec)["mid_gamma"] for _ in range(K4_N)]
    nm = np.asarray(res[RUN4]["vals"]["mid_gamma"])
    thr = float(nm.mean() + 3 * nm.std(ddof=1) / np.sqrt(K4_N))
    report["checks"]["K4"] = {"ok": bool(np.mean(mod) > thr), "mod_mean": float(np.mean(mod)), "threshold": thr,
                              "null_mean": float(nm.mean()), "null_sd": float(nm.std(ddof=1)), "mod_draws": mod}
    if not report["checks"]["K4"]["ok"]:
        stop(f"K4 failed: modulated mean {np.mean(mod):.6g} <= {thr:.6g}")
    print("run 4 done; K3 K4 pass", flush=True)

    others = [i for i in range(N_RUNS) if i != RUN4]
    with ProcessPoolExecutor(WORKERS) as ex:
        for r in ex.map(null_run, [(i, str(weights), B) for i in others]):
            res[r["i"]] = r
            print("done", RUNS[r["i"]][0], "K3", r["K3"], flush=True)
    bad = [RUNS[i][0] for i in res if not res[i]["K3"]]
    report["checks"]["K3"] = {RUNS[i][0]: {"ok": res[i]["K3"], "max_dev_over_se": res[i]["K3_max_dev_over_se"]}
                              for i in sorted(res)}
    if bad:
        stop(f"K3 failed: {bad}")

    # statistics
    per = {}
    for i in range(N_RUNS):
        tag = RUNS[i][0]
        d = {"tag": tag, "npz_sha256": RUNS[i][1], "observed": obs[i]}
        for k in OUTCOMES:
            nv = np.asarray(res[i]["vals"][k], dtype=float)
            sd = float(nv.std(ddof=1))
            if not np.all(np.isfinite(nv)) or not np.isfinite(obs[i][k]) or sd == 0:
                stop(f"{tag} {k}: non-finite or zero-SD null")
            mu = float(nv.mean())
            d[k] = {"null_mean": mu, "null_sd": sd, "z": (obs[i][k] - mu) / sd,
                    "p": float((1 + np.sum(np.abs(nv - mu) >= abs(obs[i][k] - mu))) / (1 + B))}
        nc = np.asarray(res[i]["vals"]["crossing_2se"], dtype=bool)
        d["crossing_2se"] = {"observed": obs[i]["crossing_2se"], "pi": float(nc.mean()),
                             "p": float((1 + nc.sum()) / (1 + B)) if obs[i]["crossing_2se"] else None}
        per[i] = d
    labels = {}
    for k in OUTCOMES:
        adj = holm([per[i][k]["p"] for i in range(N_RUNS)])
        for i in range(N_RUNS):
            per[i][k]["p_holm"] = adj[i]
            per[i][k]["label"] = ("above the independent-spike floor" if adj[i] < ALPHA and per[i][k]["z"] > 0 else
                                  "below the floor" if adj[i] < ALPHA and per[i][k]["z"] < 0 else
                                  "not distinguished from the floor")
    tested = [i for i in range(N_RUNS) if per[i]["crossing_2se"]["observed"]]
    adj = holm([per[i]["crossing_2se"]["p"] for i in tested]) if tested else []
    for i in range(N_RUNS):
        c = per[i]["crossing_2se"]
        if i in tested:
            c["p_holm"] = adj[tested.index(i)]
            c["label"] = "above the floor" if c["p_holm"] < ALPHA else "not distinguished"
        else:
            c["p_holm"], c["label"] = None, "untested"
    check_inputs_unchanged()
    check_scorers()
    report["post_run_inputs_unchanged"] = True
    for i in range(N_RUNS):
        out = {**per[i], "config": {"B": B, "seed": SEED, "spawn_index": i, "engine": ENGINE, "seal": SEAL_COMMIT},
               "rates_hz": res[i]["rates_hz"], "block_keys": [str(k) for k in np.load(weights)[f"{i}_keys"]],
               "K3": report["checks"]["K3"][RUNS[i][0]], "null_draws": res[i]["vals"],
               "null_block_totals_mean": res[i]["totals_mean"], "lambda": res[i]["lambda"]}
        (OUT / f"{RUNS[i][0]}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for k in (*OUTCOMES, "crossing_2se"):
        labels[k] = {"all": {}, "reference_runs_1_6": {}}
        for i in range(N_RUNS):
            lab = per[i][k]["label"]
            labels[k]["all"][lab] = labels[k]["all"].get(lab, 0) + 1
            if i < 6:
                labels[k]["reference_runs_1_6"][lab] = labels[k]["reference_runs_1_6"].get(lab, 0) + 1
    report["crossing_family_m"] = len(tested)
    report["label_counts"] = labels
    report["per_run"] = {RUNS[i][0]: {k: {kk: per[i][k].get(kk) for kk in ("z", "p", "p_holm", "label", "pi")
                                          if kk in per[i][k]} for k in (*OUTCOMES, "crossing_2se")}
                         for i in range(N_RUNS)}
    (OUT / "summary.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report["label_counts"]))


if __name__ == "__main__":
    cmd = sys.argv[1]
    try:
        if cmd == "prep":
            prep(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)
        elif cmd == "nulls":
            nulls(sys.argv[2])
        else:
            raise SystemExit(f"unknown command {cmd}")
    except Stop as e:
        print("STOP:", e, flush=True)
        raise SystemExit(3)
