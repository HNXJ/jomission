"""F8 probe: effect of per-cell dead time (T=50 steps) on the spec's Var g = Var A/(1-d^2).

Single presynaptic cell, K=1, w=1. Per-step Bernoulli marginal p; refractory 50 steps.
Renewal process: ISI = 50 + G, G ~ Geometric(h) on {1,2,...}, so s_j = 0 for j = 1..50 after a spike.
Control: Bernoulli with no dead time (independent in time), same p. Expect ratio 1.
Output per filter d: ratio = spec / empirical  (spec = p_emp(1-p_emp)/(1-d^2)).
Predicted (dead time only, lags 1..50): ratio ~ 1 + 2 p S_d, S_d = sum_{j=1}^{50} d^j.
"""
import numpy as np
from scipy.signal import lfilter

N = 20_000_000
BURN = 200_000
T = 50
P_TARGET = 1e-3          # spike probability per step (rate 100 Hz at dt = 0.1 ms)
rbar = T * P_TARGET      # 0.05

rng = np.random.default_rng(0)

def renewal_train(n, p, rng):
    # mean ISI = T + 1/h = 1/p  ->  1/h = 1/p - T
    h = 1.0 / (1.0 / p - T)
    n_isi = int(n * p * 1.2) + 1000
    isi = T + rng.geometric(h, size=n_isi)
    t = np.cumsum(isi)
    t = t[t < n]
    s = np.zeros(n, dtype=np.float64)
    s[t] = 1.0
    return s

def bernoulli_train(n, p, rng):
    return (rng.random(n) < p).astype(np.float64)

def ratio(s, d):
    p_emp = s[BURN:].mean()
    g = lfilter([1.0], [1.0, -d], s)[BURN:]
    var_emp = g.var()
    spec = p_emp * (1 - p_emp) / (1 - d * d)
    return spec / var_emp, p_emp

s_ren = renewal_train(N, P_TARGET, rng)
s_ber = bernoulli_train(N, P_TARGET, rng)

print("N=%d  T=%d  target p=%g  rbar=50p=%g" % (N, T, P_TARGET, rbar))
print("empirical rate: renewal p=%.6g  Bernoulli p=%.6g" % (s_ren[BURN:].mean(), s_ber[BURN:].mean()))
print("check s_j=0 for j=1..50 after each spike (renewal):")
idx = np.flatnonzero(s_ren)
gaps = np.diff(idx)
print("  min inter-spike gap = %d (must be >= 51)" % gaps.min())
print("  inactive fraction 50*count/N = %.5f" % (50 * len(idx) / N))

for name, d in [("AMPA d=0.95", 0.95), ("GABA d=0.9875", 0.9875), ("GABA_sst d=0.993333", 0.993333)]:
    S_d = sum(d ** j for j in range(1, T + 1))
    pred = 1 + 2 * P_TARGET * S_d
    r_ren, pe = ratio(s_ren, d)
    r_ber, pb = ratio(s_ber, d)
    print("%-22s S_d=%7.3f  pred_dead_time=1+2pS_d=%.4f (=1+%.3f rbar)  renewal spec/emp=%.4f  Bernoulli control=%.4f" %
          (name, S_d, pred, (pred - 1) / rbar, r_ren, r_ber))
