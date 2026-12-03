"""EPH-1 stage drivers (docs/laminar_motif/SEAL_EPH1.md, "Scoring and drivers"; spec rev 13 section 5).

Usage:
  python scripts/eph1_analysis.py ladder              stage C: twin checks, ladder choice -> eph1_ladder_choice.json
  python scripts/eph1_analysis.py recovery ARM        stage D (ARM rec = the off arm) and F: twin checks, recovery
                                                      -> eph1_recovery_<ARM>.json; rec also -> eph1_off_recovery.json
  python scripts/eph1_analysis.py summary             H06 on r_proto, qualifiers, recovery rule, descriptive readouts
                                                      -> eph1_summary.json
Every rule and constant comes from jomission.laminar.eph1_readouts or the spec; none is chosen here. A STOP is
written to the output and the exit code is 1; a missing precondition exits 2.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import e2_motif_figure as mf  # noqa: E402
import e2_scorer as sc  # noqa: E402
import e2_t8a as t8a  # noqa: E402
from e2_mid_gamma import band_means  # noqa: E402
from jomission.laminar import eph1 as ep  # noqa: E402
from jomission.laminar import eph1_readouts as er  # noqa: E402

from eph1_stage_a import provenance as _provenance  # noqa: E402

E2 = ROOT / "results" / "laminar_e2"
SEEDS = tuple(range(1, 11))
LADDER = (1.1, 1.2, 1.35, 1.5, 1.75, 2.0, 2.5, 3.0)  # spec section 5, as scripts/run_eph1.sh
LADDER_SEED = 21
STAT_ARMS = ("a025", "a050", "a075", "a100", "a300", "local", "ipos", "ineg", "open")  # vs off
PULSE_ARMS = ("rec", "a025", "a050", "a075", "a100", "a300", "local", "ipos", "ineg")
BANDS = tuple(er.BANDS_HZ)  # ("ab", "gamma")


def tag(arm: str, s: int, pulsed: bool = False) -> str:
    return f"{'eph1p' if pulsed else 'eph1'}_{arm}_n4000_s{s}_T8"


def ladder_tag(m: float) -> str:
    return f"eph1lad_m{str(m).replace('.', 'p')}_rec_n4000_s{LADDER_SEED}_T8"


def exists(t: str, rd: Path) -> bool:
    return (rd / f"{t}.json").is_file() and (rd / f"{t}.npz").is_file()


def record(t: str, rd: Path) -> dict:
    return json.loads((rd / f"{t}.json").read_text(encoding="utf-8"))


def e_rates(t: str, rd: Path) -> dict:
    r, z = record(t, rd), np.load(rd / f"{t}.npz")
    keys = [str(k) for k in z["block_keys"]]
    return {u: er.unit_rate_hz(z["counts"][:, keys.index(f"{u}_E")], int(r["sizes"][u]["E"])) for u in er.MODULES}


def provenance(t: str, rd: Path) -> list[str]:
    """Stage A provenance (41beee6, event, clean tree) of one run; any failure is a STOP of the stage."""
    return _provenance(t, rd)


def stopped(t: str, rd: Path) -> bool:
    return bool(er.is_stop_state(e_rates(t, rd)))


def unit_counts(t: str, rd: Path, u: str) -> tuple[np.ndarray, int]:
    r, z = record(t, rd), np.load(rd / f"{t}.npz")
    keys = [str(k) for k in z["block_keys"]]
    return z["counts"][:, keys.index(f"{u}_E")].astype(np.float64), int(r["sizes"][u]["E"])


def x_unit(t: str, rd: Path, u: str = "S") -> tuple[np.ndarray, np.ndarray]:
    """The unit's column of the RWS proxy (scripts/e2_motif_figure.py rws) at dt and its timestamps (rws_time_ms)."""
    r, z = record(t, rd), np.load(rd / f"{t}.npz")
    units = list(r["units"])
    if float(r["dt_ms"]) != er.DT_MS:
        raise ValueError(f"{t}: dt {r['dt_ms']}")
    x = mf.rws(z["g_nS"].astype(np.float64), r["dt_ms"], r, units)[:, units.index(u)]
    return x, er.rws_time_ms(x.size)


