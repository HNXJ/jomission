# Seal: EPH-1 ephaptic coupling on the T8B reference (lineage SCI-LANSA-EPH-1), 2026-12-03

Owner approvals in chat 2026-12-03 (Hamm), verbatim: "Approve EPH-1 revision 13, including the revised positive
control, phase control by design, per-module R_m and retention of D_pipe." "Resolve laminar_bounds against the
original source before sealing." "Once resolved, seal and run the complete declared EPH-1 protocol with n=10 paired
seeds and the frozen engine SHA." "Preserve all stop states, negative results, uncertainty, physiological calibration
and T1 FAIL. No outcome-informed retuning." On the laminar_bounds options: "Release the .mat". laminar_bounds is
resolved against the original file with no geometry change (`docs/laminar_motif/EPH1_PRESEAL_RECORD_2026-12-03.md`,
section "Resolution"; `docs/receipts/eph1_laminar_bounds_2026-12-03.json`). Nothing in this lineage runs before this
seal is pushed.

## What is sealed

The protocol, readouts, decision rules, controls, stop states and calibration are spec revision 13, unchanged; its
title line "DRAFT, not sealed" and section 7 "Open before sealing" are superseded by this file, with no other change.

| item | path | git blob at this seal |
|---|---|---|
| spec rev 13 (last edit 084ec89) | `docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md` | `f8450581c528c1fc2bd835eb2781faf3a0e5cf30` |
| seal packet (pre-seal evidence, engine pin) | `docs/laminar_motif/EPH1_SEAL_PACKET_2026-12-02.md` | `7c7350bb16580ebaaafa9293ea3d976109077144` |
| readouts and decision rules | `jomission/laminar/eph1_readouts.py` | `421db40e3c1b73ec8933b585462e52bb8102a451` |
| geometry, C, R, pulse schedule | `jomission/laminar/eph1.py` | `245894b4c10621d8480b9651f1d9f5fe156da6e6` |
| runner (`EPH1_SF`, `EPH1_PULSE`) | `scripts/run_e2_stack.py` | `c5e3b957952b89bfd689d55122e384acba6503c6` |

Also frozen, by their blobs at this seal's commit: `scripts/run_e2_scored_vlix.sh`, `scripts/e2_motif_figure.py`,
`scripts/e2_motif_similarity.py`, `scripts/e2_scorer.py`, `scripts/e2_t8a.py`, `scripts/e2_mid_gamma.py`,
`scripts/eph1_record_check.py`, `scripts/eph1_twin_check.py`, `scripts/eph1_field_check.py`, `scripts/t8a_compare.py`,
`scripts/run_eph1.sh`, `scripts/eph1_raster.py`, `scripts/eph1_stage_a.py`, `scripts/eph1_stage_b.py`,
`scripts/eph1_laminar_bounds_check.py`, and the runner's model modules `jomission/laminar/caminos_stack.py`,
`jomission/laminar/caminos_e0.py`. Engine: JaxFNE `41beee6aaafac839d6e97329c3781d2b507ce685` (0.5.10) via
`JAXFNE_SITE=~/.cache/claude-tmp/jaxfne_site_41beee6`, whose `SOURCE.txt` line enters every run record. Host and
runtime as spec section 5: vlix CPU, `~/.venvs/jomission058`, `JAXFNE_EDGE_DELIVERY=event`, float32, dt 0.1 ms,
8 s, 2 s discard, BLAS threads 1, at most 11 stationary and 3 pulse runs at once.

Owner rulings closed by this seal: positive control rev 11 rule; phase control by design (first-pulse onset phase
reported); R_m per module (S 198, M 124, D 134 um); D_pipe kept inside the recovery scalar and delta_rec; geometry
of spec section 4 as declared (laminar_bounds: reading A, f = 0.6002 over the 10 granular areas).

Scoring and drivers (tightened after the Sonnet review of a9dc77d, REVISE 75/100, before any run):
- Every run goes through `scripts/run_e2_stack.py` only, unscored (spec section 5). The sealed E2 chain runs as
  `run_eph1.sh score ARM ...` on an arm only after that arm's gates and V1 raster; donors and seed 21 are never
  scored. The stage A and B gates read npz arrays, q and E rates only (`scripts/eph1_stage_a.py`,
  `scripts/eph1_stage_b.py`, frozen here; stage B computes log a_u on unscored runs with the 2 s discard).
- The pulse amplitude comes only from `results/laminar_e2/eph1_ladder_choice.json`
  `{"chosen_index": i, "chosen_m": LADDER[i], ...}`, written by the stage C driver; the launcher refuses an index
  outside 0-7 or a chosen_m that differs from its ladder step. No override exists.
