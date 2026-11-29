"""F6 pre-scoring kernel check (contract SCI-LANSA-F6_contract_DRAFT.md, section 9). Not a scored run.

Verifies on JaxFNE v0.5.8 (installed in ~/.venvs/jomission058):
  (1) a constant per-step schedule ext_lambda [n_steps] gives the same spikes and V as the scalar path (bit-identical expected);
  (2) different seeds give different spike trains (the drive is stochastic);
  (3) zero external rate gives zero spikes (null);
  (4) the population mean rate at the reference external drive (560 sources x 4 Hz, weight 2.5 nS, delay 20 steps).
Run by path:  /home/hamm/.venvs/jomission058/bin/python -I <this file>
"""
import numpy as np
import jax

from jaxfne.emitters_adex import make_adex_params, simulate_adex

N = 200
T_STEPS = 4000
DT_MS = 0.1
N_SOURCES = 560
RATE_HZ = 4.0
WEIGHT_NS = 2.5
DELAY_STEPS = 20

lam_scalar = N_SOURCES * RATE_HZ * DT_MS / 1000.0  # mean count per step per target (0.224)
params = make_adex_params(["E"] * N)


def run(lam, seed):
    return simulate_adex(
        params,
        n_steps=T_STEPS,
        dt_ms=DT_MS,
        decay="euler",
        receptor_reversal_mV=(0.0,),
        receptor_tau_ms=(2.0,),
        ext_targets=np.arange(N, dtype=np.int64),
        ext_lambda=lam,
        ext_weight_nS=WEIGHT_NS,
        ext_receptor=0,
        ext_delay_steps=DELAY_STEPS,
        key=jax.random.PRNGKey(seed),
        record_v=True,
    )


out_scalar = run(lam_scalar, 1)
print("keys:", sorted(out_scalar.keys()))
spk_s = np.asarray(out_scalar["spikes"])
V_s = np.asarray(out_scalar["V_mV"])
print("spikes shape", spk_s.shape, "V shape", V_s.shape)

out_sched = run(np.full(T_STEPS, lam_scalar), 1)
spk_c = np.asarray(out_sched["spikes"])
V_c = np.asarray(out_sched["V_mV"])
print("(1) schedule == scalar: spikes", bool(np.array_equal(spk_s, spk_c)), " V max|diff|",
      float(np.max(np.abs(V_s - V_c))))

out_seed2 = run(lam_scalar, 2)
spk_2 = np.asarray(out_seed2["spikes"])
print("(2) seed 1 vs 2 spikes differ:", bool(not np.array_equal(spk_s, spk_2)),
      " total spikes", int(spk_s.sum()), int(spk_2.sum()))

out_null = run(0.0, 1)
print("(3) zero rate total spikes:", int(np.asarray(out_null["spikes"]).sum()))

rate_hz = float(spk_s.sum()) / (N * T_STEPS * DT_MS * 1e-3)
print("(4) population mean rate at reference external drive:", round(rate_hz, 3), "Hz (N=%d, %d steps)" % (N, T_STEPS))
