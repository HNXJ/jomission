"""Reviewer probe v4: static sensitivity of age-resolved hazard to a current shift, real adex_step, adaptation off.

Spec assumption (sec 2.4, 1/(1+p_act S)): every active cell has the same response kappa_act, whatever its age.
This probe reports, per age window, h(a) at I0 and at I0+dI (same seed), and the relative sensitivity
d ln h / dI. If kappa were age-invariant, the sensitivity would not depend on age window (for windows with h > 0).
"""
import os
os.environ.setdefault("JAX_PLATFORMS", "cpu")
import numpy as np
import jax
import jax.numpy as jnp
from jaxfne.emitters_adex import adex_step, make_adex_params

DT = 0.1
SIGMA = 60.0
N = 2000
T = 20000
B = 2000
AGE_CAP = 3000
EDGES = [51, 150, 200, 250, 300, 400, 500, 750, 1000, 2000, AGE_CAP + 1]


def run(I0, seed=1):
    rng = np.random.default_rng(seed)
    params = make_adex_params(["E"] * N, {"E": {"a_nS": 0.0, "b_pA": 0.0}})

    @jax.jit
    def step(state, I):
        return adex_step(state, I, params, DT)

    V = jnp.asarray(rng.uniform(-66.0, -50.0, size=N).astype(np.float32))
    w = jnp.zeros((N,))
    ref = jnp.zeros((N,), dtype=jnp.int32)
    last = np.full(N, -10**9, dtype=np.int64)
    den = np.zeros(AGE_CAP + 1)
    num = np.zeros(AGE_CAP + 1)
    for t in range(T):
        inactive = np.asarray(ref) > 0
        I = jnp.asarray(I0 + rng.normal(0.0, SIGMA, size=N).astype(np.float32))
        (V, w, ref), spk = step((V, w, ref), I)
        s = np.asarray(spk)
        if t >= B:
            age = np.minimum(t - last, AGE_CAP)
            act = ~inactive
            den += np.bincount(age[act], minlength=AGE_CAP + 1)
            num += np.bincount(age[act & s], minlength=AGE_CAP + 1)
        last[s] = t
    return den, num


den0, num0 = run(250.0)
den1, num1 = run(260.0)
print("window_steps    n_act(I0)   h(I0)     h(I0+10)   dlnh/dI (per pA)")
for lo, hi in zip(EDGES[:-1], EDGES[1:]):
    d0, n0 = den0[lo:hi].sum(), num0[lo:hi].sum()
    d1, n1 = den1[lo:hi].sum(), num1[lo:hi].sum()
    if d0 > 0 and d1 > 0 and n0 > 0 and n1 > 0:
        h0, h1 = n0 / d0, n1 / d1
        print("  [%4d,%4d)  %9d  %.5f  %.5f   %.4f" % (lo, hi, d0, h0, h1, np.log(h1 / h0) / 10.0))
    else:
        print("  [%4d,%4d)  %9d  n0=%d n1=%d (too few spikes)" % (lo, hi, d0, n0, n1))
