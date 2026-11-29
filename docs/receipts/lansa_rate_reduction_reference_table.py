"""Connectivity table of the manuscript reference layout, read from the repo's own layout code (no JaxFNE import).

Reference: e2_3unit_n4000_dens_k1_kd1_sst15 (docs/... manuscript Methods, "The reference is ..."). Prints, per unit,
the expected in-degree K of each target population from each source population (K = p_local * N_source for local
rules; K = 2*K_INTER/n_nb(target)/N_E(source) * N_E(source) for inter-unit E->E/PV/SOM), the weight, and J = K * weight
(nS of summed conductance per unit spike probability per step), following build_config in caminos_stack.py.
Run: python3 docs/receipts/lansa_rate_reduction_reference_table.py   (from the repository root)
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from jomission.laminar import caminos_stack as cs  # noqa: E402
from jomission.laminar import caminos_e0 as c0  # noqa: E402

name = "e2_3unit_n4000_dens_k1_kd1_sst15"
sizes, rho, p_inter, depth = cs.layout(name)
mods = cs.variant(name)[1]
units = list(sizes)
pl = cs.local_p(name, sizes)
taus = cs.sst_taus(name, units)
W = {rule: w for rule, pre, post, w, mech in c0.RULES}

print("layout", name, "mods", mods)
print("sizes", sizes)
print("total cells", sum(sum(s.values()) for s in sizes.values()))
print("E+PV targets", sum(sizes[m]["E"] + sizes[m]["PV"] for m in units))

print("\nLOCAL (within unit): K = expected in-degree per target cell; J = K * weight (nS)")
for m in units:
    p = pl[m]
    N = sizes[m]
    wsc = c0.TAU_I_MS / taus[m]  # SOM->E: weight scaled to keep charge (sst_e replaced by gaba_sst)
    rows = [
        ("E<-E (AMPA)", p * N["E"], W["e_e"]),
        ("E<-PV (GABA)", p * N["PV"], W["pv_e"]),
        ("E<-SOM (GABA_sst, tau %g ms)" % taus[m], p * N["SOM"], W["sst_e"] * wsc),
        ("PV<-E (AMPA)", p * N["E"], W["e_pv"]),
        ("PV<-PV (GABA)", p * N["PV"], W["pv_pv"]),
        ("PV<-SOM (GABA)", p * N["SOM"], W["sst_pv"]),
        ("SOM<-E (AMPA)", p * N["E"], W["e_sst"]),
    ]
    print("unit %s: p_local=%.5f  N_E=%d N_PV=%d N_SOM=%d" % (m, p, N["E"], N["PV"], N["SOM"]))
    for label, K, w in rows:
        print("   %-30s K=%9.2f  w=%6.3f  J=%9.2f nS" % (label, K, w, K * w))

print("\nINTER-UNIT (adjacent units, AMPA): p = 2*K_INTER/n_nb(target)/N_E(source)")
n_nb = {m: (len(units) > 1) * (2 - (m in (units[0], units[-1]))) for m in units}
for i in range(len(units) - 1):
    for a, b in ((units[i], units[i + 1]), (units[i + 1], units[i])):
        p = 2 * cs.K_INTER / n_nb[b] / sizes[a]["E"]
        K = p * sizes[a]["E"]
        print("   %s->%s: p=%.5f  K=%.2f  J(to E)=%.1f nS  J(to PV, SOM)=%.1f nS" % (
            a, b, p, K, K * c0.Q_E_E, K * c0.Q_E_INH))

lam = c0.ext_source_count(0.07) * c0.EXT_RATE_HZ * c0.DT_MS / 1000.0
dec_ampa = 1 - c0.DT_MS / c0.TAU_E_MS
print("\nEXTERNAL (E and PV cells): sources=%d rate=%g Hz weight=%g nS" % (
    c0.ext_source_count(0.07), c0.EXT_RATE_HZ, c0.Q_EXT))
print("   lambda per step = %.4f ; mean conductance = %.2f nS (Euler, AMPA decay %.4f)" % (
    lam, c0.Q_EXT * lam / (1 - dec_ampa), dec_ampa))
print("\nEuler per-step decay: AMPA %.6f  GABA %.6f  gaba_sst(15 ms) %.6f" % (
    1 - c0.DT_MS / c0.TAU_E_MS, 1 - c0.DT_MS / c0.TAU_I_MS, 1 - c0.DT_MS / 15.0))
