"""Reviewer probe v3: age-resolved hazard on the REAL jaxfne adex_step (v0.5.8 bytes), adaptation off.

Same simulator as v2 (white Gaussian current noise per cell and step). v2 capped age at 301 steps, but the
rate (about 11 Hz) puts most ISIs beyond 30 ms, so the hazard table was empty. v3 uses a log-spaced age
window up to 3000 steps. Output: hazard by age window divided by the pooled per-active hazard.
"""
import os
os.environ.setdefault("JAX_PLATFORMS", "cpu")
import numpy as np
import jax
import jax.numpy as jnp
from jaxfne.emitters_adex import adex_step, make_adex_params

DT = 0.1
N_REF = 50
AGE_CAP = 3000
SIGMA = float(os.environ.get("RV_SIGMA", "60"))
I0 = float(os.environ.get("RV_I0", "150"))
N = int(os.environ.get("RV_N", "2000"))
T = int(os.environ.get("RV_T", "20000"))
B = 2000


def simulate(I0_pA, sigma_pA, N, T, overrides, seed=1):
    rng = np.random.default_rng(seed)
    params = make_adex_params(["E"] * N, overrides)

    @jax.jit
    def step(state, I):
        return adex_step(state, I, params, DT)

    V = jnp.asarray(rng.uniform(-66.0, -50.0, size=N).astype(np.float32))
    w = jnp.zeros((N,))
    ref = jnp.zeros((N,), dtype=jnp.int32)
    inactive = np.zeros((T, N), dtype=bool)
    spk_hist = np.zeros((T, N), dtype=bool)
    for t in range(T):
        inactive[t] = np.asarray(ref) > 0
        I = jnp.asarray(I0_pA + rng.normal(0.0, sigma_pA, size=N).astype(np.float32))
        (V, w, ref), spk = step((V, w, ref), I)
        spk_hist[t] = np.asarray(spk)
    return inactive, spk_hist


def identity_mismatch(inactive, spk_hist):
    T_, N_ = spk_hist.shape
    cs = np.concatenate([np.zeros((1, N_), dtype=np.int64), np.cumsum(spk_hist, axis=0, dtype=np.int64)], axis=0)
    mism = 0
    for t in range(N_REF + 1, T_):
        mism += int(np.sum((cs[t] - cs[t - N_REF]) != inactive[t].astype(np.int64)))
    return mism


inact, spk = simulate(I0, SIGMA, N, T, {"E": {"a_nS": 0.0, "b_pA": 0.0}})
print("I0_pA", I0, "sigma_pA", SIGMA, "N", N, "T", T, "adaptation off")
print("identity_mismatch_cell_steps", identity_mismatch(inact, spk))
pbar = spk[B:].mean()
print("pbar", round(float(pbar), 6), "rate_Hz", round(float(pbar / (DT * 1e-3)), 2))
print("inactive_fraction", round(float(inact[B:].mean()), 5), "50*pbar", round(float(N_REF * pbar), 5))

last = np.full(N, -10**9, dtype=np.int64)
den = np.zeros(AGE_CAP + 1)
num = np.zeros(AGE_CAP + 1)
for t in range(T):
    if t >= B:
        age = np.minimum(t - last, AGE_CAP)
        act = ~inact[t]
        den += np.bincount(age[act], minlength=AGE_CAP + 1)
        num += np.bincount(age[act & spk[t]], minlength=AGE_CAP + 1)
    last[spk[t]] = t

p_act = num.sum() / den.sum()
print("p_act_pooled", round(float(p_act), 6), "(1-r)*p_act", round(float((1 - N_REF * pbar) * p_act), 6))
edges = [51, 60, 75, 100, 150, 200, 300, 500, 1000, 2000, AGE_CAP + 1]
print("window_steps   window_ms  n_active   hazard   hazard/p_act")
for lo, hi in zip(edges[:-1], edges[1:]):
    d = den[lo:hi].sum()
    n = num[lo:hi].sum()
    if d > 0:
        print("  [%4d,%4d)  [%5.1f,%5.1f)  %9d  %.5f  %.3f" % (lo, hi, lo * DT, hi * DT, int(d), n / d, (n / d) / p_act))
