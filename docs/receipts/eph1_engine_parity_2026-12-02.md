# EPH-1 engine pin and pre-seal parity smoke (2026-12-02)

Spec `docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md` rev 8, section 7: "engine feature SHA with `source_feedback`
modes, with a seed-1 off-arm bitwise smoke against t8b_ref; the SHA enters the env freeze".

## Engine delivered (owner message, 2026-12-02)

| item | value | check here |
|---|---|---|
| tested code | JaxFNE `41beee6aaafac839d6e97329c3781d2b507ce685` (B-2026-12-02-8, version string 0.5.10) | `git cat-file -t` commit; ancestor of origin/dev |
| remote dev | `fe505a37606627d33ce610e0606de10f78ba3356` | `git diff --stat 41beee6 fe505a3`: only `artifacts/state.md` (5+/5-) |
| delta from the handout base 7f0d52a4 | one commit, 16 files; engine files `_construct_adex.py`, `_model_simulate.py`, `_signals.py`, `emitters_adex.py` | `git diff --stat` |
| delta from the T8B engine 351f6048 | 527 commits, 51 files under `jaxfne/` | `git log --oneline 351f6048..41beee6 \| wc -l` |
| owner-reported gates | CPU broad 9,367 passed, 0 failed; source-feedback tests 27 passed on CPU and GPU | not rerun here |

Side install: `~/.cache/claude-tmp/jaxfne_site_41beee6/jaxfne` from `git archive 41beee6 jaxfne` (208 files, equal
to `git ls-tree -r 41beee6 jaxfne`).

## Check 1: off arm, seed 1, bitwise against the frozen reference (PASS)

Command (vlix CPU, jomission058, BLAS threads 1, run alone):
`PY=~/.venvs/jomission058/bin/python JAXFNE_SITE=~/.cache/claude-tmp/jaxfne_site_41beee6 JAXFNE_EDGE_DELIVERY=event
bash scripts/run_e2_scored_vlix.sh 1 8 eph1smoke_off_n4000_s1_T8 e2_3unit_n4000_dens_k1_kd1_sst15`, rc 0, simulate
156.5 s, record `jaxfne_version` 0.5.10, `edge_delivery` event, `jax_devices` cpu:0.

`scripts/t8a_compare.py t8b_ref_n4000_s1_T8 eph1smoke_off_n4000_s1_T8 --npz`: `npz_keys_equal` true,
`npz_differing` [], `npz_bitwise_equal` true, crossing_2se (true, true), r deltas 0. File SHA-256 of both npz:
`fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836` (identical files). Known positive for the
comparator: vmac vs vlix t8_ref s1 differed in 21 arrays (`docs/receipts/t8a_port.md`). The 527-commit engine
migration leaves the AdEx event route bit-identical on this layout and seed; no migration delta to isolate.

Provenance note: the run started on the tree at 4899b93 plus uncommitted manuscript edits; its record names
`git_sha` bd3c1d2, `git_dirty` false, because the commit bd3c1d2 landed during the run. 4899b93..bd3c1d2 changes only
`paper/` and `docs/receipts/`, no code read by the run (`git diff --stat 4899b93 bd3c1d2`).

Run records: `results/laminar_e2/eph1smoke_off_n4000_s1_T8.json` and `eph1smoke_rec_n4000_s1_T8.json` were tracked
from e60e028 and untracked on 2026-12-03 (pre-seal smokes, named by no lineage record, so `results_coverage` failed
tier 0); retrievable as `e60e028:<path>`.

## Check 2: record-only arm, seed 1 (PASS)

Command: as Check 1 with `EPH1_SF=~/.cache/claude-tmp/eph1/record.json` (`{"mode": "record"}`), tag
`eph1smoke_rec_n4000_s1_T8`; rc 0, simulate 135.9 s, version 0.5.10. Record `git_sha` 002fa7b, `git_dirty` true
(the EPH-1 code committed with this receipt was uncommitted during the run).
`scripts/eph1_record_check.py eph1smoke_rec_n4000_s1_T8 t8b_ref_n4000_s1_T8 OUT`, rc 0:

