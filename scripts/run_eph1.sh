#!/usr/bin/env bash
# EPH-1 run launcher (docs/laminar_motif/SEAL_EPH1.md, "Execution"). Every run goes through run_e2_stack.py only
# (spec section 5: "EPH-1 runs go through scripts/run_e2_stack.py (no scoring)"). Scoring is the separate stage
# `score`, run on named tags only after their gates and V1 rasters (SEAL_EPH1.md); donors and seed 21 are never scored.
# Usage: PY=<python> JAXFNE_SITE=<41beee6 site> bash scripts/run_eph1.sh STAGE
#   A  off and rec (alpha 0, record only), seeds 1-10, stationary            (20 runs, 11 at once)
#   B  a300 seeds 1-10 and a100 seed 1, stationary                            (11 runs)
#   C  ladder: rec seed 21 stationary, then rec seed 21 pulsed at each m      (1 + 8 runs, pulses 3 at once)
#   D  rec pulsed seeds 1-10 at the ladder choice                             (10 runs, 3 at once)
#   E  stationary: a025 a050 a075 seeds 1-10, a100 seeds 2-10, donors (a100) seeds 11-20, local, ipos, ineg seeds 1-10
#   E2 stationary: open (replay of donor s + 10) seeds 1-10 (after E)
#   F  pulsed: a025 a050 a075 a100 a300 local ipos ineg seeds 1-10 at the ladder choice   (80 runs, 3 at once)
#   score ARM [ARM ...]  the sealed E2 chain (motif figure, similarity, scorer) on eph1_<arm>_n4000_s1..10_T8
# The ladder choice is results/laminar_e2/eph1_ladder_choice.json {"chosen_index": 0-7, "chosen_m": LADDER[i], ...}, by the
# stage C driver; nothing else sets m. Tags: eph1_<arm>_n4000_s<seed>_T8, eph1p_<arm>_..., eph1lad_m<m, . as p>_rec_...
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
: "${PY:?set PY to the interpreter}" "${JAXFNE_SITE:?set JAXFNE_SITE to the 41beee6 side-install}"
grep -q 41beee6aaafac839d6e97329c3781d2b507ce685 "$JAXFNE_SITE/SOURCE.txt" || { echo "JAXFNE_SITE is not 41beee6"; exit 2; }
unset EPH1_SF EPH1_PULSE
export PY JAXFNE_SITE JAXFNE_EDGE_DELIVERY=event OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
LAY=e2_3unit_n4000_dens_k1_kd1_sst15
R=results/laminar_e2
CFG=${EPH1_CFG_DIR:-$HOME/.cache/claude-tmp/eph1/cfg}
mkdir -p "$CFG"
LADDER=(1.1 1.2 1.35 1.5 1.75 2.0 2.5 3.0)   # spec section 5
ONSETS='[2500.0, 3050.0, 3600.0, 4150.0, 4700.0, 5250.0, 5800.0, 6350.0, 6900.0, 7450.0]'   # 2.5 s + 0.55 k s

put() {  # write a config once; never rewrite one a job may be reading; an existing file must hold the same text
  if [[ -f $1 ]]; then
    [[ $(cat "$1") == "$2" ]] || { echo "config $1 differs from the declared text" >&2; return 1; }
  else
    printf '%s\n' "$2" > "$1"
  fi
}

sf_cfg() {  # arm seed -> path of the EPH1_SF config on stdout ("" for off); failure -> message on stderr, rc 1
  local arm=$1 s=$2 f a
  case $arm in
    off) echo ""; return 0 ;;
    rec) f=$CFG/rec.json; put "$f" '{"mode": "record"}' || return 1 ;;
    a025|a050|a075|a100|a300|donor)
      case $arm in a025) a=0.25;; a050) a=0.5;; a075) a=0.75;; a100|donor) a=1.0;; a300) a=3.0;; esac
      f=$CFG/closed_$arm.json; put "$f" "{\"mode\": \"closed\", \"alpha\": $a}" || return 1 ;;
    local) f=$CFG/local.json; put "$f" '{"mode": "closed", "alpha": 1.0, "local_only": true}' || return 1 ;;
    ipos) f=$CFG/ipos.json; put "$f" '{"mode": "closed", "alpha": 1.0, "k_mm": {"E": 0.12, "PV": 0.14, "SOM": 0.14}}' || return 1 ;;
    ineg) f=$CFG/ineg.json; put "$f" '{"mode": "closed", "alpha": 1.0, "k_mm": {"E": 0.12, "PV": -0.29, "SOM": -0.29}}' || return 1 ;;
    open)
      local dq=$R/eph1_donor_n4000_s$((s + 10))_T8_q.npy
      [[ -f $dq ]] || { echo "MISSING eph1_open_s$s: donor q $dq missing (open-loop pair missing)" >&2; return 1; }
      f=$CFG/open_s$s.json; put "$f" "{\"mode\": \"replay\", \"alpha\": 1.0, \"q_replay\": \"$(readlink -f "$dq")\"}" || return 1 ;;
    *) echo "unknown arm $arm" >&2; return 1 ;;
  esac
  echo "$f"
}

run_jobs() {  # stdin lines "seed tag sf_cfg|NONE pulse_cfg|NONE"; $1 = parallel runs; nonzero if any run fails
  xargs -r -P "$1" -L 1 bash -c '
    [[ -f '"$R"'/$1.json ]] && { echo "$1 done"; exit 0; }
    if [[ $2 == NONE ]]; then unset EPH1_SF; else export EPH1_SF=$2; fi
    if [[ $3 == NONE ]]; then unset EPH1_PULSE; else export EPH1_PULSE=$3; fi
    "$PY" -u scripts/run_e2_stack.py "$0" 8 "$1" '"$LAY"' > '"$R"'/$1.log 2>&1
    rc=$?; echo "$1 rc=$rc"; exit $((rc ? 1 : 0))'
}

