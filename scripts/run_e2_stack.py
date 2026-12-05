"""E2 stack run (docs/laminar_motif/PLAN_LANSA_E2.md, owner rulings 2026-11-09).

Usage:
  python scripts/run_e2_stack.py SEED T_S TAG [LAYOUT]

LAYOUT is a caminos_stack.layout name: e2_3unit (default), unitNNNN, e2_21bin, with modifiers
(caminos_stack.variant), e.g. e2_3unit_n4000_dens_k3_dsz2_sst30.

Writes results/laminar_e2/<TAG>.npz (untracked: block counts, LFP proxy, raster sample) and
results/laminar_e2/<TAG>.json (sizes, edges, wall time, versions, git dirty flag, JaxFNE source). JaxFNE 0.5.9 must be importable;
set JAXFNE_SITE to a side-install directory to put it first on sys.path. JAXFNE_EDGE_DELIVERY=event selects
RuntimeConfig(recurrent_backend="edge_list", edge_delivery="event") (owner go 2026-11-10, after a bitwise raster match
with the 0.5.8 dense path); unset keeps the default route. Exit 0 when both files are written.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if os.environ.get("JAXFNE_SITE"):
    sys.path.insert(0, os.environ["JAXFNE_SITE"])
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from jomission.laminar import caminos_e0 as c0  # noqa: E402
from jomission.laminar import caminos_stack as cs  # noqa: E402

OUT = Path(os.environ["RUN_E2_OUT_DIR"]) if os.environ.get("RUN_E2_OUT_DIR") else ROOT / "results" / "laminar_e2"
V_REF_MV = -65.0  # fixed driving force for the current proxy (first pass, declared in the plan)
RASTER_N = {"E": 200, "PV": 50, "SOM": 50}  # cells per block kept for the raster
CHUNK = 10000


def _compute_g_nS(spikes: np.ndarray, model, rows: list[dict], names: list[str], n_steps: int):
    """Reconstruct recurrent conductance g_nS onto each unit's E cells, honoring per-edge delay_ms."""
    W, gcols, gtau, grev = cs.lfp_weights(model, rows, names)
    st = model.static["adex"]
    edge_d = np.rint(np.asarray(st["delay_ms"], dtype=np.float64) / c0.DT_MS).astype(np.int64)
    uniq_d = np.unique(edge_d)
    if uniq_d.size == 1:
        W = W.astype(np.float32)
        X = np.empty((n_steps, W.shape[1]), dtype=np.float32)
        for a in range(0, n_steps, CHUNK):
            X[a:a + CHUNK] = spikes[a:a + CHUNK].astype(np.float32) @ W
        d = int(uniq_d[0])
        decay = np.exp(-c0.DT_MS / gtau)
        g = np.zeros_like(X, dtype=np.float64)
        acc = np.zeros(W.shape[1])
        for t in range(n_steps):
            acc = acc * decay + (X[t - d] if t >= d else 0.0)
            g[t] = acc
        return g, gcols, gtau, grev

    pre = np.asarray(st["pre"])
    post = np.asarray(st["post"])
    w = np.abs(np.asarray(st["weight_nS"], dtype=np.float64))
    rec = np.asarray(st["receptor"])
    rnames = list(st["receptor_names"])
    lay = np.array([r["layer"] for r in rows])
    typ = np.array([r["cell_type"] for r in rows])
    g = np.zeros((n_steps, len(gcols)), dtype=np.float64)
    for d_val in uniq_d:
        d = int(d_val)
        W_d = np.zeros((len(rows), len(gcols)), dtype=np.float32)
        d_mask = edge_d == d_val
        for c, (m, rname) in enumerate(gcols):
            sel = d_mask & (lay[post] == m) & (typ[post] == "E") & (rec == rnames.index(rname))
            if np.any(sel):
                np.add.at(W_d[:, c], pre[sel], w[sel])
        if not np.any(W_d):
            continue
        X_d = np.empty((n_steps, len(gcols)), dtype=np.float32)
        for a in range(0, n_steps, CHUNK):
            X_d[a:a + CHUNK] = spikes[a:a + CHUNK].astype(np.float32) @ W_d
        decay = np.exp(-c0.DT_MS / gtau)
        acc = np.zeros(len(gcols))
        for t in range(n_steps):
            acc = acc * decay + (X_d[t - d] if t >= d else 0.0)
            g[t] += acc
    return g, gcols, gtau, grev


def runtime_kw(jtfne) -> dict:
    """Simulation kwargs for JAXFNE_EDGE_DELIVERY: {} when unset (default route), the event runtime for 'event'."""
    mode = os.environ.get("JAXFNE_EDGE_DELIVERY", "")
    if not mode:
        return {}
    if mode != "event":
        raise SystemExit(f"JAXFNE_EDGE_DELIVERY={mode!r}: only 'event' or unset")
    return {"runtime": jtfne.RuntimeConfig(recurrent_backend="edge_list", edge_delivery="event")}


