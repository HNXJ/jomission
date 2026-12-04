import sys

sys.path.insert(0, sys.argv[1])
from jomission.laminar import caminos_stack as cs  # noqa: E402

for lay in ["e2_3unit_n4000_dens_k1_kd1_sst15", "e2_3unit_n4000_k1_sst15",
            "e2_3unit_n4000_dens_k1_kd1_sst15_rhof0p794", "e2_3unit_n4000_k1_sst15_rhof0p794"]:
    sizes, rho, _, _ = cs.layout(lay)
    if sizes is None:
        print("no stack_sizes")
        break
    tot = {t: sum(sizes[m][t] for m in sizes) for t in ("E", "PV", "SOM")}
    print(lay, {m: sizes[m] for m in sizes}, tot)
