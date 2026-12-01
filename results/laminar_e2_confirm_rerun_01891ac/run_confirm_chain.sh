#!/bin/bash
# One confirmation run plus the scoring chain, as scripts/run_e2_scored.sh does, with the pinned environment.
# Usage: run_confirm_chain.sh CLONE_DIR SEED TAG
# Runs in CLONE_DIR (a clean `git clone --shared` checkout); JaxFNE from the pinned side install.
set -o pipefail
CLONE=$1; SEED=$2; TAG=$3
PY=/home/hamm/.venvs/jaxfne/bin/python
LAY=e2_3unit_n4000_dens_k1_kd1p41_sst15_sstd21
RC=/home/hamm/.cache/claude-tmp/rerun
export JAX_PLATFORMS=cpu
export JAXFNE_EDGE_DELIVERY=event
export JAXFNE_SITE=$RC/jaxfne_351f6048
cd "$CLONE" || exit 1
LOG=results/laminar_e2/${TAG}.log
mkdir -p results/laminar_e2
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ) seed=$SEED tag=$TAG clone=$(git rev-parse --short HEAD)" > "$LOG"
$PY -u -B scripts/run_e2_stack.py "$SEED" 12 "$TAG" "$LAY" >> "$LOG" 2>&1
rc1=$?
if [ $rc1 -eq 0 ]; then
  $PY -B scripts/e2_motif_figure.py "$TAG" 2 >> "$LOG" 2>&1 && \
  $PY -B scripts/e2_motif_similarity.py "$TAG" >> "$LOG" 2>&1 && \
  $PY -B scripts/e2_scorer.py "$TAG" >> "$LOG" 2>&1
  rc2=$?
else
  rc2=NA
fi
echo "end $(date -u +%Y-%m-%dT%H:%M:%SZ) run_rc=$rc1 chain_rc=$rc2" >> "$LOG"
echo "${TAG} run_rc=$rc1 chain_rc=$rc2"
