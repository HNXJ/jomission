import math

DT = 0.1      # ms
TAU = 2.0     # ms, AMPA
x = DT / TAU  # 0.05

# Proxy (run_e2_stack.py:88, 92): decay = exp(-dt/tau), filter acc = acc*decay + input
a_proxy = math.exp(-x)
# Simulator (emitters_adex.py:1422 decay="euler"): decay = 1 - dt/tau
a_sim = 1.0 - x

dc_proxy = 1.0 / (1.0 - a_proxy)   # DC gain, proxy
dc_sim = 1.0 / (1.0 - a_sim)       # DC gain, simulator (= tau/dt)
dc_ratio = dc_proxy / dc_sim       # proxy / simulator

# Shot-noise variance (white input, variance per step s2): Var = s2 * sum h_k^2
var_proxy = 1.0 / (1.0 - a_proxy ** 2)
var_sim = 1.0 / (1.0 - a_sim ** 2)
var_ratio = var_proxy / var_sim    # proxy / simulator

print("x=dt/tau", x)
print("a_proxy=exp(-x)", a_proxy, " a_sim=1-x", a_sim)
print("DC_proxy", dc_proxy, " DC_sim", dc_sim)
print("DC ratio proxy/sim", dc_ratio)
print("DC ratio squared", dc_ratio ** 2)
print("shot-noise variance ratio proxy/sim", var_ratio)
print("spec 1.0252^2 =", 1.0252 ** 2)
print("closed form DC ratio x/(1-exp(-x))", x / (1.0 - math.exp(-x)))
print("closed form var ratio (2x-x^2)/(1-exp(-2x))", (2 * x - x * x) / (1.0 - math.exp(-2 * x)))
print("first-order: DC ~ 1+x/2, sq ~ 1+x, var ~ 1+x/2 ->", 1 + x / 2, 1 + x, 1 + x / 2)