def twin(stat: str, pert: str, rd: Path) -> dict:
    """scripts/eph1_twin_check.py on one pair; the JSON lands next to the runs as <pert>_twin.json."""
    out = rd / f"{pert}_twin.json"
    c = subprocess.run([sys.executable, str(ROOT / "scripts/eph1_twin_check.py"), stat, pert, str(out), str(rd)],
                       capture_output=True, text=True, cwd=ROOT)
    v = json.loads(out.read_text(encoding="utf-8"))["verdict"] if out.is_file() else {"ok": False}
    return {"rc": c.returncode, "ok": c.returncode == 0 and bool(v.get("ok")), "verdict": v,
            "stderr": c.stderr[-400:] if c.returncode else ""}


def check_pulse(t: str, rd: Path, m: float | None = None) -> None:
    p = record(t, rd).get("eph1_pulse") or {}
    if tuple(float(v) for v in p.get("onsets_ms", ())) != er.ONSETS_MS or float(p.get("l_ms", -1)) != er.L_MS:
        raise ValueError(f"{t}: pulse onsets or L differ from the spec")
    if m is not None and float(p.get("m", -1)) != m:
        raise ValueError(f"{t}: pulse m {p.get('m')} != {m}")


def recovery_pair(stat: str, pert: str, rd: Path) -> dict:
    """Spec section 5 recovery on x_S: references from the stationary run, the pulsed run's envelopes, the
    false-excursion count (run_recovery on the stationary run at the same onsets), first-pulse onset phase."""
    xs, ts = x_unit(stat, rd)
    xp, tp = x_unit(pert, rd)
    if xs.size != xp.size:
        raise ValueError(f"{stat} / {pert}: lengths differ")
    env_s = {b: er.envelope(xs, er.BANDS_HZ[b]) for b in BANDS}
    refs = {b: er.reference(env_s[b], ts) for b in BANDS}
    env_p = {b: er.envelope(xp, er.BANDS_HZ[b]) for b in BANDS}
    run = er.run_recovery(env_p, refs, tp)
    false = er.run_recovery(env_s, refs, ts)
    return {"scalar_ms": run["scalar_ms"], "n_censored": run["n_censored"], "n_no_excursion": run["n_no_excursion"],
            "n_exc": er.n_pulses_with_excursion(run), "pulses": run["pulses"],
            "reference": {b: list(refs[b]) for b in BANDS},
            "false_excursions": er.n_pulses_with_excursion(false),
            "onset_phase_rad": er.onset_phase(xs, ts)}


def d_pipe_ms() -> dict:
    """Delay from a unit impulse in x_S to the envelope peak, per band (spec: 61.7 and 50.5 ms)."""
    x = np.zeros(int(round(1000.0 / er.DT_MS)))
    k = 1000
    x[k] = 1.0
    return {b: float((np.argmax(er.envelope(x, er.BANDS_HZ[b])) - k) * er.DT_MS) for b in BANDS}


def write(out: Path, res: dict) -> None:
    out.write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8")


# ---- stage C ---------------------------------------------------------------------------------------------------

