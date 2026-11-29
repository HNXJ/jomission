"""Timing benchmark for F6 (not scored). Isolated E population, N=2000, 5 s at dt 0.1 ms."""
import time
import numpy as np
import jax
from jaxfne.emitters_adex import make_adex_params, simulate_adex

N = 2000
n_steps = 50000
params = make_adex_params(["E"] * N)
t0 = time.time()
out = simulate_adex(
    params, n_steps=n_steps, dt_ms=0.1, decay="euler",
    receptor_reversal_mV=(0.0,), receptor_tau_ms=(2.0,),
    ext_targets=np.arange(N, dtype=np.int64), ext_lambda=560 * 4.0 * 0.1 / 1000.0,
    ext_weight_nS=2.5, ext_receptor=0, ext_delay_steps=20,
    key=jax.random.PRNGKey(1), record_v=False,
)
spk = np.asarray(out["spikes"])
print("wall_s", round(time.time() - t0, 2), "rate_hz", round(spk.sum() / (N * n_steps * 0.1e-3), 3))
