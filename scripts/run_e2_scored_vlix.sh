#!/usr/bin/env bash
# One E2 run plus the W2 scoring chain: run_e2_scored.sh ported to bash with an explicit interpreter (SEAL_T8A.md,
# "Runner port"). Commands and order are unchanged; only the shell and the interpreter differ.
# Usage: PY=<python> JAXFNE_SITE=<site> JAXFNE_EDGE_DELIVERY=event bash scripts/run_e2_scored_vlix.sh SEED T_S TAG LAYOUT
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
seed=$1 T=$2 tag=$3 lay=$4
: "${PY:?set PY to the interpreter}"
[[ -f results/laminar_e2/${tag}_verdict.json ]] && { echo "${tag} done"; exit 0; }
"$PY" -u scripts/run_e2_stack.py "$seed" "$T" "$tag" "$lay" > "results/laminar_e2/${tag}.log" 2>&1 \
  && "$PY" scripts/e2_motif_figure.py "$tag" 2 >> "results/laminar_e2/${tag}.log" 2>&1 \
  && "$PY" scripts/e2_motif_similarity.py "$tag" >> "results/laminar_e2/${tag}.log" 2>&1 \
  && "$PY" scripts/e2_scorer.py "$tag" >> "results/laminar_e2/${tag}.log" 2>&1
echo "${tag} rc=$?"