def ladder(rd: Path = E2) -> tuple[int, dict]:
    stat = tag("rec", LADDER_SEED)
    pert = [ladder_tag(m) for m in LADDER]
    missing = [t for t in [stat] + pert if not exists(t, rd)]
    if missing:
        return 2, {"precondition": f"missing runs {missing}"}
    res = {"schema": "jomission.eph1_ladder_choice.v1", "ladder": list(LADDER), "stationary": stat, "stops": []}
    res["stops"] += [f"provenance: {x} (STOP)" for t in [stat] + pert for x in provenance(t, rd)]
    ref_stop = stopped(stat, rd)
    res["stationary_stop_state"] = ref_stop
    res["stationary_E_rate_hz"] = e_rates(stat, rd)
    if ref_stop:
        res["stops"].append("seed-21 stationary run in a stop state (STOP)")
    c_s, n_s = unit_counts(stat, rd, "S")
    trace = c_s / (n_s * er.DT_MS / 1000.0)
    steps = []
    for m, t in zip(LADDER, pert):
        check_pulse(t, rd, m)
        tw = twin(stat, t, rd)
        if not tw["ok"]:  # twin check before any readout of the run
            res["stops"].append(f"twin check failed at m = {m} (STOP)")
            steps.append({"m": m, "tag": t, "twin_ok": False, "twin": tw["verdict"]})
            continue
        c_p, n_p = unit_counts(t, rd, "S")
        pr = er.pulse_window_rates(c_p, n_p)
        rec = recovery_pair(stat, t, rd)
        st = stopped(t, rd)
        steps.append({"m": m, "tag": t, "twin_ok": tw["ok"], "twin": tw["verdict"], "stop_state": st,
                      "z": er.ladder_z(pr, trace), "mean_rate_hz": float(pr.mean()), "pulse_rates_hz": pr.tolist(),
                      "n_exc": rec["n_exc"], "n_censored": rec["n_censored"], "scalar_ms": rec["scalar_ms"],
                      "stationary_false_excursions": rec.get("false_excursions")})
    res["steps"] = steps
    if res["stops"]:  # a twin or provenance STOP: no choice is computed
        i = None
    else:
        i = er.ladder_choice([s["z"] for s in steps], [s["mean_rate_hz"] for s in steps],
                             [s["n_exc"] for s in steps], [s["n_censored"] for s in steps],
                             [s["stop_state"] for s in steps], ref_stop)
    if i is None and not res["stops"]:
        res["stops"].append("no ladder step qualifies (STOP)")
    ok = i is not None and not res["stops"]
    res["chosen_index"] = i if ok else None
    res["chosen_m"] = LADDER[i] if ok else None
    return (0 if ok else 1), res


# ---- stages D and F --------------------------------------------------------------------------------------------

def recovery(arm: str, rd: Path = E2) -> tuple[int, dict]:
    if arm not in PULSE_ARMS:
        raise ValueError(f"arm {arm} has no pulsed runs")
    cp = rd / "eph1_ladder_choice.json"
    choice = json.loads(cp.read_text(encoding="utf-8")) if cp.is_file() else {}
    m, i = choice.get("chosen_m"), choice.get("chosen_index")
    if m is None or not isinstance(i, int) or not 0 <= i < len(LADDER) - 1 or LADDER[i] != m:
        return 2, {"precondition": "no valid ladder choice"}
    if arm != "rec":  # delta_rec is fixed before any alpha-arm recovery is read
        op = rd / "eph1_off_recovery.json"
        if not op.is_file() or json.loads(op.read_text(encoding="utf-8")).get("stops"):
            return 2, {"precondition": "eph1_off_recovery.json missing or with a STOP"}
    res = {"schema": "jomission.eph1_recovery.v1", "arm": arm, "m": m, "seeds": {}, "stops": []}
    for s in SEEDS:
        st, pt = tag(arm, s), tag(arm, s, pulsed=True)
        if not (exists(st, rd) and exists(pt, rd)):  # spec section 5: a missing seed (inconclusive, never a STOP)
            res["seeds"][s] = {"scalar_ms": None, "reason": "run missing"}
            continue
        prov = provenance(st, rd) + provenance(pt, rd)
        if prov:
            res["stops"] += [f"provenance: {x} (STOP)" for x in prov]
            res["seeds"][s] = {"scalar_ms": None, "reason": "provenance"}
            continue
        check_pulse(pt, rd, m)
        tw = twin(st, pt, rd)
        row = {"twin_ok": tw["ok"], "twin": tw["verdict"]}
        if not tw["ok"]:
            res["stops"].append(f"s{s}: twin check failed (STOP)")
            row["scalar_ms"] = None
            res["seeds"][s] = row
            continue
        row["stop_state"] = {"stationary": stopped(st, rd), "pulsed": stopped(pt, rd)}
        row.update(recovery_pair(st, pt, rd))
        if any(row["stop_state"].values()):  # reported, does not count
            row["scalar_uncounted_ms"], row["scalar_ms"] = row["scalar_ms"], None
            row["reason"] = "stop state"
        res["seeds"][s] = row
    res["scalars_ms"] = [res["seeds"][s]["scalar_ms"] for s in SEEDS]
    res["d_pipe_ms"] = d_pipe_ms()
    rc = 1 if res["stops"] else 0
    if arm == "rec":
        sc_ = res["scalars_ms"]
        if any(v is None for v in sc_):
            res["off_recovery"] = {"label": "inconclusive", "reason": "an off seed without a recovery scalar"}
        else:
            mean = float(np.mean(sc_))
            res["off_recovery"] = {"mean_ms": mean, "delta_rec_ms": 0.10 * mean}
            if mean == 0.0:
                res["stops"].append("off-arm mean recovery 0 ms (STOP)")
                rc = 1
    return rc, res


