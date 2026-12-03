# EPH-1 supplementary analysis: pulse versus stationary-twin sham recovery (GDSS, revision 3, not sealed)

Status: declaration candidate, 2026-12-03, written during EPH-1 stage A, before any pulsed EPH-1 run exists.
Separate from the sealed EPH-1 protocol (`docs/laminar_motif/SEAL_EPH1.md`). It changes no sealed rule, constant,
readout, label, STOP or verdict, and its result never enters H06, the recovery label or any stop rule. Revision 2
applies the owner's disposition of 2026-12-03 ("Pulse-versus-sham - GDSS disposition") and reconciles the Sonnet
critique (72/100) and the Neon critique (REJECT 38/100) in one revision. Revision 3 applies the closure reviews
(Sonnet ACCEPT WITH CHANGES 86/100, Neon ACCEPT WITH CHANGES 78/100). Both reconciliations are listed at the end.

## Why

At alpha 0, seed 1, no pulse, 7 of the 10 declared onset windows of the stationary run carry an excursion under the
sealed estimator (median 51.35 ms, 0 censored; `docs/receipts/eph1_driver_smoke_2026-12-03/`). The sealed recovery
scalar therefore mixes pulse-evoked recovery with spontaneous envelope dynamics. The sealed contrast
Delta_rec = E_s[R_s(0) - R_s(1)] is a difference in the declared observable, not perturbation-specific
stabilization. This is recorded as a limitation of recovery specificity in the lineage record. The same limitation
applies to the sealed ladder criterion (`LADDER_MIN_EXC`, at least 5 of 10 pulses with an excursion): spontaneous
excursions can satisfy it. The criterion stays as sealed; this analysis reports, per ladder step, the pulse
excursion count beside the stationary run's count at the same windows.

## Estimand

Arms: alpha 0 = `rec` (record-only), alpha 1 = `a100`. Seeds 1-10, paired.

For arm alpha, seed s and pulse window k (onset `ONSETS_MS[k]`, `L_MS` 20 ms):
- R^pulse_{s,k}(alpha): the sealed per-pulse recovery value (`eph1_readouts.recovery_ms` per band, larger band
  value, censored if either band is) on the pulsed run `eph1p_<arm>_n4000_s<s>_T8`.
- R^sham_{s,k}(alpha): the same value on the stationary twin `eph1_<arm>_n4000_s<s>_T8` at the same window, where
  no pulse is delivered.
- References: for window k, band mean and SD (ddof 1) of the stationary envelope over [`DISCARD_MS`, `T_END_MS`)
  excluding [onset_k - `BOXCAR_MS`, onset_k + `PERIOD_MS`), the span of every envelope sample the window's test reads
  (leave-period-out). The same reference serves R^pulse and R^sham of that window. This removes the in-sample
  reference of the sham. The sealed analysis uses one reference over the whole span; the supplementary values
  therefore differ from the sealed ones, and the sealed values are reported beside them.
- D_{s,k}(alpha) = R^pulse_{s,k}(alpha) - R^sham_{s,k}(alpha).

Primary (identifying): first pulse, k = 1 (index 0). The pulsed run is bitwise equal to its twin until arrival
(sealed twin check), so its sham is the counterfactual of the same trajectory:
  Delta_pulse = mean_s[D_{s,1}(0) - D_{s,1}(1)].
Positive Delta_pulse means coupling reduces pulse-associated excess recovery. Reported with it: mean_s D_{s,1}(0),
mean_s D_{s,1}(1), Delta_sham = mean_s[R^sham_{s,1}(0) - R^sham_{s,1}(1)], Delta_P = mean_s[R^pulse_{s,1}(0) -
R^pulse_{s,1}(1)] (identity Delta_P = Delta_pulse + Delta_sham over the same seeds, derived), and the sealed Delta_rec
from `eph1_summary.json`.

Cumulative response (secondary): the same contrasts on run-level values, the median over the 10 windows per run
(the sealed run rule, `MAX_CENSORED` included). After pulse 1 the pulsed trajectory diverges from its twin, so later
sham windows are draws of the spontaneous process, not counterfactuals; this contrast describes the cumulative
response of the driven run.