- Every further driver (ladder choice, off-arm recovery and delta_rec, the H06 readout and summary) only calls
  `eph1_readouts` and the E2 scorers, imports its constants from them or from the spec (none chosen in the driver),
  ships planted-case tests (stop states, donor stops, missing pairs, twin-check failure), and is committed, pushed
  and reviewed by a non-writer before stage B is launched, so no driver is written after any alpha > 0 output exists
  (stage A outputs are alpha 0 and bitwise equal to t8b_ref, already seen). Each driver's blob is added to this file
  by an additive record before stage B. A bug found in a driver after that is fixed by an additive record with a
  planted failing test and a reviewer.
- Any change to a frozen file above is an additive record with a reviewer, never a silent edit; a change to a
  criterion, constant or arm is a new lineage.

## Knowledge at sealing

Seen before this seal (all disclosed in the spec and receipts): the alpha = 0 seed-1 field (p99 0.583, 1.173,
2.318 mV/mm), off and record-only seed-1 bitwise parity against t8b_ref, the seed-99 pulse and closed-loop twin
smokes (first-difference steps and first spike-change times only), the m = 3 seed-99 pulse probe, and t8b_ref and
T8B arm r_proto values. Not seen: any readout of an alpha > 0 run of 8 s, any EPH-1 r_proto, recovery, PLV or rate,
any seed-21 ladder value.

## Execution (spec section 5 and section 7 "After the seal", in this order)

All runs `PY=~/.venvs/jomission058/bin/python JAXFNE_SITE=~/.cache/claude-tmp/jaxfne_site_41beee6 bash
scripts/run_eph1.sh STAGE` from the canonical checkout at this seal's commit or a later commit that changes no frozen
file; tags `eph1_<arm>_n4000_s<seed>_T8` (stationary), `eph1p_<arm>_...` (pulsed), `eph1lad_m<m>_rec_n4000_s21_T8`
(ladder, m written with p for the point: `m1p1`, `m1p35`, `m2p0`). Layout `e2_3unit_n4000_dens_k1_kd1_sst15`.

| stage | runs | gate before the next stage |
|---|---|---|
| A | off and rec (alpha 0, record only), seeds 1-10, stationary | `scripts/eph1_stage_a.py`: provenance (41beee6, event, clean tree); off s1-3 npz bitwise vs t8b_ref; every rec bitwise vs its off (`scripts/eph1_record_check.py`); stop-state gate on every off run (a stop is a lineage STOP); V1 raster (off, seed 1, `scripts/eph1_raster.py`) before any readout |
| B | a300 seeds 1-10; a100 seed 1 | V1 rasters alpha 1 and alpha 3 (seed 1); `scripts/eph1_stage_b.py`: in vivo field check on a100 s1 (outside the band in any module: STOP); positive control on a300 vs off (fail: STOP) |
| C | rec seed 21 stationary; rec seed 21 pulsed at m = 1.1 ... 3.0 | twin check of each pulsed run; ladder choice (`eph1_readouts.ladder_choice`; no step or seed-21 stop: STOP); choice committed to `results/laminar_e2/eph1_ladder_choice.json` (schema above) before stage D |
| D | rec pulsed seeds 1-10 at the chosen m | twin checks; off-arm recovery scalars and delta_rec (off-arm mean 0 ms, or any off seed without a scalar: recovery inconclusive or STOP as spec section 5), committed to `results/laminar_e2/eph1_off_recovery.json` before any alpha-arm pulsed run is scored |
| E, E2 | a025 a050 a075 seeds 1-10, a100 seeds 2-10, donors (a100) seeds 11-20, local, ipos (+0.14 mm), ineg (-0.29 mm) seeds 1-10; then open (replay of donor s + 10) seeds 1-10 | donor stop states make that open-loop pair missing |
| F | pulsed a025 a050 a075 a100 a300 local ipos ineg, seeds 1-10, chosen m | twin check of every run before its readouts (difference before arrival: STOP) |

Scoring (`run_eph1.sh score`) of an arm follows its gates; the H06 readout driver exists and is reviewed before the
first `score` call. Then: H06 decision on r_proto (alpha 1 vs off, delta 0.05, paired 95% t interval, n = 10), qualifiers (open loop,
local only), recovery (delta_rec), descriptive readouts, dose-response, V2 and V3, lineage record, review by a
non-writer. Results integrate whatever their direction; a STOP is reported and waits. T8 stays the uncoupled
reference N'; T1 stays FAIL.

## Outputs

`results/laminar_e2/eph1*_T8.{json,log}` and their scorer files (npz and `_q.npy` stay local, gitignored),
`results/laminar_e2/eph1_ladder_choice.json`, `results/laminar_e2/eph1_summary.json`, `results/viz/eph1/`,
`docs/receipts/eph1_*.md`, and the lineage record.