# ---- summary ---------------------------------------------------------------------------------------------------

def verdict(t: str, rd: Path) -> dict | None:
    p = rd / f"{t}_verdict.json"
    if not p.is_file():
        return None
    v = json.loads(p.read_text(encoding="utf-8"))
    return v if v.get("n_freq_used") == 150 else None


def diffs(a: dict, b: dict) -> list:
    """a[s] - b[s] per seed; None when either side is None."""
    return [a[s] - b[s] if a.get(s) is not None and b.get(s) is not None else None for s in SEEDS]


def paired(a: dict, b: dict) -> dict:
    """Descriptive paired difference a - b over SEEDS: mean and 95% t interval over the finite pairs, n."""
    d = [a.get(s) - b.get(s) if a.get(s) is not None and b.get(s) is not None else None for s in SEEDS]
    f = [v for v in d if v is not None and np.isfinite(v)]
    out = {"d": d, "n": len(f)}
    if len(f) >= 2:
        out["mean"], lo, hi = er.t_interval(f)
        out["ci"] = [lo, hi]
    return out


def e_axis(t: str, rd: Path) -> np.ndarray:
    r = record(t, rd)
    q = np.load(rd / f"{t}_q.npy")
    return ep.e_axis(q, np.asarray(r["eph1"]["e_mV_per_mm_per_pA"]), bool(r["eph1"].get("local_only")))