Linear pulse-1 readout (reported alongside, no threshold): per band b, the counterfactual envelope difference
A_{s,b}(alpha) = sum over t in [onset_1 + `ARRIVAL_MS`, onset_1 + `L_MS` + `EXC_TAIL_MS`] of
(env_pulse - env_sham)(t) / sd_{s,b,1} * `DT_MS` (ms), sd the leave-period-out reference SD of window 1, and the
paired contrast mean_s[A_{s,b}(0) - A_{s,b}(1)]. It is exactly 0 for a pulse that changes nothing, needs no excursion
criterion and is never censored.

Interpretation (stated in every report of this analysis): Delta_pulse is an interaction on the observable scale. It
is not evidence of physiological relaxation or stabilization. It is pulse-specific only if pulse and spontaneous
recovery add. Under the linear competition model R^pulse = T + beta R^sham with a common beta in [0, 1] (assumed,
not tested), the coupling effect on the pulse term, Delta_T, lies between Delta_pulse (beta = 1) and Delta_P
(beta = 0) (derived: Delta_P = Delta_T + beta Delta_sham, Delta_pulse = Delta_T + (beta - 1) Delta_sham). That
interval is reported as a model-dependent bracket, both ends taken over the seeds where Delta_pulse is complete
(one seed set, so the identity holds for the means), with that n. With a dominant pulse (beta near 0), Delta_pulse over-subtracts
Delta_sham (Neon B1).

## Statistical contract

- All contrasts are reported, whatever their values; none is pretested, and none gates another.
- No labels: no `classify`, no shortens/lengthens, no threshold on the number of seeds. Each contrast is reported
  as an effect in ms with its 95% t interval (`eph1_readouts.t_interval`) and the number of paired seeds n.
- Seed sets. A seed is missing for a contrast when any run it needs is absent, in a stop state (sealed
  `is_stop_state`), or without a recovery value (run level: `MAX_CENSORED` reached). Each contrast needs only its own
  runs: Delta_sham needs the two stationary runs, so a missing pulsed run removes the seed from the contrasts with a
  pulse term and from the area readout only. A pulsed run without its stationary twin has no reference and is
  missing. No imputation. A twin-check
  failure is a sealed STOP; this analysis runs only after the sealed summary completed without a STOP.
