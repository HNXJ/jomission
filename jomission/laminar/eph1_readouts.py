"""EPH-1 readouts and decision rules (spec docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md, section 5).

Pure functions on arrays; run loading lives in the scripts. Times in ms, sample period DT_MS, filters at FS_HZ.
Every function here is tested on a planted case in tests/test_eph1_readouts.py before the seal.
"""
from __future__ import annotations

import numpy as np
from scipy import stats
from scipy.signal import butter, hilbert, sosfilt, sosfiltfilt

DT_MS = 0.1
FS_HZ = 1000.0 / DT_MS
DISCARD_MS = 2000.0
T_END_MS = 8000.0
BANDS_HZ = {"ab": (10.0, 30.0), "gamma": (50.0, 150.0)}
BOXCAR_MS = 50.0
STAY_MS = 30.0
EXC_TAIL_MS = 200.0
N_SD = 2.0
L_MS = 20.0
ONSETS_MS = tuple(2500.0 + 550.0 * k for k in range(10))
PERIOD_MS = 550.0
MAX_CENSORED = 5  # a run with this many censored pulses or more has no recovery scalar
DELTA = 0.05
ARRIVAL_MS = 8.0  # earliest x_S sample a pulse can reach: 2 ms drive delay + 6 ms RWS timestamp shift (DERIVED)
LADDER_MARGIN = 1.05  # non-saturation: next step's mean pulse-window rate at least 5% higher
LADDER_MIN_EXC = 5  # chosen step: at least this many of the 10 pulses with an excursion in some band
PHASE_LEAD_MS = 200.0  # zero-phase edge error <= 0.1 rad at 12-28 Hz here, up to 0.6 rad at 50 ms (planted cosine)
PHASE_SEG_MS = 1000.0


def _sos(band):
    return butter(4, band, "bandpass", fs=FS_HZ, output="sos")


# ---- stationary readouts ------------------------------------------------------------------------------------------

def unit_rate_hz(counts: np.ndarray, n_cells: int, dt_ms: float = DT_MS, discard_ms: float = DISCARD_MS) -> float:
    """Mean rate per cell over [discard, end): spikes summed / (n_cells x duration in s)."""
    k0 = int(round(discard_ms / dt_ms))
    c = np.asarray(counts)[k0:]
    return float(c.sum() / (n_cells * c.size * dt_ms / 1000.0))


def plv(counts: np.ndarray, x: np.ndarray, band, dt_ms: float = DT_MS, discard_ms: float = DISCARD_MS) -> float:
    """Phase locking of a pooled spike train (counts per step) to x: zero-phase band-pass over the whole trace,
    Hilbert phase, then |sum_t c_t exp(i phi_t)| / sum_t c_t over t >= discard. NaN with no spikes."""
    if dt_ms != DT_MS:
        raise ValueError("filters are declared at fs 10 kHz")
    phi = np.angle(hilbert(sosfiltfilt(_sos(band), np.asarray(x, dtype=np.float64))))
    k0 = int(round(discard_ms / dt_ms))
    c = np.asarray(counts, dtype=np.float64)[k0:]
    if c.sum() == 0:
        return float("nan")
    return float(np.abs((c * np.exp(1j * phi[k0:])).sum()) / c.sum())


# ---- perturbation: envelope and recovery --------------------------------------------------------------------------

def envelope(x: np.ndarray, band, dt_ms: float = DT_MS) -> np.ndarray:
    """Causal band-power envelope: sosfilt from zero state, squared, causal BOXCAR_MS mean (first samples average
    over what exists)."""
    y = sosfilt(_sos(band), np.asarray(x, dtype=np.float64)) ** 2
    w = int(round(BOXCAR_MS / dt_ms))
    cs = np.concatenate([[0.0], np.cumsum(y)])
    i = np.arange(1, y.size + 1)
    lo = np.maximum(i - w, 0)
    return (cs[i] - cs[lo]) / (i - lo)


def reference(env: np.ndarray, t_ms: np.ndarray) -> tuple[float, float]:
    """Mean and SD (ddof 1) of a stationary-run envelope over [DISCARD_MS, T_END_MS)."""
    m = (t_ms >= DISCARD_MS) & (t_ms < T_END_MS)
    return float(env[m].mean()), float(env[m].std(ddof=1))


