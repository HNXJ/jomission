# Draft specs: five analysis-only tests on saved LANSA runs (UNSEALED, 2026-12-04)

Status: draft. Test 1 is sealed (2026-12-04, `SEAL_NULL_POISSON.md`); Tests 2–5 are not. None is authorized to execute.
Each section becomes `SEAL_<ID>.md` once Hamm names it as a task. It is then committed and pushed before execution (AGENTS.md "Seal before running"). `next_authorized_task` is SCI-LANSA-GEOM-R2 (`manifests/current_state.json`), so none of these may run until named.

## Common terms (all five)

- **Class.** These are retrospective sensitivity analyses of existing runs, not prospective confirmation. They leave every sealed verdict, criterion and result file unchanged. A finding that conflicts with a sealed verdict is reported beside it as an additive record.
- **No simulation.** Test 1 builds the network connectivity (`cs.construct`, no integration).
- **Inputs.**
  - The 22 non-EPH `results/laminar_e2/*.npz` on disk: lfs s2–3, sw s1, t8_ref s1–3, t8a_port_ref s1, t8b {ref, dflat, drev, rflat, rrev} s1–3.
  - The 3 `paper/jomission_lansa/data/weight_runs/*.npz`.
  - EPH-1 npz (test 3 only).
  - 16 of the 22 are untracked. The seal records the SHA-256 of every input file. A hash mismatch at run time is a STOP.
- **Code.** Reuse the scorer chain unchanged: `e2_motif_figure.rws`, `cross_spectra`, `score`; `e2_scorer.rp_map`, `r_proto`, `band_r`, `halves`; `e2_t8a`; `eph1_readouts`. New code only composes these and lives in `scripts/lansa_nulls_<id>.py`. Tiers 0 + 1.
- **RNG.** `numpy.random.default_rng(20261204 + k)` for test k. Two seeds must change the null draws; the seal fixes the seed.
- **Outputs.** `results/lansa_nulls/<id>/`: JSON with the inputs' hashes, git SHA and config. They are registered in `manifests/sealed_artifacts.json` after review.
- **Firewall.** No omission data. Outputs stay out of Pages.
- **Stop states.** STOP on any of: input hash mismatch; a scorer function changed since the seal commit; a null that fails its known-answer check; NaN in a primary statistic.

## Test 1 (NULL-POISSON): stochastic floor of the gamma map

**Sealed 2026-12-04 as `SEAL_NULL_POISSON.md`, which governs. This section is kept as the reviewed source; execution is not authorized.**

- **Question.** Do the model's mid-depth gamma, r_gm and the crossing differ from what independent spiking at the same rates gives through the same readout?
- **Estimand.** Per run, the observed value minus the mean of the Poisson null, in null-SD units, and its two-sided p (continuous outcomes). Outcomes:
  - mid-depth gamma: 50–150 Hz, contacts −0.2 to 0, `e2_mid_gamma.band_means`;
  - r_gm and r_ab;
  - `crossing_2se` (boolean): estimand is the null crossing probability, tested one-sided against the observed call.
- **Null.**
  - Rebuild W with `cs.lfp_weights` after `cs.construct` (run seed, layout and sizes from the run record), under the JaxFNE version the record names. The rebuilt `cs.edge_table` must equal the record's `edges`, otherwise STOP.
  - Runs whose npz are byte-identical (for example eph1_off s1 = t8b_ref s1) count once in every multiplicity family.
  - Draw independent Poisson spikes per cell at its block's mean rate after the 2 s discard (`counts`).
  - Form g with the run's delay (2 ms) and per-column τ, then apply `rws`, `cross_spectra` and `score` as in the run.
  - B = 500 draws per run.
  - Excluded as before: external drive and per-cell rate heterogeneity (stated limit).
