"""F6 power check (not scored): does the refractory factor 1/(1 + p_act S(z)) exceed the confirmed tolerances?

Confirmed tolerances (contract SCI-LANSA-F6_contract_DRAFT.md, section 6): gain |ln|F|| <= ln(1.25) = 0.2231;
phase |arg F| <= delta_phi(f) = 4 * Q_min / f with Q_min = 4, i.e. 16 / f rad.
Arm F (negative control) must fail somewhere; this table shows where the refractory factor can exceed either tolerance.
"""
import numpy as np

DT = 0.1e-3  # s
REFR = 50    # steps
GAIN_TOL = np.log(1.25)
Q_MIN = 4.0

freqs = np.array([2, 5, 10, 20, 30, 50, 80, 100, 150, 200], dtype=float)
rates_hz = [0.75, 10.0, 30.0, 40.0, 50.0, 80.0]

print("%8s %8s %8s | %s" % ("rate_Hz", "p/step", "r_bar", "per freq: |ln|F|| / gain_tol ; |arg F| / phase_tol"))
for r in rates_hz:
    p = r * DT
    p_act = p / (1.0 - REFR * p)
    rbar = REFR * p
    row = []
    for f in freqs:
        z = np.exp(-2j * np.pi * f * DT)
        S = np.sum(z ** np.arange(1, REFR + 1))
        F = 1.0 / (1.0 + p_act * S)
        g = abs(np.log(abs(F)))
        ph = abs(np.angle(F))
        pt = 4.0 * Q_MIN / f
        row.append("%g:%.2f;%.2f" % (f, g / GAIN_TOL, ph / pt))
    print("%8.2f %8.5f %8.4f | %s" % (r, p, rbar, "  ".join(row)))
print("A ratio >= 1 at a frequency means that criterion fails for the refractory term alone (arm F power).")
