import math
import numpy as np

# Cell constants from the spec (section 1.1) and JaxFNE ADEX_CELL_TYPE_DEFAULTS.
DT = 0.1          # ms, spec Euler step
C = 200.0         # pF
GL = 10.0         # nS
VT = -50.0        # mV
CELLS = {"E": 2.0, "PV": 0.5, "SOM": 2.0}  # Delta_mV

rng = np.random.default_rng(0)
N = 4_000_000

print("Analytic Gaussian factor F = exp(sigma^2 / (2 Delta^2)) at sigma = Delta/2")
for name, delta in CELLS.items():
    sigma = delta / 2.0
    F = math.exp(sigma**2 / (2 * delta**2))
    print(f"  {name:4s} Delta={delta} sigma={sigma} F={F:.6f}")

print("MC check: E[exp((V-VT)/Delta)] vs exp((mu-VT)/Delta)*F, V~N(mu,sigma)")
delta = CELLS["PV"]
sigma = delta / 2.0
for mu in (VT, VT - 1.0, VT - 2.5):
    V = rng.normal(mu, sigma, N)
    mc = np.mean(np.exp((V - VT) / delta))
    an = math.exp((mu - VT) / delta) * math.exp(sigma**2 / (2 * delta**2))
    naive = math.exp((mu - VT) / delta)
    print(f"  mu-VT={mu-VT:+.2f} mV  MC={mc:.6f}  analytic={an:.6f}  naive={naive:.6f}  MC/naive={mc/naive:.6f}")

print("Mean-drift derivative check (PV): d/dmu E[gL*Delta*exp((V-VT)/Delta)] vs spec's gL*exp((mu-VT)/Delta)")
mu = VT
h = 1e-3
def meanF(m, seed=1):
    r = np.random.default_rng(seed)
    V = r.normal(m, sigma, N)
    return np.mean(GL * delta * np.exp((V - VT) / delta))
fd = (meanF(mu + h) - meanF(mu - h)) / (2 * h)
spec_slope = GL * math.exp((mu - VT) / delta)
print(f"  finite-diff slope (common random numbers)={fd:.6f}  spec gL*exp={spec_slope:.6f}  ratio={fd/spec_slope:.6f}")

print("alpha example, PV, dt/C*gL =", DT * GL / C)
for gbar in (10.0,):
    for x in (0.0, -1.0, -2.5):  # V_bar - VT (mV), assumed values
        E = math.exp(x / delta)
        F = math.exp(sigma**2 / (2 * delta**2))
        a_spec = 1 - (DT / C) * (GL + gbar - GL * E)
        a_eff = 1 - (DT / C) * (GL + gbar - GL * E * F)
        tau_spec = -DT / math.log(a_spec)
        tau_eff = -DT / math.log(a_eff)
        print(f"  gbar={gbar} nS, Vbar-VT={x:+.1f} mV: E={E:.6g}  alpha_spec={a_spec:.6f}  alpha_eff={a_eff:.6f}  "
              f"d_alpha={a_eff-a_spec:.3e}  tau_spec={tau_spec:.3f} ms  tau_eff={tau_eff:.3f} ms  rel={tau_eff/tau_spec-1:+.4f}")
