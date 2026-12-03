# EPH-1 seal packet (2026-12-02, spec rev 13 2026-12-03): DRAFT for the owner, not a seal

Lineage SCI-LANSA-EPH-1, spec `docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md`. The seal itself is the owner's
(campaign ruling: "Scientific seals and consequential claim changes remain owner-controlled"). This packet lists what
the seal would freeze, the pre-seal evidence, and what stays open.

## 1. Engine pin (env freeze)

| item | value | evidence |
|---|---|---|
| JaxFNE tested code | `41beee6aaafac839d6e97329c3781d2b507ce685`, version string 0.5.10 | owner message 2026-12-02; `git cat-file -t` |
| JaxFNE remote dev | `fe505a37606627d33ce610e0606de10f78ba3356`; `41beee6..fe505a3` changes only `artifacts/state.md` | `git diff --stat` |
| owner-reported engine gates | CPU broad 9,367 passed, 0 failed; source-feedback tests 27 passed on CPU and GPU | owner message; not rerun here |
| install | `JAXFNE_SITE=~/.cache/claude-tmp/jaxfne_site_41beee6` (`git archive 41beee6 jaxfne`, 208 files) | `docs/receipts/eph1_engine_parity_2026-12-02.md` |
| runtime | vlix CPU, `~/.venvs/jomission058`, `JAXFNE_EDGE_DELIVERY=event`, float32, dt 0.1 ms, 8 s, 2 s discard, BLAS threads 1 | spec section 5 |
| jomission code | the commit that carries this packet (eph1.py incl. `pulse_schedule`, eph1_readouts.py, run_e2_stack.py `EPH1_SF` and `EPH1_PULSE` hooks, scripts, tests) | `git log` |

## 2. Pre-seal evidence (all OBSERVED unless tagged)

| spec section 7 item | result | receipt |
|---|---|---|
| engine SHA smoke: off arm seed 1 vs t8b_ref | npz bitwise equal, file SHA-256 identical; 527-commit engine migration leaves the event route bit-identical | parity receipt, Check 1 |
| record-only arm seed 1 | npz bitwise equal to off and t8b_ref; q finite; channel sums <= 6.1e-7 of max \|q\| (float32); alpha-0 field p99 S 0.58, M 1.17, D 2.32 mV/mm, inside [0.236, 23.6] | parity receipt, Check 2 |
| C builder, e @ q fixture, uniform-Phi invariance, signs, conservation, declared constants, channel and receptor order, config refusals, local-only operator, pulse schedule targets (row and target index differ), windows and refusals (incl. overlapping onsets) | `tests/test_eph1.py`, 39 tests pass | Sonnet review PASS-WITH-MINORS, minors repaired; Neon F4/F7/F8 fixed in f5f2559 |
| recovery estimator, PLV, rates, pulse-window rates, ladder rule, excursion count, onset phase, interval rules, three-state qualifier, stop-state predicate, band peak frequency, positive control (rev 11 rule), in vivo field check, twin first difference and verdict, D_pipe | `tests/test_eph1_readouts.py`, 27 planted-case tests pass; 47 of 47 rule mutants killed on a temporary copy (`scripts/eph1_mutation_check.py`, exit 0) | parity receipt, analysis section |
| onset-phase covariate on a real stationary trace | resultant length of onset phase against the phase L earlier: 0.34 at 25 ms, 0.24 at 50 ms, 0.083 at 200 ms; covariate moved to the first pulse's stationary twin | `scripts/eph1_phase_coherence.py`; parity receipt |
| record check as a gate | `scripts/eph1_record_check.py` exits 0 only on parity, q shape, finiteness and conservation; known negatives (NaN in q, short q, broken conservation) exit 1, the real seed-1 record exits 0 | parity receipt |
| runner extension | `EPH1_SF` and `EPH1_PULSE` hooks; unset leaves the call identical (Check 1); empty values refused; git SHA and engine `SOURCE.txt` recorded before the run | `scripts/run_e2_stack.py` |
| runner pulse smoke (seed 99, 1 s, x3 at 500 ms, L 20 ms) | see section 3 | parity receipt, runner pulse smoke |
| 2-D `rate_schedule_hz` runtime check | constant [n_steps, 13,371] schedule reproduces the scalar drive bitwise at 1 s and 2 s; probe pulse (500-520 ms) first changes the run at step 5037, after arrival step 5020; S E first, other blocks from step 5064 | `scripts/eph1_schedule_check.py` |
| closed-loop twin smoke (seed 99, 1 s, alpha 1; E only and interneuron +0.14 mm; stationary vs pulse 500-520 ms) | bitwise equal in every array and raster block before arrival step 5020; q first differs at 5020, spikes at 5029 / 5025, g at 5049 / 5045; first S PV spike change 5.1 / 4.7 ms after onset (GABA at x_S 7.1 / 6.7 ms); spikes before arrival in every block; reproduced at 04ed980 | `scripts/eph1_twin_check.py`; `docs/receipts/eph1_twin_smoke_2026-12-03/`; parity receipt |
| envelope pipeline delay D_pipe | impulse to envelope peak 61.7 ms (10-30 Hz), 50.5 ms (50-150 Hz) | spec section 5 |
| V0 | `results/viz/eph1/jaxfne_network_hspice.png` from `scripts/eph1_v0.py` (declared values only) | file |
| R_m checks | spec values 198, 124, 134 um pinned by test; dimension check in the test (mm^2 -> um) | `tests/test_eph1.py` |