def summary(rd: Path = E2) -> tuple[int, dict]:
    pre = []
    for f in ("eph1_stage_a.json", "eph1_stage_b.json"):
        p = rd / f
        if not p.is_file() or json.loads(p.read_text(encoding="utf-8")).get("pass") is not True:
            pre.append(f"{f} not passed")
    for f in ("eph1_recovery_rec.json", "eph1_recovery_a100.json"):
        if not (rd / f).is_file():
            pre.append(f"{f} missing")
    if pre:
        return 2, {"precondition": pre}
    arms = ("off",) + STAT_ARMS
    stop, rates, scored = {}, {}, {}
    for a in arms:
        stop[a], rates[a], scored[a] = {}, {}, {}
        for s in SEEDS:
            t = tag(a, s)
            if not exists(t, rd):
                stop[a][s] = None
                continue
            rates[a][s] = e_rates(t, rd)
            stop[a][s] = bool(er.is_stop_state(rates[a][s]))
            scored[a][s] = None if stop[a][s] else verdict(t, rd)
    donor_stop = {s: (stopped(tag("donor", s + 10), rd) if exists(tag("donor", s + 10), rd) else None) for s in SEEDS}
    for s in SEEDS:  # a donor stop makes the open-loop pair missing in every readout
        if donor_stop[s] is not False and s in scored["open"]:
            scored["open"][s] = None
    if any(stop["off"][s] is not False for s in SEEDS):
        return 1, {"stops": ["off run missing or in a stop state (STOP)"], "stop_states": stop}
    prov = [x for a in arms for s in SEEDS if stop[a][s] is not None for x in provenance(tag(a, s), rd)]
    prov += [x for s in SEEDS if donor_stop[s] is not None for x in provenance(tag("donor", s + 10), rd)]

    def metric(a: str, key: str) -> dict:
        out = {}
        for s in SEEDS:
            v = scored[a].get(s)
            if a == "open" and donor_stop[s] is not False:
                v = None  # a donor stop makes the open-loop pair missing
            out[s] = None if v is None else float(v[key])
        return out

    rp = {a: metric(a, "r_proto") for a in arms}
    res = {"schema": "jomission.eph1_summary.v1", "stop_states": stop, "donor_stop_states": donor_stop,
           "E_rate_hz": rates, "stops": [f"provenance: {x} (STOP)" for x in prov]}
    d = diffs(rp["a100"], rp["off"])  # an unscored or n_freq_used != 150 run on either side is a missing seed
    h06 = er.classify(d, er.DELTA)
    n_a100_stop = sum(bool(stop["a100"][s]) for s in SEEDS)
    if n_a100_stop:
        h06 = {"label": "inconclusive", "reason": "stop state in the alpha = 1 arm", "n_stop": n_a100_stop,
               "stop_rates_hz": {s: rates["a100"][s] for s in SEEDS if stop["a100"][s]}}
    h06["d"] = d
    res["H06"] = h06
    quals = {}
    if h06["label"] in ("enhances", "disrupts"):
        sign = 1 if h06["label"] == "enhances" else -1
        for name, ctrl in (("feedback-specific", "open"), ("inter-laminar", "local")):
            dc = diffs(rp["a100"], rp[ctrl])
            quals[name] = {"control": ctrl, "d": dc, "state": er.qualifier(sign, dc)}
        held = [k for k, v in quals.items() if v["state"] == "held"]
        quals["outcome"] = "unqualified" if not held else "qualified: " + ", ".join(held)
    res["qualifiers"] = quals
    res["local_vs_off"] = paired(rp["local"], rp["off"])
    res["open_vs_off"] = paired(rp["open"], rp["off"])
    recs = {a: json.loads(p.read_text(encoding="utf-8")) for a in PULSE_ARMS
            if (p := rd / f"eph1_recovery_{a}.json").is_file()}
    for a, r in recs.items():  # a twin STOP in any recovery file is a STOP here, not a missing scalar
        res["stops"] += [f"recovery {a}: {x}" for x in r.get("stops", [])]
    rec_off, rec_a1 = recs["rec"], recs["a100"]
    res["recovery"] = er.classify_recovery(rec_off["scalars_ms"], rec_a1["scalars_ms"])
    res["recovery"]["d_pipe_ms"] = rec_off["d_pipe_ms"]
    if res["recovery"]["label"] == "STOP":
        res["stops"].append("off-arm mean recovery 0 ms (STOP)")
    off_s = dict(zip(SEEDS, rec_off["scalars_ms"]))
    res["recovery_descriptive"] = {  # per arm: off minus arm scalar (paired), pulse vs false excursions per seed
        a: {"off_minus_arm_ms": paired(off_s, dict(zip(SEEDS, r["scalars_ms"]))) if a != "rec" else None,
            "n_exc": [r["seeds"].get(str(s), r["seeds"].get(s, {})).get("n_exc") for s in SEEDS],
            "false_excursions": [r["seeds"].get(str(s), r["seeds"].get(s, {})).get("false_excursions")
                                 for s in SEEDS]}
        for a, r in recs.items()}
    res["descriptive"] = descriptive(rd, arms, scored, rp, stop, donor_stop)
    return (1 if res["stops"] else 0), res