def recovery_ms(env: np.ndarray, t_ms: np.ndarray, onset_ms: float, mean: float, sd: float,
                l_ms: float = L_MS, next_ms: float | None = None) -> dict:
    """One pulse, one band. t_ms[i] is the timestamp of env[i] (the caller applies the RWS shift).

    Excursion: |env - mean| > N_SD sd somewhere in [onset + ARRIVAL_MS, offset + EXC_TAIL_MS] (no earlier sample can
    carry the pulse); t_peak = argmax |env - mean| there.
    Recovery: offset -> start of the first STAY_MS stay inside mean +- N_SD sd beginning at or after
    max(t_peak, offset). No excursion -> 0 ms. Stay not complete by cap = (next onset or T_END_MS) - offset is
    censored at PERIOD_MS - l_ms."""
    off = onset_ms + l_ms
    cap_t = next_ms if next_ms is not None else T_END_MS
    cens = PERIOD_MS - l_ms
    dev = np.abs(env - mean)
    win = (t_ms >= onset_ms + ARRIVAL_MS) & (t_ms <= off + EXC_TAIL_MS)
    if not np.any(dev[win] > N_SD * sd):
        return {"ms": 0.0, "censored": False, "excursion": False}
    iw = np.flatnonzero(win)
    t_peak = t_ms[iw[np.argmax(dev[iw])]]
    inside = dev <= N_SD * sd
    n_stay = int(round(STAY_MS / DT_MS))
    start = max(t_peak, off)
    cand = np.flatnonzero((t_ms >= start) & (t_ms < cap_t))
    run = 0
    for i in cand:
        run = run + 1 if inside[i] else 0
        if run == n_stay:
            t0 = t_ms[i - n_stay + 1]
            return {"ms": float(t0 - off), "censored": False, "excursion": True}
    return {"ms": float(cens), "censored": True, "excursion": True}


def run_recovery(envs: dict, refs: dict, t_ms: np.ndarray, onsets=ONSETS_MS, l_ms: float = L_MS) -> dict:
    """envs, refs keyed by band. Per pulse the larger band value (censored if either is); per run the median over
    pulses, None when MAX_CENSORED or more pulses are censored."""
    per = []
    for k, on in enumerate(onsets):
        nxt = onsets[k + 1] if k + 1 < len(onsets) else None
        b = {band: recovery_ms(envs[band], t_ms, on, *refs[band], l_ms=l_ms, next_ms=nxt) for band in envs}
        per.append({"bands": b, "ms": max(v["ms"] for v in b.values()),
                    "censored": any(v["censored"] for v in b.values())})
    n_c = sum(p["censored"] for p in per)
    scalar = None if n_c >= MAX_CENSORED else float(np.median([p["ms"] for p in per]))
    return {"pulses": per, "n_censored": n_c, "scalar_ms": scalar,
            "n_no_excursion": {band: sum(not p["bands"][band]["excursion"] for p in per) for band in envs}}


# ---- pulse ladder ------------------------------------------------------------------------------------------------

DRIVE_DELAY_MS = 2.0  # caminos_e0.DELAY_MS, the Poisson drive delay


def pulse_window_rates(counts: np.ndarray, n_cells: int, onsets=ONSETS_MS, l_ms: float = L_MS,
                       dt_ms: float = DT_MS) -> np.ndarray:
    """Per-pulse rate per cell (Hz) of a pooled count trace over the drive window [onset + DRIVE_DELAY_MS, + L)."""
    c = np.asarray(counts, dtype=np.float64)
    n = int(round(l_ms / dt_ms))
    out = []
    for on in onsets:
        k = int(round((on + DRIVE_DELAY_MS) / dt_ms))
        out.append(c[k:k + n].sum() / (n_cells * n * dt_ms / 1000.0))
    return np.asarray(out)


