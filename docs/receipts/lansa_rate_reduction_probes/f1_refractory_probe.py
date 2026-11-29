"""Probe: refractory identity and DC/transfer algebra for the rate recursion.

Model (from emitters_adex.adex_step, default step order):
  active = ref <= 0 ; spk = active & (U < pa) ; ref' = spk ? 50 : max(ref-1, 0)
  p(t) = (1 - r(t)) * pa, with r(t) = sum_{k=1..50} p(t-k)  (claimed identity)
"""
import numpy as np

N_REF = 50          # round(Tref/dt) = round(5 ms / 0.1 ms)
DT_MS = 0.1
rng = np.random.default_rng(0)

# 1. Per-cell identity: inactive(t) == sum_{k=1..50} spk(t-k), exact, plus stationary rate.
pa = 0.02
n_cells, n_steps = 2000, 4000
ref = np.zeros(n_cells, dtype=np.int64)
hist = np.zeros((n_steps, n_cells), dtype=np.int8)   # spk history
inact_hist = np.zeros((n_steps, n_cells), dtype=np.int8)
for t in range(n_steps):
    active = ref <= 0
    inact_hist[t] = (~active).astype(np.int8)
    u = rng.random(n_cells)
    spk = active & (u < pa)
    hist[t] = spk
    ref = np.where(spk, N_REF, np.maximum(ref - 1, 0))
mismatch = 0
for t in range(N_REF, n_steps):
    lagsum = hist[t - N_REF:t].sum(axis=0)          # sum_{k=1..50} spk(t-k)
    mismatch += int(np.sum(lagsum != inact_hist[t]))
burn = 500
p_sim = hist[burn:].mean()
pa_sim_act = hist[burn:].sum() / (~inact_hist[burn:].astype(bool)).sum()
print("identity_mismatch_cell_steps", mismatch)
print("sim_p", round(float(p_sim), 6), "sim_pa_active", round(float(pa_sim_act), 6))
print("pred_p = pa/(1+50pa)", round(pa / (1 + N_REF * pa), 6))

# 2. Deterministic recursion p(t) = (1 - sum_{k=1..50} p(t-k)) * pa, stationary pa0 -> p0.
def stationary(pa_val, n=4000):
    p = np.zeros(n)
    for t in range(n):
        r = p[max(0, t - N_REF):t].sum()
        p[t] = (1 - r) * pa_val
    return p[-1]

pa0 = 0.003 / 0.85          # chosen so that p0 = 0.003 per step (30 Hz at dt 0.1 ms)
p0 = stationary(pa0)
r0 = N_REF * p0
print("p0", p0, "r0", r0, "pa0 check", pa0 * (1 - r0), "rate_Hz", p0 / (DT_MS * 1e-3))
h = 1e-7
dp_dpa_fd = (stationary(pa0 + h) - stationary(pa0 - h)) / (2 * h)
print("DC dp/dpa finite diff", dp_dpa_fd)
print("DC (1-r0)^2", (1 - r0) ** 2, " 1/(1+50pa0)^2", 1 / (1 + N_REF * pa0) ** 2)

# 3. Linear response: impulse response of dp = (1-r0) dpa - pa0 * sum_k dp(t-k).
M = 4000
hk = np.zeros(M)
dpa_in = np.zeros(M)
dpa_in[0] = 1.0
for t in range(M):
    lag = hk[max(0, t - N_REF):t].sum()
    hk[t] = (1 - r0) * dpa_in[t] - pa0 * lag

for f in [0.0, 30.0, 80.0, 150.0]:
    th = 2 * np.pi * f * DT_MS * 1e-3
    H_num = np.sum(hk * np.exp(-1j * th * np.arange(M)))
    S = np.sum(np.exp(-1j * th * np.arange(1, N_REF + 1)))
    H_closed = (1 - r0) / (1 + pa0 * S)
    F_dead = 1 / (1 + pa0 * S)            # gain factor when kappa is unconditional
    print("f_Hz", f, "H_num", np.round(H_num, 6), "H_closed", np.round(H_closed, 6),
          "|F_dead|", round(float(abs(F_dead)), 4), "|S|", round(float(abs(S)), 3))