def descriptive(rd: Path, arms, scored, rp, stop, donor_stop) -> dict:
    """Spec section 5 descriptive readouts, per arm vs off: paired mean and 95% t interval, no label."""
    out = {"dose_response_r_proto": {a: paired(rp[a], rp["off"]) for a in arms if a != "off"}}
    for key in ("r_ab", "r_gm", "r_ab_manuscript", "r_gm_manuscript"):
        v = {a: {s: (None if scored[a].get(s) is None else float(scored[a][s][key])) for s in SEEDS} for a in arms}
        out[key] = {a: paired(v[a], v["off"]) for a in arms if a != "off"}
    out["crossing_2se"] = {a: [None if scored[a].get(s) is None else bool(scored[a][s]["crossing_2se"])
                               for s in SEEDS] for a in arms}
    ok = {a: [s for s in SEEDS if scored[a].get(s) is not None
              and (a != "open" or donor_stop[s] is False)] for a in arms}
    rate = {a: {u: {s: None for s in SEEDS} for u in er.MODULES} for a in arms}
    for a in arms:
        for s in ok[a]:
            for u, v in e_rates(tag(a, s), rd).items():
                rate[a][u][s] = v
    out["E_rate_hz"] = {a: {u: paired(rate[a][u], rate["off"][u]) for u in er.MODULES} for a in arms if a != "off"}
    power, mid, t8 = {}, {}, {}
    for a in arms:
        power[a] = {k: {u: {s: None for s in SEEDS} for u in er.MODULES} for k in ("unit_power_ab", "unit_power_gamma")}
        mid[a] = {}
        for s in ok[a]:
            mo = json.loads((rd / f"{tag(a, s)}_motif.json").read_text(encoding="utf-8"))["sum_over_cells"]
            for k in power[a]:
                for u in er.MODULES:
                    power[a][k][u][s] = float(mo[k][u])
            _, S, K = sc.unit_spectra(tag(a, s), er.DISCARD_MS / 1000.0, rd)
            mid[a][s] = band_means(sc.rp_map(S.mean(axis=0), K))
    out["band_power"] = {a: {k: {u: paired(power[a][k][u], power["off"][k][u]) for u in er.MODULES}
                             for k in power[a]} for a in arms if a != "off"}
    bands_mid = next((list(v.keys()) for m_ in mid.values() for v in m_.values()), [])
    out["mid_gamma"] = {a: {b: paired({s: mid[a].get(s, {}).get(b) for s in SEEDS},
                                      {s: mid["off"].get(s, {}).get(b) for s in SEEDS}) for b in bands_mid}
                        for a in arms if a != "off"}
    for a in arms:  # T8B decomposition and coherence (scripts/e2_t8a.py per_seed), a gain against same-seed off
        if a == "off":
            continue
        t8[a] = {}
        for s in ok[a]:
            if s not in ok["off"]:
                continue
            xo, dto, disc, uo, K, no = t8a.load_x(tag("off", s), rd)
            xa, dta, disca, ua, _, na = t8a.load_x(tag(a, s), rd)
            if uo != list(er.MODULES) or ua != uo or disc != disca:
                raise ValueError(f"{a} s{s}: units or discard differ")
            t8[a][s] = t8a.per_seed(t8a.spectra(xo, dto, disc), t8a.spectra(xa, dta, disca), K, no, na)
    out["t8b_decomposition"] = t8
    zero = {s: 0.0 for s in SEEDS}
    out["t8b_summary"] = {  # per arm over seeds: log a_u and e_X (mean, 95% t interval, n), no label
        a: {"log_a": {u: paired({s: float(np.log(v["a"][i])) for s, v in t8[a].items()}, zero)
                      for i, u in enumerate(er.MODULES)},
            "e": {X: paired({s: v["e"][X] for s, v in t8[a].items()}, zero) for X in ("r_ab", "r_gm", "G")}}
        for a in t8}
    plv = {}
    for a in arms:  # off reads the field of its bitwise twin, the record-only run (stage A)
        src = "rec" if a == "off" else a
        plv[a] = {u: {b: {s: None for s in SEEDS} for b in BANDS} for u in er.MODULES}
        for s in ok[a]:
            E = e_axis(tag(src, s), rd)
            for i, u in enumerate(er.MODULES):
                c, _ = unit_counts(tag(a, s), rd, u)
                for b in BANDS:
                    plv[a][u][b][s] = er.plv(c, E[:, i], er.BANDS_HZ[b])
    out["plv"] = {a: {u: {b: paired(plv[a][u][b], plv["off"][u][b]) for b in BANDS} for u in er.MODULES}
                  for a in arms if a != "off"}
    if "open" in arms:  # open loop: the field its cells feel is the donor's replayed one; reported beside its own
        pr = {u: {b: {s: None for s in SEEDS} for b in BANDS} for u in er.MODULES}
        for s in ok["open"]:
            E = e_axis(tag("donor", s + 10), rd)
            for i, u in enumerate(er.MODULES):
                c, _ = unit_counts(tag("open", s), rd, u)
                for b in BANDS:
                    pr[u][b][s] = er.plv(c, E[:, i], er.BANDS_HZ[b])
        out["plv_open_to_replayed_field"] = {u: {b: paired(pr[u][b], plv["off"][u][b]) for b in BANDS}
                                             for u in er.MODULES}
        out["plv_open_to_replayed_field"]["note"] = ("open-loop counts vs the donor's replayed field, minus off counts "
                                                     "vs off's own (record-only) field: two different fields")
    out["donor_vs_host_E_axis"] = donor_host(rd, ok["open"])
    return out