def ladder_z(pulse_rates: np.ndarray, rate_trace: np.ndarray, l_ms: float = L_MS, dt_ms: float = DT_MS) -> float:
    """z = (mean pulse-window rate - mean of floor(6000/L) non-overlapping L windows of the stationary trace over
    2-8 s) / SD of those windows (ddof 1). rate_trace sampled at dt_ms from t = 0."""
    n = int(round(l_ms / dt_ms))
    k0 = int(round(DISCARD_MS / dt_ms))
    nw = int((T_END_MS - DISCARD_MS) // l_ms)
    w = np.asarray(rate_trace, dtype=np.float64)[k0:k0 + nw * n].reshape(nw, n).mean(axis=1)
    return float((np.mean(pulse_rates) - w.mean()) / w.std(ddof=1))


def ladder_choice(z: list[float], mean_rate: list[float], n_exc: list[int]) -> int | None:
    """Index of the smallest step with z >= 3, at least LADDER_MIN_EXC of its pulses with an excursion (n_exc, per
    run_recovery), and a next step whose mean pulse-window rate is >= LADDER_MARGIN x its own (not saturated); None
    (STOP) when no step qualifies. The last step has no next step and cannot be chosen."""
    for i in range(len(z) - 1):
        if z[i] >= 3.0 and n_exc[i] >= LADDER_MIN_EXC and mean_rate[i + 1] >= LADDER_MARGIN * mean_rate[i]:
            return i
    return None


def n_pulses_with_excursion(run: dict) -> int:
    """Pulses of a run_recovery result with an excursion in at least one band."""
    return sum(any(b["excursion"] for b in p["bands"].values()) for p in run["pulses"])


def onset_phase(x: np.ndarray, t_ms: np.ndarray, onset_ms: float, band=BANDS_HZ["ab"]) -> float:
    """Covariate: phase (rad) of x at onset - PHASE_LEAD_MS, from sosfiltfilt + Hilbert on the PHASE_SEG_MS segment of
    x whose timestamps end at onset (samples with t < onset). t_ms[i] is the timestamp of x[i]."""
    seg = (t_ms >= onset_ms - PHASE_SEG_MS) & (t_ms < onset_ms)
    xs, ts = np.asarray(x, dtype=np.float64)[seg], t_ms[seg]
    phi = np.angle(hilbert(sosfiltfilt(_sos(band), xs)))
    return float(phi[int(np.argmin(np.abs(ts - (onset_ms - PHASE_LEAD_MS))))])


# ---- decision rules ----------------------------------------------------------------------------------------------

def t_interval(d, level: float = 0.95) -> tuple[float, float, float]:
    """Paired mean difference and its two-sided t interval (n - 1 df)."""
    d = np.asarray(d, dtype=np.float64)
    if d.size < 2 or not np.all(np.isfinite(d)):
        raise ValueError("needs >= 2 finite paired differences")
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(d.size)
    h = stats.t.ppf(0.5 + level / 2, d.size - 1) * se
    return float(m), float(m - h), float(m + h)


def classify(d, delta: float, labels=("enhances", "disrupts", "no change", "inconclusive")) -> dict:
    """Interval above +delta -> labels[0]; below -delta -> labels[1]; inside +-delta -> labels[2]; else labels[3].
    A missing seed (None or NaN in d) makes the arm inconclusive."""
    if any(v is None or not np.isfinite(v) for v in d):
        return {"label": labels[3], "reason": "missing seed"}
    m, lo, hi = t_interval(d)
    if lo > delta:
        lab = labels[0]
    elif hi < -delta:
        lab = labels[1]
    elif lo >= -delta and hi <= delta:
        lab = labels[2]
    else:
        lab = labels[3]
    return {"label": lab, "mean": m, "ci": [lo, hi], "n": len(d), "delta": delta}


def classify_recovery(rec_off: list, rec_a1: list) -> dict:
    """Effect = off minus alpha 1 recovery scalar per seed; delta_rec = 0.10 x mean off scalar. Off mean 0 -> STOP."""
    if any(v is None for v in rec_off) or any(v is None for v in rec_a1):
        return {"label": "inconclusive", "reason": "missing recovery scalar"}
    m_off = float(np.mean(rec_off))
    if m_off == 0.0:
        return {"label": "STOP", "reason": "off-arm mean recovery 0 ms"}
    d = [a - b for a, b in zip(rec_off, rec_a1)]
    out = classify(d, 0.10 * m_off, labels=("shortens", "lengthens", "no change", "inconclusive"))
    out["delta_rec"] = 0.10 * m_off
    return out


def qualifier(d_main_sign: int, d_vs_control) -> str:
    """"held" when the 95% t interval of (alpha 1 minus control) excludes 0 on the side of the main effect
    (d_main_sign +1 enhances, -1 disrupts), "not held" otherwise; "inconclusive" when a seed is missing (None or NaN,
    e.g. a stop state in the control arm or its donor) or fewer than 2 pairs remain."""
    if d_main_sign not in (1, -1):
        raise ValueError("d_main_sign must be +1 or -1")
    if len(d_vs_control) < 2 or any(v is None or not np.isfinite(v) for v in d_vs_control):
        return "inconclusive"
    _, lo, hi = t_interval(d_vs_control)
    return "held" if (lo > 0 if d_main_sign > 0 else hi < 0) else "not held"


PC_SEEDS = tuple(range(1, 11))
PC_MIN_FREE = 3  # the interval route needs at least this many non-stop seeds


def stop_excess_p(k: int, n: int = len(PC_SEEDS)) -> float:
    """One-sided Fisher exact p for k of n alpha = 3 runs stopped against 0 of n off runs (hypergeometric tail
    C(n, k) / C(2n, k)); 1 for k = 0."""
    return float(stats.hypergeom.sf(k - 1, 2 * n, k, n)) if k > 0 else 1.0


def positive_control(log_a_a3: dict, stopped_a3: dict, stopped_off: dict, modules=("S", "M", "D")) -> dict:
    """alpha = 3 positive control (stationary, spec rev 10). Seeds PC_SEEDS, all required.

    log_a_a3[seed][u]: log a_u(alpha 3 vs same-seed off) (any value for a stopped seed); stopped_a3, stopped_off:
    seed -> stop state. An off stop state at any seed is a STOP of the lineage (no paired baseline). Two routes, one
    family of len(modules) + 1 tests at 0.05 (Bonferroni): stop excess, k alpha = 3 stops against 0 off stops, one-sided
    Fisher exact p <= 0.05 / (len(modules) + 1); interval, with at least PC_MIN_FREE non-stop seeds, the paired t
    interval of log a_u over the non-stop seeds at level 1 - 0.05 / (len(modules) + 1) excludes 0 for some module u.
    Passes by either route; a non-finite log a_u on a non-stop seed fails. Reports the acting module(s) and sign."""
    seeds = set(log_a_a3) | set(stopped_a3) | set(stopped_off)
    if seeds != set(PC_SEEDS) or set(log_a_a3) != set(PC_SEEDS):
        return {"pass": False, "reason": f"seeds must be exactly {PC_SEEDS}"}
    off_stop = sorted(s for s in PC_SEEDS if stopped_off.get(s, False))
    if off_stop:
        return {"pass": False, "stop": True, "reason": f"off-arm stop state at seeds {off_stop}"}
    stop = sorted(s for s in PC_SEEDS if stopped_a3.get(s, False))
    free = [s for s in PC_SEEDS if s not in stop]
    for s in free:
        if not all(np.isfinite(log_a_a3[s][u]) for u in modules):
            return {"pass": False, "reason": f"non-finite log a_u at seed {s}", "stop_seeds": stop}
    alpha = 0.05 / (len(modules) + 1)
    p_stop = stop_excess_p(len(stop))
    acting, ci = [], {}
    if len(free) >= PC_MIN_FREE:
        for u in modules:
            m, lo, hi = t_interval([log_a_a3[s][u] for s in free], level=1 - alpha)
            ci[u] = [m, lo, hi]
            if lo > 0 or hi < 0:
                acting.append((u, 1 if lo > 0 else -1))
    by_stop = p_stop <= alpha
    return {"pass": bool(acting) or by_stop, "by_stop_excess": by_stop, "p_stop_excess": p_stop, "acting": acting,
            "ci": ci, "alpha_per_test": alpha, "n_free": len(free), "stop_seeds": stop}
