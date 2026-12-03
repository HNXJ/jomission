"""EPH-1 supplementary pulse-versus-sham recovery (docs/laminar_motif/EPH1_GDSS_PULSE_SHAM_DRAFT_2026-12-03.md).

Usage:
  python scripts/eph1_pulse_sham.py        -> results/laminar_e2/eph1_pulse_sham.json

Runs after the sealed EPH-1 summary (eph1_summary.json present, no STOP); reads only existing runs. Never enters
H06, a label or a STOP. Every estimator rule and constant comes from jomission.laminar.eph1_readouts.

Output schema jomission.eph1_pulse_sham.v1:
  schema, arms {"0": "rec", "1": "a100"}, lb_censored_ms, convention_censored_ms,
  seeds {arm_key: {s: row}}; KINDS = "pulse" (pulsed run), "sham" (stationary twin); row =
    {"missing": {kind: cause | None}, "run_missing": {kind: "MAX_CENSORED"}, "first": {kind: VAL | None},
     "run": {kind: RVAL | None}, "area": {band: float} | None, "n_exc": {kind: int | None},
     "n_censored": {kind: int | None}, "censored_windows": {kind: [bool] * 10 | None}}
    VAL = {"ms", "censored", "lo", "hi"}; RVAL = {"ms" (None at MAX_CENSORED), "n_censored", "lo", "hi"}
    causes: "absent", "stop state", "no stationary reference" (pulse kind when its stationary twin is missing)
  first, run: {"delta_pulse", "d0", "d1", "delta_sham", "delta_p": CONTRAST, "bracket": BRACKET}
    CONTRAST = {"d": per-seed values (None if missing or censored), "n", "mean", "ci", "bounds": [lo, hi],
                "n_bounds" (seeds entering the bounds: every non-missing seed; a side is null when any of its
                per-seed bounds is infinite)}
    BRACKET = {"n", "between": [lo, hi]} | None: means of Delta_pulse and Delta_P over the seeds where Delta_pulse is
      complete (one seed set, so Delta_P = Delta_pulse + Delta_sham holds for the means)
  area: {band: CONTRAST of A(0) - A(1)} (never censored: its bounds equal its mean and n_bounds equals n)
  audit: {arm_key: {s: {kind: cause}}} (missing and run_missing causes; per-window censored flags are in the rows)
  ladder: [{"m", "n_exc", "stationary_false_excursions"}] copied from eph1_ladder_choice.json; these counts use the
    sealed whole-span references, not the leave-period-out references used here
  sealed_recovery (the sealed summary's "recovery" block, copied), interpretation (fixed text).
A term is censored when its latent bounds differ (lo != hi). A run median with at most MAX_CENSORED - 1 censored
pulses is exact: every uncensored value is at most PERIOD_MS - L_MS - STAY_MS < LB_MS, so the censored pulses are
the largest and the median's order statistics are uncensored. Infinite bounds are written as null.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from jomission.laminar import eph1_readouts as er  # noqa: E402

import eph1_analysis as an  # noqa: E402

ARMS = {"0": "rec", "1": "a100"}
KINDS = ("pulse", "sham")
BANDS = an.BANDS
CONV_MS = er.PERIOD_MS - er.L_MS  # sealed censoring convention, 530 ms
LB_MS = er.PERIOD_MS - er.L_MS - er.STAY_MS + er.DT_MS  # derived latent lower bound of a censored value
INTERPRETATION = ("Delta_pulse is an interaction on the observable scale, not evidence of physiological relaxation; "
                  "it is pulse-specific only if pulse and spontaneous recovery add. Under R_pulse = T + beta R_sham "
                  "with common beta in [0, 1] (assumed), Delta_T lies between Delta_pulse and Delta_P.")


# ---- estimator core (pure; tested with planted envelopes) -------------------------------------------------------

def lpo_refs(env_s: dict, t_ms: np.ndarray, onsets=er.ONSETS_MS) -> list[dict]:
    """Per window k and band: mean and SD (ddof 1) of the stationary envelope over [DISCARD_MS, T_END_MS) without
    [onset_k - BOXCAR_MS, onset_k + PERIOD_MS)."""
    base = (t_ms >= er.DISCARD_MS) & (t_ms < er.T_END_MS)
    out = []
    for on in onsets:
        m = base & ~((t_ms >= on - er.BOXCAR_MS) & (t_ms < on + er.PERIOD_MS))
        out.append({b: (float(env_s[b][m].mean()), float(env_s[b][m].std(ddof=1))) for b in env_s})
    return out


def pulse_values(envs: dict, refs: list[dict], t_ms: np.ndarray, onsets=er.ONSETS_MS) -> list[dict]:
    """Sealed per-pulse value (larger band value, censored if either band is) with window-specific references, and
    the latent bounds: a censored band lies in [LB_MS, inf)."""
    per = []
    for k, on in enumerate(onsets):
        nxt = onsets[k + 1] if k + 1 < len(onsets) else None
        b = {band: er.recovery_ms(envs[band], t_ms, on, *refs[k][band], next_ms=nxt) for band in envs}
        lo = max(LB_MS if v["censored"] else v["ms"] for v in b.values())
        hi = max(math.inf if v["censored"] else v["ms"] for v in b.values())
        per.append({"ms": max(v["ms"] for v in b.values()), "censored": any(v["censored"] for v in b.values()),
                    "excursion": any(v["excursion"] for v in b.values()), "lo": lo, "hi": hi})
    return per


def run_value(per: list[dict]) -> dict:
    """Sealed run rule (median over pulses, None at MAX_CENSORED) and its latent bounds (median is monotone)."""
    n_c = sum(p["censored"] for p in per)
    if n_c >= er.MAX_CENSORED:
        return {"ms": None, "n_censored": n_c, "lo": None, "hi": None}
    return {"ms": float(np.median([p["ms"] for p in per])), "n_censored": n_c,
            "lo": float(np.median([p["lo"] for p in per])), "hi": float(np.median([p["hi"] for p in per]))}


def area(env_p: np.ndarray, env_s: np.ndarray, t_ms: np.ndarray, sd: float, onset: float = er.ONSETS_MS[0]) -> float:
    """Counterfactual envelope difference of one window in reference-SD units, integrated in ms."""
    w = (t_ms >= onset + er.ARRIVAL_MS) & (t_ms <= onset + er.L_MS + er.EXC_TAIL_MS)
    return float(np.sum((env_p[w] - env_s[w]) / sd) * er.DT_MS)


def seed_core(env_s: dict | None, env_p: dict | None, t_ms: np.ndarray | None) -> dict:
    """One arm and seed. env_s None: nothing is computable; env_p None: sham values only."""
    none = {k: None for k in KINDS}
    row = {"missing": dict(none), "run_missing": {}, "first": dict(none), "run": dict(none), "area": None,
           "n_exc": dict(none), "n_censored": dict(none), "censored_windows": dict(none)}
    if env_s is None:
        return row
    refs = lpo_refs(env_s, t_ms)
    per = {"sham": pulse_values(env_s, refs, t_ms)}
    if env_p is not None:
        per["pulse"] = pulse_values(env_p, refs, t_ms)
        row["area"] = {b: area(env_p[b], env_s[b], t_ms, refs[0][b][1]) for b in env_s}
    for k, p in per.items():
        row["first"][k] = {f: p[0][f] for f in ("ms", "censored", "lo", "hi")}
        row["run"][k] = run_value(p)
        row["n_exc"][k] = sum(x["excursion"] for x in p)
        row["n_censored"][k] = sum(x["censored"] for x in p)
        row["censored_windows"][k] = [bool(x["censored"]) for x in p]
        if row["run"][k]["ms"] is None:
            row["run_missing"][k] = "MAX_CENSORED"
    return row


# ---- contrasts ----------------------------------------------------------------------------------------------------

def _summ(d: list, lo: list, hi: list) -> dict:
    f = [v for v in d if v is not None]
    out = {"d": d, "n": len(f), "mean": None, "ci": None}
    if len(f) >= 2:
        m, a, b = er.t_interval(f)
        out["mean"], out["ci"] = m, [a, b]
    elif len(f) == 1:
        out["mean"] = f[0]
    lb = [v for v in lo if v is not None]
    ub = [v for v in hi if v is not None]
    out["n_bounds"] = len(lb)
    out["bounds"] = [float(np.mean(lb)) if lb and np.all(np.isfinite(lb)) else None,
                     float(np.mean(ub)) if ub and np.all(np.isfinite(ub)) else None]
    return out


def _value(row: dict | None, level: str, kind: str) -> dict | None:
    x = ((row or {}).get(level) or {}).get(kind)
    return None if x is None or x["ms"] is None else x


def _term(rows0: dict, rows1: dict, s, level: str, signs: dict):
    """(value or None, lo, hi) of sum over (arm, kind) of sign * value for one seed; None value if any term is
    censored (lo != hi) or missing; lo/hi None if any term is missing."""
    v, lo, hi = 0.0, 0.0, 0.0
    cens = False
    for (arm, kind), sg in signs.items():
        x = _value((rows0 if arm == "0" else rows1).get(s), level, kind)
        if x is None:
            return None, None, None
        cens = cens or x["lo"] != x["hi"]
        v += sg * x["ms"]
        lo += sg * (x["lo"] if sg > 0 else x["hi"])
        hi += sg * (x["hi"] if sg > 0 else x["lo"])
    return (None if cens else v), lo, hi


SIGNS = {
    "delta_pulse": {("0", "pulse"): 1, ("0", "sham"): -1, ("1", "pulse"): -1, ("1", "sham"): 1},
    "d0": {("0", "pulse"): 1, ("0", "sham"): -1},
    "d1": {("1", "pulse"): 1, ("1", "sham"): -1},
    "delta_sham": {("0", "sham"): 1, ("1", "sham"): -1},
    "delta_p": {("0", "pulse"): 1, ("1", "pulse"): -1},
}


def contrasts(rows0: dict, rows1: dict, level: str, seeds=an.SEEDS) -> dict:
    out = {}
    for name, sg in SIGNS.items():
        t = [_term(rows0, rows1, s, level, sg) for s in seeds]
        out[name] = _summ([x[0] for x in t], [x[1] for x in t], [x[2] for x in t])
    pairs = [(a, b) for a, b in zip(out["delta_pulse"]["d"], out["delta_p"]["d"]) if a is not None]
    out["bracket"] = ({"n": len(pairs), "between": sorted([float(np.mean([a for a, _ in pairs])),
                                                          float(np.mean([b for _, b in pairs]))])}
                      if pairs else None)
    return out


def area_contrast(rows0: dict, rows1: dict, band: str, seeds=an.SEEDS) -> dict:
    d = []
    for s in seeds:
        a0, a1 = (rows0.get(s) or {}).get("area"), (rows1.get(s) or {}).get("area")
        d.append(a0[band] - a1[band] if a0 is not None and a1 is not None else None)
    return _summ(d, d, d)


# ---- inputs -------------------------------------------------------------------------------------------------------

def _cause(tag: str, rd: Path) -> str | None:
    if not an.exists(tag, rd):
        return "absent"
    return "stop state" if an.stopped(tag, rd) else None


def seed_row(arm: str, s: int, rd: Path) -> dict:
    st, pt = an.tag(arm, s), an.tag(arm, s, pulsed=True)
    cause = {"sham": _cause(st, rd), "pulse": _cause(pt, rd)}
    if cause["sham"] is not None:
        row = seed_core(None, None, None)
        row["missing"] = {"sham": cause["sham"], "pulse": cause["pulse"] or "no stationary reference"}
        return row
    xs, ts = an.x_unit(st, rd)
    env_s = {b: er.envelope(xs, er.BANDS_HZ[b]) for b in BANDS}
    env_p = None
    if cause["pulse"] is None:
        xp, tp = an.x_unit(pt, rd)
        if xs.size != xp.size or not np.array_equal(ts, tp):
            raise ValueError(f"{st} / {pt}: time bases differ")
        env_p = {b: er.envelope(xp, er.BANDS_HZ[b]) for b in BANDS}
    row = seed_core(env_s, env_p, ts)
    row["missing"] = cause
    return row


def audit(rows: dict) -> dict:
    out = {}
    for k, r in rows.items():
        a = {}
        for s, v in r.items():
            c = {kind: v["missing"].get(kind) or v["run_missing"].get(kind) for kind in KINDS}
            c = {kind: x for kind, x in c.items() if x}
            if c:
                a[str(s)] = c
        out[k] = a
    return out


def build(rows: dict, ladder: dict | None, summary: dict) -> dict:
    r0, r1 = rows["0"], rows["1"]
    res = {"schema": "jomission.eph1_pulse_sham.v1", "arms": ARMS, "lb_censored_ms": LB_MS,
           "convention_censored_ms": CONV_MS, "interpretation": INTERPRETATION,
           "seeds": {k: {str(s): v for s, v in r.items()} for k, r in rows.items()},
           "audit": audit(rows),
           "first": contrasts(r0, r1, "first"), "run": contrasts(r0, r1, "run"),
           "area": {b: area_contrast(r0, r1, b) for b in BANDS},
           "sealed_recovery": (summary or {}).get("recovery")}
    res["ladder"] = [{"m": st.get("m"), "n_exc": st.get("n_exc"),
                      "stationary_false_excursions": st.get("stationary_false_excursions")}
                     for st in (ladder or {}).get("steps", [])]
    return res


def _json_safe(x):
    if isinstance(x, float) and not math.isfinite(x):
        return None
    if isinstance(x, dict):
        return {k: _json_safe(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_json_safe(v) for v in x]
    return x


def main(rd: Path = an.E2) -> int:
    sp = rd / "eph1_summary.json"
    if not sp.is_file():
        print("precondition: eph1_summary.json missing (the sealed summary runs first)")
        return 2
    summary = json.loads(sp.read_text(encoding="utf-8"))
    if summary.get("stops"):
        print("precondition: the sealed summary carries a STOP")
        return 2
    lp = rd / "eph1_ladder_choice.json"
    ladder = json.loads(lp.read_text(encoding="utf-8")) if lp.is_file() else None
    rows = {k: {s: seed_row(arm, s, rd) for s in an.SEEDS} for k, arm in ARMS.items()}
    res = _json_safe(build(rows, ladder, summary))
    (rd / "eph1_pulse_sham.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