- **Known-answer check.**
  - The null's per-block spike counts must match the run's within Poisson SD.
  - Feeding the run's own spikes through the null pipeline must reproduce its `g_nS` (rel. error ≤ 1e-5). The npz saves only 200 E, 50 PV and 50 SOM rasters per block, and `g_nS` sums all cells, so the npz cannot show this. **Open at seal:** name a check that can (for example one regenerated 1 s run that saves full spikes). Otherwise Test 1 STOPs before execution.
- **Decision.**
  - Continuous outcomes: p = (1 + #{|null − null mean| ≥ |obs − null mean|}) / (1 + B). Holm across distinct runs within each outcome.
  - `crossing_2se`: one-sided p = (1 + #{null call = observed call}) / (1 + B) when the observed call is True, Holm as above. When it is False, only the null crossing probability is reported (no test).
  - Sensitivity result per run: "above the independent-spike floor" at Holm-adjusted p < 0.05, else "not distinguished from it". Sealed verdicts unchanged.
- **Bearing.** Lit-loop OP7/ID3: whether the M gamma deficit is reproduced by independent spikes through the same readout.

## Test 2 (NULL-COH): T8B inter-unit coherence

- **Question A.** In each T8B run, does band coherence of each unit pair exceed the bias floor of the estimator? The design is 5 arms × 3 seeds × 3 pairs × 2 bands = 90 tests; the bands are 10–30 and 50–150 Hz.
- **Null A.**
  - Circularly shift one unit's 1 ms RWS series by a lag drawn uniformly from [1 s, span − 1 s].
  - 2000 draws.
  - Recompute the MSC (`e2_t8a.measures`).
  - p = (1 + #{null ≥ obs}) / 2001, with BH-FDR q = 0.05 over the 90 tests.
- **Question B.** The 24 reference-minus-control cells (results.tex, "7 of the 24"): does any dC survive an exact paired test?
- **Null B.**
  - Exact sign-flip over the 3 seeds.
  - The minimum attainable two-sided p is 2/8 = 0.25, so no cell can pass; the outcome is fixed before running.
  - No computation is run for B. The record states the bound and the n needed: 6 uncorrected (2/64), 10 with Bonferroni over 24 cells (2/1024 < 0.05/24).
- **Known-answer check.** Shift-null p for a pair with a planted common 40 Hz component must be < 0.01. For two independent Poisson series, p must be uniform: Kolmogorov–Smirnov p > 0.01 over 200 repeats.
- **Bearing.** A corrected count of coherence above the estimator floor (A); a stated bound on dC labels at n = 3 (B). Sensitivity result; sealed verdicts unchanged.

## Test 3 (EPH1-POWER): sensitivity of the EPH-1 positive control

- **Question.** What gain change in log a_u could EPH-1's positive-control test detect, and does the observed a300 − off result exclude ±10%?
- **Data.** off and a300, seeds 1–10. Endpoint log a_u per unit (`eph1_stage_b.log_a`; `e2_t8a.gain_null`), unchanged.
- **Units.** a_u is a power gain (`gain_null` fits log auto-spectrum ratios). g is defined as a power ratio: the plant scales unit u's RWS series by (1 + g)^(1/2), so log a_u shifts by log(1 + g). TOST bounds and MDE are in power-gain units; amplitude equivalents are stated beside them.
- **Plant.** g ∈ {0, 0.05, 0.10, 0.15, 0.20, 0.30} on unit u of the a300 runs.
- **Null and power.**
  - Null draws: sign-flip the centred observed d_i over the 10 seeds (2^10 = 1024 patterns, exhaustive). Power(g): add log(1 + g) to each sign-flipped draw.
  - Apply the sealed rule (`eph1_readouts.positive_control`, Bonferroni 0.0125) with seed keys kept as {1..10}; `stopped_a3` and `stopped_off` are taken from `eph1_stage_b.json` (all False) and held fixed. A draw with SE = 0 is counted as non-rejection and reported.
  - Report both per-module power and the sealed family power (any module rejects). MDE is the smallest g with power ≥ 0.8.
- **Equivalence.** TOST per module on the observed d_i, bounds ±log 1.1 in log power gain, α = 0.05/3 per side (Bonferroni over S, M, D).
- **Size (reported, not a gate).** At g = 0 the record reports the exact rejection rate of the sealed t-rule under the sign-flip null, per module and for the family. Under sign-flips of fixed |d_i| the t statistic is not t-distributed, so this rate is data-dependent (the reviewer's enumeration on the observed d_i gave S 0.0176, M 0.0078, D 0.0098) and is reported beside each power value.
- **Known-answer check.** The plant code must shift the per-seed log a_u by log(1 + g) to 1e-9 on every seed and module.
- **Bearing.** Separates readout insensitivity from a null effect for the failed positive control (owner item O17). Sensitivity result; the sealed EPH-1 verdict is unchanged.

## Test 4 (RWS-SCAN): dependence on V_ref and the GABA weight

- **Reduction (derived).**
  - With E_AMPA = 0 and E_GABA = −80 mV, `rws` is L_u = |V_ref| g_A(t) − α (80 + V_ref) g_G(t + 6 ms).
  - The overall scale cancels in R = P/max, so the grid acts through ρ = α (80 + V_ref)/|V_ref| alone. Baseline ρ = 1.65 × 15/65 = 0.381.
- **Grid.** V_ref ∈ {−70, −65, −60, −55} mV × α ∈ {1.0, 1.25, 1.5, 1.65, 2.0} gives 20 distinct ρ values, 0.143–0.909. This is one 1-D scan over ρ, not a 2-D result. The 6 ms delay is fixed (not scanned).
- **Data.** The 22 npz plus 3 weight_runs.
- **Outcomes.** r_ab, r_gm, r_proto, mid-depth gamma and `crossing_2se` per run and cell.
- **Decision.** The M gamma result is "weight-dependent" if either:
  - in some cell, r_gm ≥ 0.6 on at least 2 of 3 seeds of a reference family (t8_ref, t8b_ref); or
  - in some cell, mid-depth gamma ≥ 0.85.

  Otherwise "not weight-dependent over the grid". The rule is a maximum over 20 ρ values; it is descriptive with no multiplicity control, and the record reports the range of each outcome over ρ and every pass/fail flip. Sensitivity result; sealed verdicts unchanged.
- **Known-answer check.** The baseline cell must reproduce each run's stored verdict values (r_ab, r_gm, r_proto, crossing_2se) to 1e-9, and mid-depth gamma from `e2_mid_gamma.band_means` recomputed at baseline from the same npz.
- **Bearing.** Lit-loop OP5/ID5 and the "origin not verified" note at `e2_motif_figure.py`.

## Test 5 (T-SENS): small-sample quantiles in crossing_2se and halves

- **Question.** How many stored calls flip if 2 SE is replaced by t quantiles?
- **halves.**
  - All 166 `*_verdict.json` files (163 at n = 5, 3 at n = 9).
  - Jackknife dof are assumed m − 1 per half (1 and 2 at n = 5, 3 and 4 at n = 9); for the nonlinear r_proto this is an approximation, stated in the record.
  - The SE_diff dof follows Welch–Satterthwaite, with the threshold t_{0.975, ν} × SE_diff.
- **crossing_2se.**
  - The 64 `*_motif.json` files (diff_se and profiles at contacts −0.6 and +0.4), all at n = 5, use t_{0.975, 4} = 2.776. The three n = 9 runs have no motif file or npz, so crossing at n = 9 is not tested.
  - The 22 npz are recomputed per window.
  - The remaining verdict-only runs are not recoverable; the record lists them.
- **Output.** A flip table by family and n_windows. Sensitivity result; sealed verdicts unchanged.
- **Known-answer check.** With threshold 2.0, every stored call must be reproduced exactly.
- **Bearing.** Lit-loop OP6 (88.4% coverage at 4 dof) and ID4.

## Authorization needed

1. Hamm names the tests to run.
2. Seal each one: `SEAL_<ID>.md` plus input hashes, committed and pushed.
3. Execute, then independent review, then register the outputs.
