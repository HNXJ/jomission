#!/usr/bin/env bash
# EPH-1 run launcher (docs/laminar_motif/SEAL_EPH1.md, "Execution"). Launches one stage; scores nothing beyond the
# sealed E2 chain (run_e2_scored_vlix.sh) for stationary runs; pulse runs go through run_e2_stack.py only.
# Usage: PY=<python> JAXFNE_SITE=<41beee6 site> bash scripts/run_eph1.sh STAGE
#   A  off and rec (alpha 0, record only), seeds 1-10, stationary            (20 runs, 11 at once)
#   B  a300 seeds 1-10 and a100 seed 1, stationary                            (11 runs)
#   C  ladder: rec seed 21 stationary, then rec seed 21 pulsed at each m      (1 + 8 runs, pulses 3 at once)
#   D  rec pulsed seeds 1-10 at the chosen m (EPH1_M or the ladder choice)    (10 runs, 3 at once)
#   E  stationary: a025 a050 a075 seeds 1-10, a100 seeds 2-10, donors (a100) seeds 11-20, local, ipos, ineg seeds 1-10
#   E2 stationary: open (replay of donor s+10) seeds 1-10 (after E)
#   F  pulsed: a025 a050 a075 a100 a300 local ipos ineg seeds 1-10 at the chosen m   (80 runs, 3 at once)
# Every tag is eph1[p|lad]_<arm>_n4000_s<seed>_T8; configs are written to $CFG and copied inline into each record.
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
: "${PY:?set PY to the interpreter}" "${JAXFNE_SITE:?set JAXFNE_SITE to the 41beee6 side-install}"
grep -q 41beee6aaafac839d6e97329c3781d2b507ce685 "$JAXFNE_SITE/SOURCE.txt" || { echo "JAXFNE_SITE is not 41beee6"; exit 2; }
export PY JAXFNE_SITE JAXFNE_EDGE_DELIVERY=event OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
LAY=e2_3unit_n4000_dens_k1_kd1_sst15
R=results/laminar_e2
CFG=${EPH1_CFG_DIR:-$HOME/.cache/claude-tmp/eph1/cfg}
mkdir -p "$CFG"
LADDER=(1.1 1.2 1.35 1.5 1.75 2.0 2.5 3.0)   # spec section 5
ONSETS='[2500.0, 3050.0, 3600.0, 4150.0, 4700.0, 5250.0, 5800.0, 6350.0, 6900.0, 7450.0]'   # 2.5 s + 0.55 k s

sf_cfg() {  # arm seed -> path of the EPH1_SF config ("" for off)
  local arm=$1 s=$2 f
  case $arm in
    off) echo ""; return ;;
    rec) f=$CFG/rec.json; echo '{"mode": "record"}' > "$f" ;;
    a025|a050|a075|a100|a300|donor)
      local a; case $arm in a025) a=0.25;; a050) a=0.5;; a075) a=0.75;; a100|donor) a=1.0;; a300) a=3.0;; esac
      f=$CFG/closed_$arm.json; echo "{\"mode\": \"closed\", \"alpha\": $a}" > "$f" ;;
    local) f=$CFG/local.json; echo '{"mode": "closed", "alpha": 1.0, "local_only": true}' > "$f" ;;
    ipos) f=$CFG/ipos.json; echo '{"mode": "closed", "alpha": 1.0, "k_mm": {"E": 0.12, "PV": 0.14, "SOM": 0.14}}' > "$f" ;;
    ineg) f=$CFG/ineg.json; echo '{"mode": "closed", "alpha": 1.0, "k_mm": {"E": 0.12, "PV": -0.29, "SOM": -0.29}}' > "$f" ;;
    open)
      local dq; dq=$(readlink -f "$R/eph1_donor_n4000_s$((s + 10))_T8_q.npy")
      [[ -f $dq ]] || { echo "MISSING_DONOR"; return; }
      f=$CFG/open_s$s.json; echo "{\"mode\": \"replay\", \"alpha\": 1.0, \"q_replay\": \"$dq\"}" > "$f" ;;
    *) echo "BAD_ARM"; return ;;
  esac
  echo "$f"
}

stationary() {  # lines "arm seed" on stdin -> scored chain, 11 at once
  while read -r arm s; do
    f=$(sf_cfg "$arm" "$s")
    [[ $f == MISSING_DONOR || $f == BAD_ARM ]] && { echo "eph1_${arm}_s$s $f"; continue; }
    echo "$s eph1_${arm}_n4000_s${s}_T8 ${f:-NONE}"
  done | xargs -P "${EPH1_PAR:-11}" -L 1 bash -c '
    if [[ $2 == NONE ]]; then unset EPH1_SF; else export EPH1_SF=$2; fi
    bash scripts/run_e2_scored_vlix.sh "$0" 8 "$1" '"$LAY"
}

pulsed() {  # lines "prefix arm seed m" on stdin -> run_e2_stack.py only, 3 at once (spec section 5 resources)
  while read -r pre arm s m; do
    f=$(sf_cfg "$arm" "$s")
    [[ -z $f || $f == MISSING_DONOR || $f == BAD_ARM ]] && { echo "${pre}_${arm}_s$s bad sf '$f'"; continue; }
    p=$CFG/pulse_m$m.json; echo "{\"m\": $m, \"onsets_ms\": $ONSETS, \"l_ms\": 20.0}" > "$p"
    echo "$s ${pre}_${arm}_n4000_s${s}_T8 $f $p"
  done | xargs -P 3 -L 1 bash -c '
    [[ -f '"$R"'/$1.json ]] && { echo "$1 done"; exit 0; }
    EPH1_SF=$2 EPH1_PULSE=$3 "$PY" -u scripts/run_e2_stack.py "$0" 8 "$1" '"$LAY"' > '"$R"'/$1.log 2>&1
    echo "$1 rc=$?"'
}

chosen_m() {
  if [[ -n ${EPH1_M:-} ]]; then echo "$EPH1_M"; return; fi
  jq -er '.chosen_m' "$R/eph1_ladder_choice.json" 2>/dev/null || { echo "no ladder choice" >&2; exit 2; }
}

case ${1:?stage} in
  A) for s in $(seq 1 10); do echo "off $s"; echo "rec $s"; done | stationary ;;
  B) { for s in $(seq 1 10); do echo "a300 $s"; done; echo "a100 1"; } | stationary ;;
  C) echo "rec 21" | stationary
     for m in "${LADDER[@]}"; do echo "eph1lad_m${m/./p} rec 21 $m"; done | pulsed ;;
  D) m=$(chosen_m) || exit 2; for s in $(seq 1 10); do echo "eph1p rec $s $m"; done | pulsed ;;
  E) { for arm in a025 a050 a075 local ipos ineg; do for s in $(seq 1 10); do echo "$arm $s"; done; done
       for s in $(seq 2 10); do echo "a100 $s"; done; for s in $(seq 11 20); do echo "donor $s"; done; } | stationary ;;
  E2) for s in $(seq 1 10); do echo "open $s"; done | stationary ;;
  F) m=$(chosen_m) || exit 2
     for arm in a025 a050 a075 a100 a300 local ipos ineg; do for s in $(seq 1 10); do echo "eph1p $arm $s $m"; done; done | pulsed ;;
  *) echo "unknown stage $1"; exit 2 ;;
esac