def main(seed: int, T_s: float, tag: str, lay: str) -> None:
    import jax
    import jaxfne as jtfne

    OUT.mkdir(parents=True, exist_ok=True)
    sizes, rho, p_inter, depth = cs.layout(lay)
    mods = cs.variant(lay)[1]
    tau_sst_e = cs.sst_taus(lay, sizes)
    tau_pv_e = cs.pv_e_taus(lay, sizes)
    delay_pv_e = cs.pv_e_delays(lay, sizes)
    names = list(sizes)
    t0 = time.time()
    p_local = cs.local_p(lay, sizes)
    tdrive = cs.drive_entries(lay, sizes)
    model, rows = cs.construct(seed, sizes, p_inter, p_local, tau_sst_e_ms=tau_sst_e, k_scale=mods.get("k", 1.0),
                               deep_size=mods.get("dsz", 1.0), gaba_scale=mods.get("gi", 1.0), triple_drive=tdrive,
                               w_scales=mods.get("w"), tau_pv_e_ms=tau_pv_e, delay_pv_e_ms=delay_pv_e)
    t_construct = time.time() - t0
    # EPH-1 (docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md): EPH1_SF names a JSON arm config; unset leaves the
    # Simulation call unchanged (off arm). q is saved beside the npz as <TAG>_q.npy, so the npz stays comparable.
    sf_kw, eph1_rec = {}, None
    if "EPH1_SF" in os.environ:
        if not os.environ["EPH1_SF"]:
            raise SystemExit("EPH1_SF is set but empty; unset it for the off arm")
        from jomission.laminar import eph1
        sf_cfg = json.loads(Path(os.environ["EPH1_SF"]).read_text(encoding="utf-8"))
        sf, eph1_rec = eph1.source_feedback(sf_cfg, rows, list(model.static["adex"]["receptor_names"]),
                                            np.asarray(model.params["emitter"].gL_nS), sizes)
        eph1_rec["config_file"] = os.environ["EPH1_SF"]
        site_src = Path(os.environ.get("JAXFNE_SITE", "")) / "SOURCE.txt"
        if not site_src.is_file():
            raise SystemExit("EPH-1 runs need JAXFNE_SITE with SOURCE.txt naming the engine commit")
        eph1_rec["jaxfne_site_source"] = site_src.read_text(encoding="utf-8").strip()
        sf_kw = {"source_feedback": sf}
    # EPH-1 pulse: EPH1_PULSE names a JSON {"m", "onsets_ms", "l_ms"}; the scalar drive becomes the 2-D schedule of
    # eph1.pulse_schedule (bitwise equal to the scalar drive at m = 1, scripts/eph1_schedule_check.py). Unset: unchanged.
    drive, pulse_rec = c0.drive_spec(0.07, seed), None
    if "EPH1_PULSE" in os.environ:
        if not os.environ["EPH1_PULSE"]:
            raise SystemExit("EPH1_PULSE is set but empty; unset it for a stationary run")
        from jomission.laminar import eph1
        p_cfg = json.loads(Path(os.environ["EPH1_PULSE"]).read_text(encoding="utf-8"))
        sched, pulse_rec = eph1.pulse_schedule(p_cfg, rows, drive, int(round(T_s * 1000 / c0.DT_MS)), c0.DT_MS)
        pulse_rec["config_file"] = os.environ["EPH1_PULSE"]
        site_src = Path(os.environ.get("JAXFNE_SITE", "")) / "SOURCE.txt"
        if not site_src.is_file():
            raise SystemExit("EPH-1 runs need JAXFNE_SITE with SOURCE.txt naming the engine commit")
        pulse_rec["jaxfne_site_source"] = site_src.read_text(encoding="utf-8").strip()
        drive = {**{k: v for k, v in drive.items() if k != "rate_hz"}, "rate_schedule_hz": sched}
    # repo state before the run, so a commit landing mid-run cannot be recorded as the run's code
    sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    git_st = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True)
    # Drive per E and PV cell as E0: 560 private 4 Hz Poisson sources (round(0.07 * 8000)), any unit size
    sim = jtfne.Simulation(duration_ms=T_s * 1000.0, dt_ms=c0.DT_MS, poisson_drive=drive, **runtime_kw(jtfne), **sf_kw)
    if str(sim.resolved_runtime.actual_dtype) != "float32":
        raise RuntimeError(f"runtime resolved {sim.resolved_runtime.actual_dtype}, float32 required")
    if pulse_rec is not None and int(sim.n_steps) != drive["rate_schedule_hz"].shape[0]:
        raise RuntimeError(f"n_steps {sim.n_steps} != schedule rows {drive['rate_schedule_hz'].shape[0]}")
    t1 = time.time()
    sig = model.simulate(sim)
    jax.block_until_ready(sig.spikes)
    t_sim = time.time() - t1
    spikes = np.asarray(sig.spikes, dtype=bool)
    n_steps = spikes.shape[0]

    sl = cs.block_slices(sizes)
    keys = [(m, t) for m in names for t in cs.POPS]
    counts = np.stack([spikes[:, sl[k]].sum(axis=1) for k in keys], axis=1).astype(np.int32)

    g, gcols, gtau, grev = _compute_g_nS(spikes, model, rows, names, n_steps)
    I = np.abs(g * (V_REF_MV - grev))  # pA per unit and receptor
    lfp = np.stack([I[:, [c for c, (m, _) in enumerate(gcols) if m == u]].sum(axis=1) for u in names],
                   axis=1).astype(np.float32)

    rng = np.random.default_rng(0)
    raster = {}
    for k in keys:
        idx = np.arange(sl[k].start, sl[k].stop)
        pick = np.sort(rng.choice(idx, size=min(RASTER_N[k[1]], idx.size), replace=False))
        st, cell = np.nonzero(spikes[:, pick])
        raster[f"{k[0]}_{k[1]}_t"] = st.astype(np.int32)
        raster[f"{k[0]}_{k[1]}_c"] = cell.astype(np.int16)

    np.savez_compressed(OUT / f"{tag}.npz", counts=counts, block_keys=np.array([f"{m}_{t}" for m, t in keys]),
                        lfp_pA=lfp, g_nS=g.astype(np.float32), **raster)
    if eph1_rec is not None:
        if getattr(sig, "q", None) is None:
            raise RuntimeError("EPH-1 run returned no q")
        q = np.asarray(sig.q, dtype=np.float32)
        if q.shape != (n_steps, len(eph1_rec["channels"])) or not np.isfinite(q).all():
            raise RuntimeError(f"EPH-1 q shape {q.shape} or non-finite values")
        np.save(OUT / f"{tag}_q.npy", q)
    src = Path(jtfne.__file__).resolve().parent.parent / "SOURCE.txt"  # beside the jaxfne package dir
    rec = {
        "experiment": "E2 stack, first pass (unsealed; owner rulings 2026-11-09)",
        "layout": lay, "units": names, "depth_rel_L4": depth,
        "seed": seed, "T_s": T_s, "dt_ms": c0.DT_MS, "p_inter": p_inter, "k_inter": cs.K_INTER if p_inter is None else None,
        "rho": rho, "sizes": sizes, "edges": cs.edge_table(model), "tau_sst_e_ms": tau_sst_e, "tau_pv_e_ms": tau_pv_e, "delay_pv_e_ms": delay_pv_e, "modifiers": mods, "p_local": p_local,
        "triple_drive": tdrive,  # declared (area, layer, cell_type, drive) entries, pA; None when no ipv/isom
        "g_columns": [list(c) for c in gcols], "g_reversal_mV": grev.tolist(), "g_tau_ms": gtau.tolist(),
        "lfp_proxy": f"|g_ampa (V-0)| + |g_gaba (V+80)| onto E cells per module, V fixed {V_REF_MV} mV, recurrent only",
        "wall_s": {"construct": t_construct, "simulate": t_sim, "total": time.time() - t0},
        "jaxfne_version": jtfne.__version__, "jaxfne_file": str(jtfne.__file__),
        "edge_delivery": os.environ.get("JAXFNE_EDGE_DELIVERY") or "default",
        "jaxfne_git_sha": subprocess.run(["git", "-C", str(Path(jtfne.__file__).resolve().parent), "rev-parse", "HEAD"],
                                         capture_output=True, text=True).stdout.strip() or None,
        "jax_devices": [str(x) for x in jax.devices()], "git_sha": sha,
        "git_dirty": bool(git_st.stdout.strip()) if git_st.returncode == 0 else None,  # None: git failed, unknown
        "jaxfne_source": src.read_text(encoding="utf-8") if src.is_file() else None,
    }
    if eph1_rec is not None:
        rec["eph1"] = eph1_rec
    if pulse_rec is not None:
        rec["eph1_pulse"] = pulse_rec
    (OUT / f"{tag}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("seed", "T_s", "wall_s", "jaxfne_version")}))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) not in (3, 4):
        raise SystemExit(__doc__)
    main(int(a[0]), float(a[1]), a[2], a[3] if len(a) == 4 else "e2_3unit")