- Censoring. A censored per-pulse value is reported at the sealed convention, `PERIOD_MS - L_MS` = 530 ms, labelled
  as a convention. The point estimate and interval use complete seeds only (no censored value among the seed's terms).
  Bounds over all non-missing seeds (derived from the estimator): a censored band value has latent value at least
  LB = `PERIOD_MS - L_MS - STAY_MS + DT_MS` = 500.1 ms, because the stay that would end recovery cannot start
  before cap - `STAY_MS` + `DT_MS`, and no finite upper bound. A per-pulse latent is the maximum over bands; a run
  value is the median over pulses, monotone in each pulse. Every uncensored value is at most
  `PERIOD_MS - L_MS - STAY_MS` = 500.0 ms < LB, so censored pulses are the largest; with at most 4 of 10 censored the
  median's order statistics are uncensored and the run value is exact. A term counts as censored when its bounds
  differ, so such run values enter the point estimate. Each seed's term [D(0) - D(1)] enters R^pulse(0) and R^sham(1) with + and R^sham(0) and R^pulse(1)
  with -, giving per-seed lower and upper bounds; the bounds of the mean are the means of those bounds, infinite when
  any is. These are bounds on the point estimate, not on its interval.
- Missingness audit: per arm, seed and run (pulsed, stationary), the cause (absent, stop state, no stationary
  reference, `MAX_CENSORED`), and in each seed's row the 10 per-window censored flags of each run. Seeds missing for
  a cause are not bounded; the audit counts them.
- Also reported: per arm and seed, pulse and sham excursion counts and censored counts; per ladder step, pulse and
  stationary excursion counts as the sealed ladder driver wrote them, on whole-span references (the pulse and sham
  counts of this analysis use leave-period-out references).

## Execution

- Inputs only: the EPH-1 stationary and pulsed runs of arms rec and a100, seeds 1-10, the ladder runs and their
  sealed outputs (`eph1_summary.json`, `eph1_recovery_*.json`, `eph1_ladder_choice.json`). No new simulation.
- Code: `scripts/eph1_pulse_sham.py`, calling only `eph1_readouts` and `eph1_analysis` (x_unit, tag, exists,
  record, stopped). Planted tests in `tests/test_eph1_pulse_sham.py`: null (pulsed = stationary gives every D, A and
  contrast exactly 0), known positive (a pulse-locked burst in arm 0 only gives D_1(0) > 0, Delta_pulse > 0,
  A(0) > 0), equivalence with `run_recovery` under whole-span references, leave-period-out exclusion (both edges),
  censoring bounds with sign handling (censored pulse and censored sham), exact run medians at 1-4 censored pulses
  and missing at 5, the identity and bracket with distinct arm shams (Delta_sham != 0), the bracket's seed set,
  missing seeds and missing pulsed runs, causes through `seed_row`, the area window. A mutation run (15 mutants, one
  per defect class) kills every mutant.
- Output: `results/laminar_e2/eph1_pulse_sham.json`, schema `jomission.eph1_pulse_sham.v1` (fields in the script's
  module docstring, frozen with it).
- Freeze: the schema, tests, estimator and missingness treatment are frozen with the reviewed script's blob SHA,
  committed and pushed before any pulsed EPH-1 run is read. Frozen at commit 53d6ff1 (closure: Sonnet ACCEPT 93/100,
  Neon ACCEPT 100/100, no material defect; 33 tests pass; 15/15 mutants killed):
  `scripts/eph1_pulse_sham.py` blob 7046eace3700cc60377a2e169ab16849b5900b10,
  `tests/test_eph1_pulse_sham.py` blob b9b3cbd79bbef98baf5762263ea4092d71b90cf8; it imports
  `jomission/laminar/eph1_readouts.py` blob 421db40e and `scripts/eph1_analysis.py` blob d34bafcb, equal to the
  sealed EPH-1 blobs (`docs/receipts/eph1_seal_blobs.txt`). Order: the sealed EPH-1 summary first; this analysis
  after, in its own section of the lineage record.

## Knowledge at declaration

Seen: the alpha 0 seed 1 stationary smoke (bitwise t8b_ref seed 1, equal to the sealed off and rec seed 1
stationary runs): 7 of 10 sham windows with an excursion under whole-span references, median 51.35 ms, 0 censored.
Not seen: any pulsed EPH-1 run, any alpha > 0 run, any other seed's sham, any leave-period-out value.

## Reconciliation of the critiques (revision 1 -> 2)

| Finding | Source | Disposition |
|---|---|---|
| categorical label, n >= 5, separability precondition | owner, Sonnet, Neon B3/M2 | removed; effects in ms, 95% t interval, n |
| in-sample sham reference | Neon B2, Sonnet | leave-period-out references for both pulse and sham |
| non-additivity, over-subtraction of Delta_sham | Neon B1 | estimand kept (owner); interpretation statement and beta bracket added |
| first pulse | owner, Neon M1 | primary identifying analysis; run-level medians secondary (cumulative) |
| censoring as values | owner, Neon M1 | complete-seed estimate plus derived bounds (LB 500.1 ms, not 530) |
| N_SD = 3 row | owner, Neon M3 | omitted |
| linear excess-envelope readout | Neon minimal change | adopted for pulse 1 only as a counterfactual difference, alongside; its 50% return time was not adopted (a new constant) |
| ladder criterion met by spontaneous excursions | owner | criterion kept; limitation stated; counts reported |

## Reconciliation of the closure reviews (revision 2 -> 3)

| Finding | Source | Disposition |
|---|---|---|
| bracket ends from different seed sets | Sonnet, Neon (material) | both ends over Delta_pulse's complete seeds, with n |
| per-window censored flags missing; run_missing undocumented | Sonnet (major), Neon (material) | flags per run in each row; per-run causes in the audit; schema docstring updated |
| a missing pulsed run dropped the seed from Delta_sham | Neon (material) | runs handled separately; each contrast uses only its own runs |
| Delta_sham identically 0 in every test; untested classes | Neon (material), Sonnet | distinct arm shams; tests for both LPO edges, censored sham, run boundary 4/5, seed_row causes, area window; 15/15 mutants killed |
| run seeds with 1-4 censored pulses dropped though exact | Neon (minor) | censored means lo != hi; exact medians kept (derivation above) |
| n_bounded read as finite bounds | Sonnet (minor) | renamed n_bounds, meaning documented |
| ladder counts on whole-span references | Sonnet (minor) | stated |
| bracket wording "[Delta_pulse, Delta_P]" | Neon (minor) | "between" |
