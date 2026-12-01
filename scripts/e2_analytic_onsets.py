"""Linear onset frequencies of the E-PV loop, the PV self-loop and the four-lag loop (Methods, Synaptic lags and Phase cap).

Units: tau and delay in ms; omega = 2*pi*f/1000 rad/ms. Open-loop phase = sum_i atan(omega*tau_i) + omega*delay.
Onset frequency = first f where the phase reaches pi. Onset gain K* = prod_i sqrt(1 + (omega*tau_i)^2).
Loop gain H(s) = exp(-s*delay) * prod_i 1/(1 + s*tau_i); the characteristic equation is 1 + K*H(s) = 0.

Usage: python scripts/e2_analytic_onsets.py   (prints the values recorded in paper/jomission_lansa/data/analytic_onsets.txt)
"""
import cmath
import math


def phase(f_hz, lags_ms, delay_ms):
    w = 2.0 * math.pi * f_hz / 1000.0
    return sum(math.atan(w * t) for t in lags_ms) + w * delay_ms


def onset(lags_ms, delay_ms, lo=0.01, hi=500.0):
    """Frequency (Hz) where the open-loop phase first reaches pi; bisection on the monotone phase."""
    if phase(hi, lags_ms, delay_ms) < math.pi:
        return None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if phase(mid, lags_ms, delay_ms) < math.pi:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def gain_star(f_hz, lags_ms):
    w = 2.0 * math.pi * f_hz / 1000.0
    k = 1.0
    for t in lags_ms:
        k *= math.sqrt(1.0 + (w * t) ** 2)
    return k


def root_above_onset(lags_ms, delay_ms, gain, f0_hz):
    """Complex Newton on F(s) = 1 + K*H(s) from s0 = i*omega0; returns (Re s, Im s in Hz)."""
    def h_of(s):
        h = cmath.exp(-s * delay_ms)
        for t in lags_ms:
            h /= (1.0 + s * t)
        return h

    def F(s):
        return 1.0 + gain * h_of(s)

    def dF(s):
        d = -delay_ms
        for t in lags_ms:
            d -= t / (1.0 + s * t)
        return gain * h_of(s) * d

    s = complex(0.0, 2.0 * math.pi * f0_hz / 1000.0)
    for _ in range(200):
        s = s - F(s) / dF(s)
    return s.real, s.imag * 1000.0 / (2.0 * math.pi)


def main():
    print("== Eq. hopf, no delay ==")
    print("n=3 equal lags 1: omega*tau = sqrt3 ->", math.sqrt(3.0), "K*", gain_star(1000.0 * math.sqrt(3.0) / (2 * math.pi), [1, 1, 1]))
    print("n=4 equal lags 1: omega*tau = 1 -> K*", gain_star(1000.0 / (2 * math.pi), [1, 1, 1, 1]))

    print("== four-lag thresholds, no delay, AMPA 2 ms, membrane lag m each side ==")
    for m in (5.0, 10.0, 20.0):
        fpv = onset([2.0, 8.0, m, m], 0.0)
        fsst = onset([2.0, 15.0, m, m], 0.0)
        print("m=%5.1f  PV %.2f Hz  SST %.2f Hz" % (m, fpv, fsst))

    print("== phase cap (E-PV, AMPA 2, GABA 8, delay 4 total, no membrane lag) ==")
    print("onset Hz", round(onset([2.0, 8.0], 4.0), 3))
    print("phase at 50 Hz", round(phase(50.0, [2.0, 8.0], 4.0), 4))

    print("== PV self-loop (GABA 8, delay 2) ==")
    print("no membrane lag onset Hz", round(onset([8.0], 2.0), 2))
    print("with passive PV membrane lag 20 ms onset Hz", round(onset([8.0, 20.0], 2.0), 2))

    print("== E-PV four-lag with delay 4 ms (AMPA 2, GABA 8 or 15 for SST, membrane m twice) ==")
    for m in (5.0, 10.0, 20.0):
        print("m=%5.1f  PV %.2f Hz" % (m, onset([2.0, 8.0, m, m], 4.0)))

    print("== sign of dOmega/dK above onset (E-PV, no delay, lags 2,8,5,5) ==")
    lags = [2.0, 8.0, 5.0, 5.0]
    f_star = onset(lags, 0.0)
    k_star = gain_star(f_star, lags)
    for frac in (1.05, 1.5):
        re_s, f_root = root_above_onset(lags, 0.0, k_star * frac, f_star)
        print("K/K* = %.2f  onset %.3f Hz  root Re %.5f  root f %.3f Hz" % (frac, f_star, re_s, f_root))


if __name__ == "__main__":
    main()
