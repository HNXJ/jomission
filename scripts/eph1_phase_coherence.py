"""Onset-phase lead on a real stationary trace (t8b_ref seed 1, no pulse; phase statistics only, no EPH-1 readout;
spec rev 11, receipt docs/receipts/eph1_engine_parity_2026-12-02.md). For 400 pseudo-onsets in 3-7.8 s: true phase
from sosfiltfilt + Hilbert on the whole 2-8 s trace; estimate at lead L from the 1 s segment ending at onset (the
rev 9-10 covariate). Reports per lead: edge error |est(onset-L) - true(onset-L)| and the drift
R = |mean exp(i(true(onset) - true(onset-L) - 2 pi f0 L))|, f0 the mean instantaneous frequency.
Usage: python scripts/eph1_phase_coherence.py [results_root] (default: this checkout)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import hilbert, sosfiltfilt

AN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AN / "scripts"))
sys.path.insert(0, str(AN))
import e2_motif_figure as mf  # noqa: E402
from jomission.laminar import eph1_readouts as er  # noqa: E402

SEG_MS = 1000.0
base = (Path(sys.argv[1]) if len(sys.argv) > 1 else AN) / "results/laminar_e2/t8b_ref_n4000_s1_T8"
rec = json.loads(base.with_suffix(".json").read_text())
z = np.load(base.with_suffix(".npz"))
dt = rec["dt_ms"]
units = rec["units"]
x = mf.rws(z["g_nS"].astype(np.float64), dt, rec, units)[:, 0]  # first unit; printed below
d = int(round(mf.RWS_DELAY_MS / dt))
t_ms = (np.arange(x.size) + d) * dt
print("unit", units[0], "n", x.size, "dt", dt)
sos = er._sos(er.BANDS_HZ["ab"])
k2 = t_ms >= 2000.0
true = np.full(x.size, np.nan)
true[k2] = np.angle(hilbert(sosfiltfilt(sos, x[k2])))
unw = np.unwrap(true[k2])
f_inst = np.diff(unw) / (2 * np.pi * dt * 1e-3)
print("mean inst freq Hz %.2f, SD %.2f" % (f_inst.mean(), f_inst.std()))
rng = np.random.default_rng(0)
ons = np.sort(rng.uniform(3000.0, 7800.0, 400))
for lead in (0.0, 10.0, 25.0, 50.0, 100.0, 200.0):
    err, drift = [], []
    for on in ons:
        seg = (t_ms >= on - SEG_MS) & (t_ms < on)
        ph = np.angle(hilbert(sosfiltfilt(sos, x[seg])))
        ts = t_ms[seg]
        i_est = int(np.argmin(np.abs(ts - (on - lead))))
        i_true = int(np.argmin(np.abs(t_ms - (on - lead))))
        i_on = int(np.argmin(np.abs(t_ms - on)))
        err.append(np.angle(np.exp(1j * (ph[i_est] - true[i_true]))))
        drift.append(unw[i_on - np.argmax(k2)] - unw[i_true - np.argmax(k2)])
    err = np.abs(np.array(err))
    drift = np.array(drift)
    pred = drift - 2 * np.pi * f_inst.mean() * lead * 1e-3
    R = np.abs(np.mean(np.exp(1j * pred)))
    print("lead %5.0f ms: edge err median %.3f p90 %.3f rad | phase(onset)-phase(onset-L)-2pi f0 L: R %.3f, circ SD %.2f rad"
          % (lead, np.median(err), np.quantile(err, 0.9), R, np.sqrt(-2 * np.log(R))))
