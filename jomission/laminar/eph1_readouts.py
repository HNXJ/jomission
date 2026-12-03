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

    Excursion: |env - mean| > N_SD sd somewhere in [onset, offset + EXC_TAIL_MS]; t_peak = argmax |env - mean| there.
    Recovery: offset -> start of the first STAY_MS stay inside mean +- N_SD sd beginning at or after
    max(t_peak, offset). No excursion -> 0 ms. Stay not complete by cap = (next onset or T_END_MS) - offset is
    censored at PERIOD_MS - l_ms."""
    off = onset_ms + l_ms
    cap_t = next_ms if next_ms is not None else T_END_MS
    cens = PERIOD_MS - l_ms
    dev = np.abs(env - mean)
    win = (t_ms >= onset_ms) & (t_ms <= off + EXC_TAIL_MS)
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

def ladder_z(pulse_rates: np.ndarray, rate_trace: np.ndarray, l_ms: float = L_MS, dt_ms: float = DT_MS) -> float:
    """z = (mean pulse-window rate - mean of floor(6000/L) non-overlapping L windows of the stationary trace over
    2-8 s) / SD of those windows (ddof 1). rate_trace sampled at dt_ms from t = 0."""
    n = int(round(l_ms / dt_ms))
    k0 = int(round(DISCARD_MS / dt_ms))
    nw = int((T_END_MS - DISCARD_MS) // l_ms)
    w = np.asarray(rate_trace, dtype=np.float64)[k0:k0 + nw * n].reshape(nw, n).mean(axis=1)
    return float((np.mean(pulse_rates) - w.mean()) / w.std(ddof=1))


def ladder_choice(z: list[float], mean_rate: list[float]) -> int | None:
    """Index of the smallest step with z >= 3 whose next step gives a strictly larger mean pulse-window rate;
    None (STOP) when no step qualifies. The last step has no next step and cannot be chosen."""
    for i in range(len(z) - 1):
        if z[i] >= 3.0 and mean_rate[i + 1] > mean_rate[i]:
            return i
    return None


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


def qualifier(d_main_sign: int, d_vs_control) -> bool:
    """A qualifier holds when the 95% t interval of (alpha 1 minus control) excludes 0 on the side of the main
    effect (d_main_sign +1 enhances, -1 disrupts)."""
    _, lo, hi = t_interval(d_vs_control)
    return lo > 0 if d_main_sign > 0 else hi < 0


PC_MIN_FREE = 3  # fewer non-stop seeds than this: the stop states alone decide (they count as acting)


def positive_control(log_a_a3: dict, stopped: dict, modules=("S", "M", "D")) -> dict:
    """alpha = 3 positive control (stationary, spec rev 9).

    log_a_a3[seed][u]: log a_u(alpha 3 vs same-seed off); stopped[seed]: the alpha 3 run hit a stop state. Stop-state
    seeds count as acting and leave the interval. A non-finite log a_u on a non-stop seed fails the control. With
    fewer than PC_MIN_FREE non-stop seeds the control passes (the rest acted by stopping). Otherwise it passes when,
    for some module u, the paired t interval of log a_u over the non-stop seeds at level 1 - 0.05/len(modules)
    (Bonferroni over modules) excludes 0; the module(s) and sign are reported."""
    seeds = sorted(log_a_a3)
    stop = [s for s in seeds if stopped.get(s, False)]
    free = [s for s in seeds if s not in stop]
    for s in free:
        if not all(np.isfinite(log_a_a3[s][u]) for u in modules):
            return {"pass": False, "reason": f"non-finite log a_u at seed {s}", "stop_seeds": stop}
    if len(free) < PC_MIN_FREE:
        return {"pass": True, "reason": "stop states", "stop_seeds": stop, "acting": []}
    level = 1 - 0.05 / len(modules)
    acting, ci = [], {}
    for u in modules:
        m, lo, hi = t_interval([log_a_a3[s][u] for s in free], level=level)
        ci[u] = [m, lo, hi]
        if lo > 0 or hi < 0:
            acting.append((u, 1 if lo > 0 else -1))
    return {"pass": bool(acting), "acting": acting, "ci": ci, "level": level, "n_free": len(free),
            "stop_seeds": stop}