| check | result |
|---|---|
| npz parity vs t8b_ref s1 | `npz_bitwise_equal` true, `npz_differing` []; npz SHA-256 `fcad6c7e...6681836`, equal to Check 1 and the reference |
| q | shape [80000, 12], all finite |
| conservation, max \|sum of a module's 4 channels\| / max \|q\| over 2-8 s | S 5.19 / 8.47e6 pA, M 2.41 / 5.35e6 pA, D 2.00 / 4.30e6 pA (<= 6.1e-7 relative, float32 rounding; exact sum is 0) |
| E_axis at alpha 0 (mV/mm): mean, SD, p99 \|dev\| | S -0.281, 0.199, 0.583; M 0.024, 0.434, 1.173; D -0.547, 0.995, 2.318 |

Recording q does not perturb the trajectory. The network's own field (alpha 0) lies inside the declared in vivo band
[0.236, 23.6] mV/mm in all three modules (p99). This is a pre-seal scale check, not the sealed in vivo check, which
reads the alpha = 1 seed-1 run after the seal; it lowers, without removing, the inferred risk (from the per-pA
operator alone) that the field falls below the band floor. These alpha-0 field values were seen before the seal; every
geometry constant was fixed in spec rev 8 before any field value existed and none changed after
(`tests/test_eph1.py::test_declared_constants_pinned`). `<TAG>_q.npy` is gitignored: SHA-256
`1a6f9068b853b483db28586a2966e1fea82c0538fb9234cb453e17c03a4bd232`, copy kept at
`~/.cache/claude-tmp/eph1/keep/`.

Sonnet review of e60e028 (2026-12-02): PASS-WITH-MINORS, no blocker or major. Minors repaired in the next commit:
empty `EPH1_SF` refused; `k_mm` must name exactly E, PV, SOM (`{}` no longer falls back silently); arm config
recorded inline in `rec["eph1"]["config"]`; tests pin the declared constants, module-major channel order,
receptor-column order, and every `source_feedback` mode and refusal. Not repaired: the conservation check cannot see a
mis-assignment of planes that still conserves current. The channel-order and constant tests cover that instead.

## Analysis code (section 7 item), `jomission/laminar/eph1_readouts.py`

Unit rate, PLV (zero-phase, after-discard spikes), causal band-power envelope, stationary reference, per-pulse
recovery with censoring, run recovery scalar, ladder z and choice, paired t interval rule, recovery rule with
delta_rec and its STOP, qualifiers, alpha = 3 positive control, and from rev 10 the pulse-window rates, the
excursion count, the onset phase and the three-state qualifier, and from rev 11 the stop-state predicate, the band
peak frequency, the ladder stop and censoring gates and the paired sign stop-excess test, and from rev 12 the
RWS timestamps, the twin first difference, the in vivo field check, D_pipe and five input guards.
`tests/test_eph1_readouts.py` covers each on a planted case (27 tests). Mutation check
(`scripts/eph1_mutation_check.py`, 47 single-line mutants of the rules, listed in the script, on a temporary
copy after the unmutated copy passes): 47 killed, 0 survivors (2026-12-03, rev 13 code; the first rev 12 run left the
p99-vs-p95 mutant alive, closed by a skewed test column). Earlier survivors, each closed by a new test: mean-vs-interval and the PLV phase
index (rev 8), the onset-phase segment leak (rev 10), the onset-phase start-edge refusal (rev 11).
Onset phase on a real trace (rev 11, `scripts/eph1_phase_coherence.py`; t8b_ref seed 1 stationary, S unit RWS, 400 pseudo-onsets in 3-7.8 s, rng seed 0;
phase statistics only, no EPH-1 readout): mean instantaneous frequency 20.3 Hz; zero-phase edge error of the causal
1 s segment, median 1.53, 1.12, 0.47, 0.16, 0.045 rad at leads 0, 25, 50, 100, 200 ms; resultant length of
phase(onset) - phase(onset - lead) - 2 pi f0 lead 0.34, 0.24, 0.15, 0.083 at 25, 50, 100, 200 ms. No lead gives
both a small edge error and a phase related to onset, so rev 11 drops the pre-onset covariate and reads the first
pulse's onset phase from the stationary twin. `tests/test_eph1.py` (39 tests) adds `pulse_schedule` targets, windows
and 9 refusals (overlapping and unsorted onsets from rev 11); one case puts M rows first so S E row and target indices
differ (a row-index mutant passes the first case and fails this one, Sonnet minor on 6f8494b).

