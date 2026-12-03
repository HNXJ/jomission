# EPH-1 seal packet (2026-12-02): DRAFT for the owner, not a seal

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
| jomission code | the commit that carries this packet (eph1.py, eph1_readouts.py, run_e2_stack.py hook, scripts, tests) | `git log` |

## 2. Pre-seal evidence (all OBSERVED unless tagged)

| spec section 7 item | result | receipt |
|---|---|---|
| engine SHA smoke: off arm seed 1 vs t8b_ref | npz bitwise equal, file SHA-256 identical; 527-commit engine migration leaves the event route bit-identical | parity receipt, Check 1 |
| record-only arm seed 1 | npz bitwise equal to off and t8b_ref; q finite; channel sums <= 6.1e-7 of max \|q\| (float32); alpha-0 field p99 S 0.58, M 1.17, D 2.32 mV/mm, inside [0.236, 23.6] | parity receipt, Check 2 |
| C builder, e @ q fixture, uniform-Phi invariance, signs, conservation, declared constants, channel and receptor order, config refusals, local-only operator | `tests/test_eph1.py`, 28 tests pass | Sonnet review PASS-WITH-MINORS, minors repaired; Neon F4/F7/F8 fixed in f5f2559 |
| recovery estimator, PLV, rates, ladder rule, interval rules, qualifiers, positive control (rev 9 paired Bonferroni rule) | `tests/test_eph1_readouts.py`, 17 planted-case tests pass; 12 of 12 rule mutants killed | parity receipt, analysis section |
| record check as a gate | `scripts/eph1_record_check.py` exits 0 only on parity, q shape, finiteness and conservation; known negatives (NaN in q, short q, broken conservation) exit 1, the real seed-1 record exits 0 | parity receipt |
| runner extension | `EPH1_SF` hook; unset leaves the call identical (Check 1); empty value refused; git SHA and engine `SOURCE.txt` recorded before the run | `scripts/run_e2_stack.py` |
| 2-D `rate_schedule_hz` runtime check | constant [n_steps, 13,371] schedule reproduces the scalar drive bitwise at 1 s and 2 s; probe pulse (500-520 ms) first changes the run at step 5037, after arrival step 5020; S E first, other blocks from step 5064 | `scripts/eph1_schedule_check.py`; section 4 below |
| envelope pipeline delay D_pipe | impulse to envelope peak 61.7 ms (10-30 Hz), 50.5 ms (50-150 Hz) | spec section 5 |
| V0 | `results/viz/eph1/jaxfne_network_hspice.png` from `scripts/eph1_v0.py` (declared values only) | file |
| R_m checks | spec values 198, 124, 134 um pinned by test; dimension check in the test (mm^2 -> um) | `tests/test_eph1.py` |

## 3. Pulse ladder (declared in spec rev 9, section 5)

The pulse multiplies the external Poisson rate of every S E target by m in [onset, onset + L); every other target and
time keeps the base rate (`rate_schedule_hz`, 2-D, target order of the drive). Declared ladder
m = 1.1, 1.2, 1.35, 1.5, 1.75, 2.0, 2.5, 3.0; the spec section 5 rule picks the step on seed 1, alpha 0 (record only).
Disclosure: the runtime check used a x3 probe at seed 99 (outside the EPH-1 seeds) and saw the S E spike count in
[onset, onset + 40 ms) rise from 108 to 12,967; the ladder was widened downward from that observation. No EPH-1 seed
and no readout was used.

## 4. Resources (perturbation runs)

The 2-D schedule holds n_steps x 13,371 values (OBSERVED, seed 99):

| T | schedule (float64) | peak RSS | wall, scalar / schedule |
|---|---|---|---|
| 1 s | 1.07 GB | 7.68 GB | 25.6 s / 59 s |
| 2 s | 2.14 GB | 12.61 GB | 63.5 s / 110 s |

Linear in T (INFERRED from two points): 8 s about 8.6 GB schedule, 42 GB RSS, 7-8 min per run, so at most 3 pulse
runs at once on vlix (184 GB). Run count (DERIVED): perturbation arms off/alpha 0, 0.25, 0.5, 0.75, 1, 3, local
only, 2 interneuron = 9 arms x 10 seeds = 90 runs plus up to 8 ladder runs, about 4 h at 3 at once. The stationary
arms use the scalar drive and keep the 11-run limit.

## 5. Neon review of e60e028 (REVISE, no score) and disposition

| finding | disposition |
|---|---|
| F1 blocker: positive-control null too strict; high-conductance transfer sentence | fixed in rev 9 (paired Bonferroni rule; sentence corrected) |
| F2 blocker: cyclic open-loop donors | fixed in rev 9 (donors seeds 11-20) |
| F3 major: recovery rules, onset vs drive delay, D_pipe | explicit in rev 9; D_pipe measured; subtraction is an owner item |
| F4, F7, F8 code and provenance | fixed in f5f2559 |
| F5 major: per-module R_m vs one column | owner item |
| F6 major: interneuron arms, qualifier, alpha = 1 stop state, descriptive readouts | fixed in rev 9 |

## 6. Open before the seal

| item | owner |
|---|---|
| seal authorization | Hamm |
| laminar_bounds check of the 4.7 depth reading (`LANSA_processed_cyto.mat`, quarantined copies only) | Hamm: release a copy or name another source |
| K_eph,PV and K_eph,SOM = 0 (ASSUMED; sensitivity arms +0.14, -0.29 mm) were not ruled | Hamm |
| R_m: keep per-module radii (agent recommendation) or one column radius | Hamm |
| D_pipe: keep in the recovery scalar (as ruled; agent recommendation, it cancels in the paired difference) or subtract before delta_rec | Hamm |
| `manifests/todo.json` amendment (spec section 7 text) | agent, with the seal |

## 7. After the seal (spec section 7 order)

All runs through `scripts/run_e2_stack.py`, unscored until V1. Off and alpha 0 bitwise vs t8b_ref seeds 1-3; off at
seeds 4-10; V1; in vivo field check (alpha 1, seed 1); alpha 3
positive control (fail = STOP); ladder calibration (seed 1, alpha 0); off perturbation runs seeds 1-10 and delta_rec,
committed before any alpha-arm perturbation run is scored; then the arms. Results integrate whatever their direction;
T8 stays the uncoupled reference, T1 stays FAIL.
