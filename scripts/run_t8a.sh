#!/usr/bin/env bash
# Regenerate the 12 T8 control runs under t8a_ tags (SEAL_T8A.md, Checks and Outputs); layouts as scripts/run_t8.sh.
# Usage: PY=<python> JAXFNE_SITE=<site> bash scripts/run_t8a.sh   (at most 11 runs at once, BLAS threads 1)
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
: "${PY:?set PY to the interpreter}"
export PY JAXFNE_EDGE_DELIVERY=event OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
declare -A LAY=([dflat]=e2_3unit_n4000_k1_sst15 [drev]=e2_3unit_n4000_densr_k1_kd1_sst15
                [rflat]=e2_3unit_n4000_dens_k1_kd1_sst15_rhof0p794 [rrev]=e2_3unit_n4000_dens_k1_kd1_sst15_rhor)
for arm in dflat drev rflat rrev; do for s in 1 2 3; do
  echo "$s t8a_${arm}_n4000_s${s}_T8 ${LAY[$arm]}"
done; done | xargs -P 11 -L 1 bash -c 'bash scripts/run_e2_scored_vlix.sh "$0" 8 "$1" "$2"'
