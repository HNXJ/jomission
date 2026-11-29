import jax
import jax.numpy as jnp
import numpy as np

# Does one key draw the same per-cell counts when the target count differs?
# Calibration (mapping, E+PV): M = 13371 targets. One-entry E-only family: M = 12000.
key = jax.random.PRNGKey(1)
M_cal, M_E = 13371, 12000
cal = np.asarray(jax.random.poisson(key, 0.2, shape=(M_cal,)))
fam = np.asarray(jax.random.poisson(key, 0.2, shape=(M_E,)))
print("poisson prefix agree:", int((cal[:M_E] == fam).sum()), "of", M_E)
print("poisson fam vs cal mean:", float(fam.mean()), float(cal.mean()))

u_cal = np.asarray(jax.random.uniform(key, shape=(M_cal,)))
u_fam = np.asarray(jax.random.uniform(key, shape=(M_E,)))
print("uniform prefix equal:", bool(np.array_equal(u_cal[:M_E], u_fam)))

# Same shape, same key: must agree (control).
ctl = np.asarray(jax.random.poisson(key, 0.2, shape=(M_E,)))
print("control same shape equal:", bool(np.array_equal(ctl, fam)))
print("jax", jax.__version__, "devices", [d.platform for d in jax.devices()])
