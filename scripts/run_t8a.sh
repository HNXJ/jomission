#!/usr/bin/env bash
# Regenerate T8 arms on vlix under a lineage prefix (SEAL_T8A, SEAL_T8B); layouts as scripts/run_t8.sh.
# Usage: PY=<python> JAXFNE_SITE=<site> bash scripts/run_t8a.sh PREFIX ARM [ARM ...]
#   e.g. bash scripts/run_t8a.sh t8b ref dflat drev rflat rrev   (at most 11 runs at once, BLAS threads 1)
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
: "${PY:?set PY to the interpreter}" "${JAXFNE_SITE:?set JAXFNE_SITE to the 351f6048 side-install}"
[[ -f $JAXFNE_SITE/jaxfne/__init__.py ]] || { echo "no jaxfne package under JAXFNE_SITE=$JAXFNE_SITE"; exit 2; }
export JAXFNE_SITE
prefix=${1:?prefix}; shift
export PY JAXFNE_EDGE_DELIVERY=event OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
declare -A LAY=([ref]=e2_3unit_n4000_dens_k1_kd1_sst15 [dflat]=e2_3unit_n4000_k1_sst15
                [drev]=e2_3unit_n4000_densr_k1_kd1_sst15 [rflat]=e2_3unit_n4000_dens_k1_kd1_sst15_rhof0p794
                [rrev]=e2_3unit_n4000_dens_k1_kd1_sst15_rhor)
for arm in "$@"; do [[ -n ${LAY[$arm]:-} ]] || { echo "unknown arm $arm"; exit 2; }; done
for arm in "$@"; do for s in 1 2 3; do
  echo "$s ${prefix}_${arm}_n4000_s${s}_T8 ${LAY[$arm]}"
done; done | xargs -P 11 -L 1 bash -c 'bash scripts/run_e2_scored_vlix.sh "$0" 8 "$1" "$2"'