stationary() {  # stdin lines "arm seed"; rc 1 if a job could not be built or a run failed
  local arm s f bad=0 jobs; jobs=$(mktemp "$CFG/jobs.XXXXXX")
  while read -r arm s; do
    f=$(sf_cfg "$arm" "$s") || { bad=1; continue; }
    echo "$s eph1_${arm}_n4000_s${s}_T8 ${f:-NONE} NONE" >> "$jobs"
  done
  run_jobs 11 < "$jobs"; local rc=$?; rm -f "$jobs"
  return $(( rc || bad ))
}

pulsed() {  # stdin lines "prefix arm seed m"; spec section 5 resources: 3 pulse runs at once
  local pre arm s m f p bad=0 jobs; jobs=$(mktemp "$CFG/jobs.XXXXXX")
  while read -r pre arm s m; do
    f=$(sf_cfg "$arm" "$s") || { bad=1; continue; }
    [[ -n $f ]] || { echo "$pre $arm: pulsed runs need a record-only or closed config" >&2; bad=1; continue; }
    p=$CFG/pulse_m$m.json; put "$p" "{\"m\": $m, \"onsets_ms\": $ONSETS, \"l_ms\": 20.0}" || { bad=1; continue; }
    echo "$s ${pre}_${arm}_n4000_s${s}_T8 $f $p" >> "$jobs"
  done
  run_jobs 3 < "$jobs"; local rc=$?; rm -f "$jobs"
  return $(( rc || bad ))
}

chosen_m() {  # the ladder step named by chosen_index; chosen_m must equal it numerically
  local i m; i=$(jq -er '.chosen_index' "$R/eph1_ladder_choice.json") || { echo "no ladder choice" >&2; return 1; }
  [[ $i =~ ^[0-7]$ ]] || { echo "chosen_index $i is not a ladder index" >&2; return 1; }
  m=${LADDER[$i]}
  jq -e --argjson m "$m" '.chosen_m == $m' "$R/eph1_ladder_choice.json" > /dev/null \
    || { echo "chosen_m differs from LADDER[$i] = $m" >&2; return 1; }
  echo "$m"
}

gate_ok() { jq -e '.pass == true' "$R/$1" > /dev/null 2>&1; }

score() {  # the sealed E2 scoring chain on existing runs, as run_e2_scored_vlix.sh after its run step
  local arm s V=results/viz/eph1
  gate_ok eph1_stage_a.json && gate_ok eph1_stage_b.json || { echo "stage A and B gates must pass before scoring" >&2; return 2; }
  for f in raster_initial_1000ms raster_initial_1000ms_alpha1 raster_initial_1000ms_alpha3; do
    [[ -f $V/$f.png ]] || { echo "V1 raster $V/$f.png missing" >&2; return 2; }
  done
  for arm in "$@"; do
    case $arm in off|a025|a050|a075|a100|a300|local|ipos|ineg|open) ;;
      *) echo "arm $arm is not scored (donors, rec and seed 21 never are)" >&2; return 2;; esac
  done
  for arm in "$@"; do
    for s in $(seq 1 10); do echo "eph1_${arm}_n4000_s${s}_T8"; done
  done | xargs -r -P 11 -L 1 bash -c '
    t=$0; [[ -f '"$R"'/$t.json ]] || { echo "MISSING $t: no run"; exit 1; }
    [[ -f '"$R"'/${t}_verdict.json ]] && { echo "$t scored"; exit 0; }
    "$PY" scripts/e2_motif_figure.py "$t" 2 >> '"$R"'/$t.log 2>&1 \
      && "$PY" scripts/e2_motif_similarity.py "$t" >> '"$R"'/$t.log 2>&1 \
      && "$PY" scripts/e2_scorer.py "$t" >> '"$R"'/$t.log 2>&1
    rc=$?; echo "$t score rc=$rc"; exit $((rc ? 1 : 0))'
}

STAGE=${1:?stage}
case $STAGE in
  A) for s in $(seq 1 10); do echo "off $s"; echo "rec $s"; done | stationary ;;
  B) { for s in $(seq 1 10); do echo "a300 $s"; done; echo "a100 1"; } | stationary ;;
  C) echo "rec 21" | stationary || exit 1
     for m in "${LADDER[@]}"; do echo "eph1lad_m${m/./p} rec 21 $m"; done | pulsed ;;
  D) m=$(chosen_m) || exit 2; for s in $(seq 1 10); do echo "eph1p rec $s $m"; done | pulsed ;;
  E) { for arm in a025 a050 a075 local ipos ineg; do for s in $(seq 1 10); do echo "$arm $s"; done; done
       for s in $(seq 2 10); do echo "a100 $s"; done; for s in $(seq 11 20); do echo "donor $s"; done; } | stationary ;;
  E2) for s in $(seq 1 10); do echo "open $s"; done | stationary ;;
  F) m=$(chosen_m) || exit 2
     for arm in a025 a050 a075 a100 a300 local ipos ineg; do for s in $(seq 1 10); do echo "eph1p $arm $s $m"; done; done | pulsed ;;
  score) shift; [[ $# -gt 0 ]] || { echo "score needs arms"; exit 2; }; score "$@" ;;
  *) echo "unknown stage $1"; exit 2 ;;
esac
rc=$?; echo "stage $STAGE rc=$rc"; exit $rc
