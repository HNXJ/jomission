"""Reviewer probe v6: age-resolved hazard under Poisson AMPA conductance drive (spec sec 1.4 form), real adex_step.

Input per cell and step: g_t = d g_{t-1} + 2.5 nS * count_t, count_t ~ Poisson(lam), d = 1 - dt/2 ms = 0.95,
I_t = g_t (0 - V_{t-1}) pA. Mean g = 2.5 * lam / (dt/tau) = 50 lam nS. Adaptation off (a = b = 0), E-cell params.
v2-v5 used white current noise, which gave near-regular firing (ISI 28-32 ms); this run uses the spec's
shot-noise structure. lam is set by the environment variable RV_LAM (per-step mean count per cell).
Reports rate, the share of active cell-steps at zero hazard (ages 51-300 steps), and age-window hazards.
"""
import os
os.environ.setdefault("JAX_PLATFORMS", "cpu")
import numpy as np
import jax
import jax.numpy as jnp
from jaxfne.emitters_adex import adex_step, make_adex_params

DT = 0.1
N_REF = 50
LAM = float(os.environ.get("RV_LAM", "0.1"))
N = int(os.environ.get("RV_N", "2000"))
T = int(os.environ.get("RV_T", "20000"))
B = 2000
AGE_CAP = 3000
D_A = 1.0 - DT / 2.0
W_AMPA = 2.5
rng = np.random.default_rng(int(os.environ.get("RV_SEED", "3")))
params = make_adex_params(["E"] * N, {"E": {"a_nS": 0.0, "b_pA": 0.0}})


@jax.jit
def step(state, g, count):
    V, w, ref = state
    g = D_A * g + W_AMPA * count
    I = g * (0.0 - V)
    (V, w, ref), spk = adex_step((V, w, ref), I, params, DT)
    return (V, w, ref), g, spk


V = jnp.asarray(rng.uniform(-66.0, -50.0, size=N).astype(np.float32))
w = jnp.zeros((N,))
ref = jnp.zeros((N,), dtype=jnp.int32)
g = jnp.zeros((N,))
inact_prev = np.zeros(N, dtype=bool)
last = np.full(N, -10**9, dtype=np.int64)
den = np.zeros(AGE_CAP + 1)
num = np.zeros(AGE_CAP + 1)
isis = []
spk_count = 0
for t in range(T):
    counts = jnp.asarray(rng.poisson(LAM, size=N).astype(np.float32))
    inactive = np.asarray(ref) > 0
    (V, w, ref), g, spk = step((V, w, ref), g, counts)
    s = np.asarray(spk)
    if t >= B:
        age = np.minimum(t - last, AGE_CAP)
        act = ~inactive
        den += np.bincount(age[act], minlength=AGE_CAP + 1)
        num += np.bincount(age[act & s], minlength=AGE_CAP + 1)
        spk_count += int(s.sum())
    idx = np.flatnonzero(s)
    if t >= B and idx.size:
        prev = last[idx]
        ok = prev >= B
        isis.append(t - prev[ok])
    last[s] = t

pbar = spk_count / (N * (T - B))
rate = pbar / (DT * 1e-3)
p_act = num.sum() / den.sum()
print("LAM", LAM, "mean_g_nS", round(50 * LAM, 2), "rate_Hz", round(float(rate), 2),
      "inactive_fraction", round(float(den[AGE_CAP] * 0 + (den.sum() and (1 - den.sum() / (N * (T - B))))), 4),
      "50*pbar", round(N_REF * pbar, 4))
print("p_act_pooled", round(float(p_act), 6), "check (1-r)p_act", round(float((1 - N_REF * pbar) * p_act), 6), "pbar", round(float(pbar), 6))
edges = [51, 100, 150, 200, 250, 300, 500, 1000, 2000, AGE_CAP + 1]
tot = den.sum()
print("window_steps  window_ms  share_of_active  hazard  hazard/p_act")
for lo, hi in zip(edges[:-1], edges[1:]):
    d = den[lo:hi].sum()
    n = num[lo:hi].sum()
    if d > 0:
        print("  [%4d,%4d) [%5.1f,%5.1f)  %.4f  %.5f  %.3f" % (lo, hi, lo * DT, hi * DT, d / tot, n / d, (n / d) / p_act))
zero_share = den[51:300][num[51:300] == 0].sum() / tot
print("share_of_active_in_ages_51_300_with_zero_spikes_per_window", round(float(zero_share), 4))
isi = np.concatenate(isis) if isis else np.array([0])
print("isi_ms quantiles 5/25/50/75/95:", [round(float(np.quantile(isi, q)) * DT, 2) for q in [0.05, 0.25, 0.5, 0.75, 0.95]],
      "frac_isi_below_51_steps", round(float(np.mean(isi < 51)), 4), "frac_isi_below_150_steps", round(float(np.mean(isi < 150)), 4))