## Runner pulse smoke (rev 10), seed 99, 1 s, layout e2_3unit_n4000_dens_k1_kd1_sst15

Config `{"m": 3.0, "onsets_ms": [500.0], "l_ms": 20.0}`. Run P: `EPH1_PULSE` only; run PR: `EPH1_PULSE` and
`EPH1_SF` record-only; both rc 0 (simulate 61.1 s and 82.7 s). S E count in [500, 540) ms: 12,967, equal to
`scripts/eph1_schedule_check.py` (base 108). P and PR npz equal in every array and key set (record-only parity under
a pulse). PR q finite, shape (10000, 12). Both records carry `eph1_pulse` (n_targets 13,371, n_S_E_targets 5,785)
and the `SOURCE.txt` line `jaxfne 41beee6aaafac839d6e97329c3781d2b507ce685 ...`. The first attempt (2026-12-03)
wrote both npz files and then failed with AttributeError before the json: f5f2559 had moved the `git status` capture
ahead of the raster loop, whose `st, cell = np.nonzero(...)` rebound `st`; renamed `git_st`, both reruns rc 0.
Outputs were `_temp_` tags, deleted after the check.

## Closed-loop twin smoke (rev 12), seed 99, 1 s, same layout

Neon and Sonnet on 86f45a4 both found the stationary-twin claim (spec section 5, onset phase) shown only at alpha 0,
and no `mode="closed"` runner run. Four runs through `scripts/run_e2_stack.py` at 86f45a4 (the uncommitted rev 12 edits
touched no file the runner imports; rerun at 04ed980 after the rev 13 twin-check fixes, same
steps, `docs/receipts/eph1_twin_smoke_2026-12-03/twin_check_a1.json` and `twin_check_a1_in.json`): `EPH1_SF` `{"mode": "closed", "alpha": 1.0}` (E only) and the same with
`"k_mm": {"E": 0.12, "PV": 0.14, "SOM": 0.14}` (interneuron arm), each without and with `EPH1_PULSE`
`{"m": 3.0, "onsets_ms": [500.0], "l_ms": 20.0}`; all rc 0, simulate 45.6 / 101.0 s (E only, stationary / pulse) and
47.5 / 105.0 s (interneuron). `scripts/eph1_twin_check.py` (arrival step 5020 = onset + 2 ms drive delay), both rc 0:

| arm | first differing step: q, counts, lfp_pA, g_nS | raster blocks equal before 5020 | first spike change after onset, S E / S PV / S SOM |
|---|---|---|---|
| alpha 1, E only | 5020, 5029, 5049, 5049 | 9 of 9 | 2.9 / 5.1 / 6.4 ms |
| alpha 1, interneuron +0.14 mm | 5020, 5025, 5045, 5045 | 9 of 9 | 2.5 / 4.7 / 5.1 ms |

q includes the drive current, so it changes exactly at arrival; nothing differs earlier in either arm, and every
block has spikes before arrival (1171-9082 over all cells). The first S PV spike change, 4.7 ms in the
interneuron arm (5.1 ms E only), puts its GABA on x_S at 6.7 ms (7.1 ms); the bound (4 ms) rests on the
ephaptic minimum 4.1 ms, not on these times. Only bitwise identity and first-change times were read: no field, rate, envelope or other readout of these runs.
Outputs were `_temp_` tags, deleted after the check.

In vivo field check code (rev 12), known positive: `scripts/eph1_field_check.py eph1smoke_rec_n4000_s1_T8 OUT_JSON` (alpha 0,
q SHA-256 `1a6f9068...`) gives p99 0.583, 1.173, 2.318 mV/mm, equal to Check 2's numbers from
`scripts/eph1_record_check.py`, inside the band, rc 0; the outside case is covered by
`tests/test_eph1_readouts.py::test_in_vivo_field_check`.