def donor_host(rd: Path, open_seeds) -> dict:
    """Donor-vs-host E_axis mean, SD (2-8 s) and band peak per open-loop pair. The open run's q is the donor's replayed
    q (JaxFNE replay), so the host field is the host seed's own alpha = 1 closed-loop run."""
    pairs = {}
    for s in open_seeds:
        dn, hs = tag("donor", s + 10), tag("a100", s)
        if not (exists(dn, rd) and exists(hs, rd)):
            continue
        Ed, Eh = e_axis(dn, rd), e_axis(hs, rd)
        k0 = int(round(er.DISCARD_MS / er.DT_MS))
        pairs[s] = {u: {k: {"mean": float(E[k0:, i].mean()), "sd": float(E[k0:, i].std(ddof=1)),
                            "peak_hz": {b: er.band_peak_hz(E[:, i], er.BANDS_HZ[b]) for b in BANDS}}
                        for k, E in (("donor", Ed), ("host", Eh))}
                    for i, u in enumerate(er.MODULES)}
    return pairs


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("ladder", "recovery", "summary"):
        raise SystemExit(__doc__)
    if argv[0] == "ladder":
        rc, res = ladder()
        out = E2 / "eph1_ladder_choice.json"
    elif argv[0] == "recovery":
        if len(argv) != 2:
            raise SystemExit(__doc__)
        rc, res = recovery(argv[1])
        out = E2 / f"eph1_recovery_{argv[1]}.json"
        if argv[1] == "rec" and rc != 2:
            write(E2 / "eph1_off_recovery.json", {k: res.get(k) for k in ("scalars_ms", "off_recovery", "d_pipe_ms",
                                                                           "stops", "m")})
    else:
        rc, res = summary()
        out = E2 / "eph1_summary.json"
    if rc == 2:
        print("PRECONDITION", res["precondition"])
        return 2
    write(out, res)
    print("STOP" if rc else "ok", res.get("stops", []), out)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