## 3. Pulse ladder (declared in spec rev 11, section 5)

The pulse multiplies the external Poisson rate of every S E target by m in [onset, onset + L); every other target and
time keeps the base rate (`rate_schedule_hz`, 2-D, target order of the drive, built by `eph1.pulse_schedule`).
Declared ladder m = 1.1, 1.2, 1.35, 1.5, 1.75, 2.0, 2.5, 3.0; the spec section 5 rule picks the step on seed 21,
alpha 0 (record only; seed 21 is never scored and never a donor): smallest step with z >= 3, no stop state, fewer
than 5 censored pulses, at least 5 of 10 pulses with an excursion, and the next step's pulse-window rate at least
1.05 x this one's; a stop state in the seed-21 stationary alpha = 0 (record only) run is a STOP.
Disclosure: the runtime check used a x3 probe at seed 99 (outside the EPH-1 seeds) and saw the S E spike count in
[onset, onset + 40 ms) rise from 108 to 12,967; the ladder was widened downward from that observation. No EPH-1 seed
and no readout was used.
Runner pulse smoke (seed 99, same probe): `EPH1_PULSE` alone and `EPH1_PULSE` + `EPH1_SF` record-only give the same
S E count, 12,967, as the schedule check; the two npz files are equal in every array (record-only parity under a
pulse); q is finite, shape (10000, 12); each record carries `eph1_pulse` (5,785 S E targets) and the engine
`SOURCE.txt` line.

## 4. Resources

Pulse (perturbation) runs carry the 2-D schedule, n_steps x 13,371 values (OBSERVED, seed 99):

| T | schedule (float64) | peak RSS | wall, scalar / schedule |
|---|---|---|---|
| 1 s | 1.07 GB | 7.68 GB | 25.6 s / 59 s |
| 2 s | 2.14 GB | 12.61 GB | 63.5 s / 110 s |

Linear in T (INFERRED from two points): 8 s about 8.6 GB schedule, 42 GB RSS, 7-8 min per run, so at most 3 pulse
runs at once on vlix (184 GB). Pulse run count (DERIVED): off, alpha 0.25, 0.5, 0.75, 1, 3, local only and the two
interneuron arms = 9 arms x seeds 1-10 = 90 runs, plus up to 8 ladder runs at seed 21; about 4 h at 3 at once.
Stationary runs (scalar drive, at most 11 at once, simulate 135.9 s and 156.5 s at 8 s for the two seed-1 smokes, parity receipt Checks 1 and 2):
the same 9 arms plus open loop at seeds 1-10, the 10 alpha = 1 donors at seeds 11-20 and the seed-21 stationary alpha = 0 (record only) run;
off at seeds 1-3 and the record-only seed 1 are rechecked against t8b_ref, not new science. Off and alpha 0
(record only, for the alpha = 0 PLV) at seeds 4-10 are new runs; each record-only run is checked bitwise against
its off run (`scripts/eph1_record_check.py`).

## 5. Reviews and disposition

Neon (agy, gemini-4-neon-high) on e60e028, REVISE, no score:

| finding | disposition |
|---|---|
| F1 blocker: positive-control null too strict; high-conductance transfer sentence | rev 9 (paired Bonferroni rule; sentence corrected), revised again in rev 10 |
| F2 blocker: cyclic open-loop donors | rev 9 (donors seeds 11-20) |
| F3 major: recovery rules, onset vs drive delay, D_pipe | rev 9; D_pipe measured; subtraction is an owner item |
| F4, F7, F8 code and provenance | f5f2559 |
| F5 major: per-module R_m vs one column | owner item |
| F6 major: interneuron arms, qualifier, alpha = 1 stop state, descriptive readouts | rev 9 |

Neon on bc96149 (rev 9), REVISE 74/100 (physics 24/25, controls 16/25, readouts 16/25, seal readiness 18/25):

| finding | disposition |
|---|---|
| B1 positive control: vacuous pass under 3 free seeds, no off-stop check, stops discarded | rev 10: off stop is a lineage STOP; all 10 seeds required; Fisher stop-excess route (k >= 6) beside the interval route; four tests at 0.0125 |
| B2 no pulse path in the runner; `qualifier`, onset phase, pulse window unimplemented | rev 10: `eph1.pulse_schedule`, `EPH1_PULSE`, three-state `qualifier`, `onset_phase`, `pulse_window_rates`; tests; runner smoke |
| B3 owner items open; K_eph,PV/SOM "not ruled" contradicts the second rulings | contradiction fixed in rev 10 (ruled 0, value ASSUMED); D_pipe subtraction given an operational form; laminar_bounds, R_m, D_pipe stay owner items (section 6) |
| M1 no stop gate on off seeds 4-10 or donors | rev 10: off stop = lineage STOP, donor stop = missing pair |
| M2 open loop vs off and donor-host mismatch unreported | rev 10: both reported |
| M3 ladder on scored seed 1, weak saturation test, no excursion check | rev 10: seed 21, 1.05 margin, >= 5 of 10 excursions |
| m1 excursion window before pulse arrival | rev 10: window opens at onset + 8 ms (bound corrected to 6 ms in rev 11 and 4 ms in rev 12); false-excursion rate reported |
| m2 AC transfer phrasing; broadband-only positive control | phrasing fixed; the limitation is declared in what a pass licenses |

Neon on 6f8494b (rev 10), REVISE 83/100 (physics 21/25, controls 21/25, readouts 20/25, seal readiness 21/25), no
blocker beyond the owner items; each finding checked against code or data before acting:

| finding | disposition |
|---|---|
| Major 1: unpaired Fisher null on paired seeds (k >= 6) | rev 11: exact paired sign test p = 0.5^k, k >= 7 (a tightening) |
| Major 2: phase 200 ms before onset decorrelated from onset phase | confirmed on t8b_ref seed 1 (R 0.083 at 200 ms); rev 11: phase control by design, first-pulse covariate from the stationary twin; the proposed causal AR forecast rejected (R 0.34 at 25 ms and 0.24 at 50 ms limit any forecast) |
| Major 3: 8 ms arrival bound wrongly derived | confirmed in `e2_motif_figure.rws`; rev 11: 6 ms via the GABA path, pinned to the delays by a test; rev 12: 4 ms, covering the interneuron-arm ephaptic path |
| Major 4: ladder without stop, censoring or reference gates | rev 11: all three added |
| Minor 1: missing stop records defaulted to False; sign under truncation | rev 11: complete records required; sign flagged confounded |
| Minor 2: uncoded diagnostics; seeds 4-10 q; packet cross-reference; input guards | rev 11: `is_stop_state`, `band_peak_hz`, false-excursion count defined; alpha = 0 record runs at seeds 4-10; reference fixed; overlapping onsets and length mismatch refused |

Neon on 86f45a4 (rev 11), REVISE 90/100 (physics 23/25, controls 23/25, readouts 22/25, seal readiness 22/25);
Sonnet on 86f45a4, PASS-WITH-MINORS; both named the same major:

| finding | disposition |
|---|---|
| Major (both): stationary twin equal to the perturbation run before arrival unshown for closed-loop arms; no closed-mode runner smoke | rev 12: seed-99 closed-loop smoke, bitwise equal before arrival in both arms (section 2 row); `scripts/eph1_twin_check.py` on every perturbation run after the seal |
| Neon minor 1: 6 ms bound misses the interneuron-arm ephaptic path (4.1 ms) | confirmed from the code; rev 12: 4 ms for every arm; observed first S PV spike change 4.7 ms in that arm (GABA at x_S 6.7 ms) |
| Neon minor 2: packet omitted the seeds 4-10 record runs | synced (sections 4 and 7) |
| Neon minor 3: in vivo check, RWS timestamps, D_pipe without code or test; `PHASE_EDGE_MS` unstated; input guards | `field_p99`, `in_vivo_field_ok`, `scripts/eph1_field_check.py`, `rws_time_ms`, D_pipe test, spec text, five guards with tests |
| Neon minor 4: mutation check wrote the tracked module | runs on a temporary copy and checks the module unchanged |
| Sonnet minor: arrival test hard-coded the RWS shift | pinned to `scripts/e2_motif_figure.py` `RWS_DELAY_MS` (Sonnet reported no such constant; it exists at `:49`) |
| Sonnet minors: `tgt =[` spacing; "coherence about 25 ms" | fixed; R values stated instead |

Neon on 04ed980 (rev 12), REVISE 93/100 (physics 24/25, controls 24/25, readouts 24/25, seal readiness
21/25); Sonnet on 04ed980, PASS-WITH-MINORS (39 + 26 tests, 41 mutants, field check reproduced):

| finding | disposition |
|---|---|
| Major (Neon; Sonnet minors 1-3): twin check read the onset from a config file, skipped q when both files were missing, passed a pair with no difference, no examined-set or arrival bound check, no test | rev 13: onset from the run record; `eph1_readouts.twin_verdict` with a planted test and six mutants; smoke rerun, JSONs committed |
| Neon minor 1: 4.7 ms is a spike time, compared with x_S bounds | wording fixed (GABA at x_S 6.7 ms) |
| Neon minor 2: `first_diff_step` NaN wording, zero rows | fixed |
| Neon minor 3: field check without dt, local-only or q-shape guards; receipt omitted OUT_JSON | fixed |
| Sonnet minor 4: two notations of rws | one sentence ties them (spec section 5) |
| Sonnet minor 5: smoke numbers not re-derivable | rerun; twin-check JSONs in `docs/receipts/eph1_twin_smoke_2026-12-03/` |

Sonnet reviewer on e60e028..bc96149, PASS-WITH-MINORS: positive-control relaxation disclosed (section 6 row);
qualifier and ladder wording fixed; runtime scoped (section 4); the discussion probe sentence names the layout mix.
Sonnet on 6f8494b, PASS-WITH-MINORS: pulse-schedule test could not tell row from target index (fixed: added case);
smoke wall times and mutation count lacked a repo source (fixed: receipt citation, `scripts/eph1_mutation_check.py`).
`import jomission` under jomission058 resolves to `/mnt/d/repos/_jomission_clone_2` (.pth, observed) and
`run_e2_stack.py` puts its own root first on `sys.path`; every post-seal script runs from that checkout.

## 6. Open before the seal

| item | owner |
|---|---|
| seal authorization | Hamm |
| positive control relaxed from rev 8 (every seed beyond the off-pair range, one shared module and sign) to the rev 11 rule (four Bonferroni tests, paired stop-excess k >= 7 or interval route), before any alpha = 3 run; a pass licenses only "the term acts detectably at alpha = 3" | Hamm: acknowledge |
| "initial oscillation phase controlled" (ruling) met by design (fixed onsets; resultant length 0.34 at 25 ms, 0.083 at 200 ms, OBSERVED) with the first-pulse phase reported, since onset phase cannot be estimated from pre-onset samples | Hamm: acknowledge |
| laminar_bounds check of the 4.7 depth reading (`LANSA_processed_cyto.mat`, quarantined copies only) | Hamm: release a copy or name another source |
| R_m: keep per-module radii (agent recommendation) or one column radius | Hamm |
| D_pipe: keep in the recovery scalar (as ruled; agent recommendation, it cancels in the paired difference) or subtract per band before delta_rec (spec section 7 form) | Hamm |
| `manifests/todo.json` amendment (spec section 7 text) | agent, with the seal |

## 7. After the seal (spec section 7 order)

All runs through `scripts/run_e2_stack.py`, unscored until V1. Off and alpha 0 bitwise vs t8b_ref seeds 1-3; off and alpha 0
(record only) at seeds 4-10 (stop gate; record-only bitwise against off); V1; in vivo field check (alpha 1, seed 1,
`scripts/eph1_field_check.py`); alpha 3 positive control (fail = STOP); ladder
calibration (seed 21, alpha 0); off perturbation runs seeds 1-10 and delta_rec, committed before any alpha-arm
perturbation run is scored; then the arms and donors. Every perturbation run is checked against its
stationary run before its readouts (`scripts/eph1_twin_check.py`; a difference before arrival is a STOP). Results integrate whatever their direction; T8 stays the
uncoupled reference, T1 stays FAIL.
