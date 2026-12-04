# LANSA next lineages: H05 (SST→PV) and H03 (density × SST/PV), design draft r2 (2026-12-03)

Status: DRAFT design, not a spec, not sealed, not authorized to run. Owner order 2026-12-03 (second message):
"Prepare the next scientific lineage around H05 and H03, prioritizing mechanistic identification over additional
correlation optimization. Develop falsifiable designs, controls, physiological constraints and resource estimates
before requesting seals." Every value marked ASSUMED is a proposal for the owner to fix at sealing.

Revision r2 applies the Neon mechanistic review of r1 (`1da580a`; 48/100, REVISE). Each finding was checked against
the source before use; the disposition table is at the end.

Shared lessons carried in (each with its source):
- A failed positive control stops a lineage without testing its hypothesis (`docs/receipts/eph1_result.md`):
  each lineage opens with a readout-sensitivity stage, and a STOP there leaves the hypothesis untested, not
  contradicted.
- Scored-map changes can be pure source gain (`docs/receipts/t8b_result.md`): every arm is read through the T8B
  gain-null decomposition (a_u, D_u, G, dC_uv, phi), not through r_ab and r_gm alone.
- Three seeds give a 95% t-interval 2.15 times the T8 rule bound (Table S6): seed counts below come from the
  per-seed SDs of the estimand each falsifier uses, and the intervals are prospectively specified.

## Lineage H05a: SST→PV weight at fixed counts

**Question.** Does the within-unit SST→PV synapse organize each unit's frequency composition, with SST and PV
counts and every other rule fixed? (LANSA-H05, untested within the model, owner-ratified 2026-12-03.)

**What the arm changes (OBSERVED in code).** `sst_pv` stays on the 8 ms `gaba` receptor, the same decay as
`pv_pv`; only `sst_e` moves to the 15 ms SST receptor (`jomission/laminar/caminos_stack.py:324-325`). H05a therefore
tests fast SST→PV inhibition, not slow SST kinetics. The LFP proxy weights sum onto E cells only
(`caminos_stack.py:398`), so SST→PV reaches the readout only through PV→E and the rest of the circuit. The weight
change is one parameter, but its dynamical effect is not local: removing SST→PV raises PV rate, which changes E and
SST through the other rules and, through 160 inter-unit E inputs per cell, the other units (INFERRED). That spread is
the mechanism under test, not a confound; the decomposition and Stage C separate how it acts.

**Estimand.** Per unit u, the paired change against ref on matched seeds of D_u (log alpha-beta/gamma power ratio
of the unit's source; primary), a_u, PV rate and PV-population peak frequency; secondary r_ab, r_gm, G, dC_uv.

**Physiological constraint.** Cortical SST cells inhibit PV cells, and PV→SST and SST→SST connections are weak
(review: Tremblay2016, in `refs.bib`, cited from recall and not re-read here; the primary paired-recording source,
Pfeffer et al. 2013, is not in `refs.bib` and is UNVERIFIED here). Weight scaling at 0 and 2 stays within the
model's rule set; arms that add PV→SST or SST→SST are counterfactual and go to H05b.

**Arms** (all layouts parse in `caminos_stack.variant`; the `wRUX` knob is built and has never been used in a run,
`docs/receipts/lansa_h05_reconciliation_2026-12-02.md`):

| arm | layout suffix on `e2_3unit_n4000_dens_k1_kd1_sst15` | role |
|---|---|---|
| ref | none | reference |
| pc | `wppS0_wppM0_wppD0` | stage A sensitivity: PV→PV removed in every unit (same `wRUX` path, same 8 ms PV-targeted receptor, no LFP-weight change) |
| sp0 | `wspS0_wspM0_wspD0` | principal: SST→PV removed in every unit |
| sp2 | `wspS2_wspM2_wspD2` | principal: SST→PV doubled in every unit |
| spD0 | `wspD0` | secondary, locality: SST→PV removed in D only (rho 2); not in the falsifier family |
| dc | `ipvS{x}_ipvM{y}_ipvD{z}` | stage C: DC current on PV calibrated to sp0's per-unit PV rates |

r1's pc (`ipva50`, +50 pA on every PV cell) is dropped: it could pass on a_u while D_u stayed blind, and its size
is a small fraction of the PV input change sp0 makes (Neon estimate ~0.8 mV against ~88-326 pA; INFERRED, not
re-derived here). pc has also never been run, so its own effect size is UNKNOWN.

**Stages.**
- 0, builder: red-first tests that `wspU0` and `wppU0` yield zero realized conductance on their rule in unit U,
  that zero-weight edges deliver zero conductance under the run's delivery route, and that every other rule's
  edges and weights stay bitwise equal; V0 schematic per arm.
- A, sensitivity: ref and pc on the test seeds. Paired D_u change under pc per unit, two-sided paired t, Holm over
  the 3 units at familywise 0.05. STOP (H05 stays untested with this readout) unless at least one unit is
  Holm-rejected with |mean| >= 0.25 (ASSUMED, half the SESOI). a_u is reported and not used for the gate.
- B, principal: sp0, sp2, spD0. V1 rasters before any score is read.
- C, mechanism separation (only if B classes an effect, below): calibrate dc on calibration seeds only, by a sealed
  rule (ASSUMED: grid of PV currents per unit, each unit's PV rate within 2% of sp0's), then run dc on the test
  seeds. dc is DC-excitability mimicry, not a pure rate control: it keeps SST→PV volleys and their conductance
  shunt, and it does not match PV rate variance, PV synchrony, E or SST rates. Those are reported per unit (E, PV,
  SST rates; PV CV and population synchrony; `gaba` and `gaba_sst` shares of the RWS proxy).
  phi_dc,u = (D_u(dc) - D_u(ref)) / (D_u(sp0) - D_u(ref)), computed only for units where sp0's mean |change| is
  at least the SESOI. phi in [0.8, 1.2] (ASSUMED): "reproduced by DC excitability"; phi in [-0.2, 0.2]: "not
  reproduced"; otherwise unresolved.

**Stop states (per run; ASSUMED bounds).** A run whose scored-window mean rate leaves E 0.1-50 Hz in any unit, or
drops PV or SST below 0.5 Hz in any unit, is labelled regime exit: reported with V1 rasters and excluded from the
falsifier. Reference E rates are 0.39-1.58 Hz (Results, T8). If more than a third of an arm's seeds exit the
regime, that arm is reported as regime exit and the falsifier is not computed for it.

**Missing seeds.** A run that fails (exception or non-finite output) is rerun once on the same seed and engine; if
it fails again it is recorded missing. The falsifier needs n >= 10 of 12 per arm; below that the arm is unresolved.

**Prediction and falsifier (within the model).** Primary family: {sp0, sp2} × {S, M, D}, 6 paired D_u changes,
each tested by a two-sided paired t (direction not predicted); Holm step-down on the 6 p-values at familywise 0.05
decides rejection. SESOI 0.5 in D_u (ASSUMED; T8B ratio arms moved D_S by -2.6 to -3.0 and D_D by 1.7 to 4.3), compared
with the sample mean. Each member is classed:
- effect: Holm-rejected and |mean| >= SESOI;
- small effect: Holm-rejected and |mean| < SESOI;
- null within SESOI: not Holm-rejected, and the plain 95% t-interval lies inside (-SESOI, SESOI);
- unresolved: anything else.

The classes are mutually exclusive (rejected or not) and exhaustive (unresolved takes the rest).

Supported if stage A passed and at least one member is an effect. Contradicted if stage A passed and all six are
null within SESOI; a member whose arm is a regime exit or below the missing-seed minimum is unresolved, so it
blocks contradiction (support stays possible from the other arm). The Holm family stays 6 when members are
excluded; an excluded member counts as not rejected. A small effect alone is reported as such and is
neither. spD0 is reported with plain intervals.

## Lineage H05b: reversed asymmetry (counterfactual; after H05a)

`ITEM03_SEAL_PROPOSAL.md:96` C4 planned "SST→PV removed; PV→SST and SST→SST added", never run. That bundles two or
three structural deltas. H05b is split into single-rule arms: +PV→SST, +SST→SST, then the combination. Each needs a
builder delta with its own red tests and qualification, so H05b is a separate lineage, sealed only after H05a, and
labelled counterfactual against the constraint above.

## Lineage H03: density × SST/PV factorial

**Question.** Do density and the SST/PV ramp jointly generate the crossover, beyond the sum of their single
effects? (LANSA-H03, candidate; joint sufficiency not established.) T8 ran three of four cells of a 2×2 (ref,
dflat, rflat; `SEAL_T8.md`); the double-flat cell was never run.

**Cells** (fresh test seeds, one engine, all rerun; the double-flat layout parses):

| | SST/PV ramp | SST/PV flat 0.794 |
|---|---|---|
| density (dens, kd) | ref `e2_3unit_n4000_dens_k1_kd1_sst15` | rflat `..._dens_k1_kd1_sst15_rhof0p794` |
| flat density | dflat `e2_3unit_n4000_k1_sst15` | dd `e2_3unit_n4000_k1_sst15_rhof0p794` (new) |

**Scope (OBSERVED from `caminos_stack.layout`).** E totals 12,000 in every cell. Column SST totals are not conserved:
ref 880, dflat 1025, rflat 996, dd 996; PV 1371, 1225, 1255, 1254. Flattening density adds 145 SST cells under the
ramp and none under the flat ratio, so the factorial is over the construction rules of `SEAL_T8.md:35-37`, not
over density and ratio as isolated quantities.

**Primary readout: crossing margin.** m_raw = min(-Δ_0, Δ_last), with Δ_c the alpha-beta minus gamma profile at
probe contact c, the quantity whose sign and 2-SE size the scorer's crossing test reads
(`scripts/e2_motif_figure.py:134`, `cross = dlt[0] < -2 se[0] and dlt[-1] > 2 se[-1]`). m_raw > 0 is a raw crossing.
T8B values (OBSERVED, recomputed from `results/laminar_e2/t8b_*_motif.json`, image bands, sum over cells): ref
0.111-0.127; dflat -0.019 to -0.006; rflat -0.054 to -0.038; paired ref - dflat 0.132 (SD 0.0014, n = 3).

**Estimands.** Main effects and I = (ref - dflat) - (rflat - dd) per seed, on two co-primary readouts:
- circuit level, I_u on D_u per unit (Holm over 3 units);
- readout level, I on m_raw.

I on m_raw alone cannot identify a circuit interaction: the probe map normalizes power across depth and m_raw is the
minimum of two terms, so I can be non-zero when unit-level composition adds (Neon's T8B estimate I(G) ≈ -0.06
assumes dd ≈ 0 by symmetry; INFERRED, dd never run). It is also close to foregone: with the T8B means, I = 0.180 +
m_raw(dd), so I < delta needs m_raw(dd) < -0.114, below every T8B cell (lowest -0.054; INFERRED, T8B on the same
host and engine). I is also reported on G, contrast_M, r_gm and the gain-null m_raw.

**Positive control.** ref - dflat on m_raw (T8B 0.132). STOP if its fresh-seed 95% t-interval includes 0 (readout or
engine drift).

**Prediction and falsifier.** Classes for I_u, with delta_D = 0.5 (ASSUMED, the H05a SESOI); rejection is Holm
step-down on the 3 two-sided paired-t p-values at familywise 0.05:
- super-additive: Holm-rejected, mean >= delta_D;
- sub-additive: Holm-rejected, mean <= -delta_D;
- additive: not Holm-rejected, and the plain 95% t-interval lies inside (-delta_D, delta_D);
- unresolved: anything else (including Holm-rejected with |mean| < delta_D).

Classes for I on m_raw, delta = 0.066, fixed now as half the T8B ref - dflat m_raw effect (not from test seeds),
plain 95% t-interval, no multiplicity (it decides nothing): super-additive: lower bound > 0 and mean >= delta;
sub-additive: upper bound < 0 and mean <= -delta; additive: interval inside (-delta, delta); unresolved: the rest.
- Joint generation within the model is supported if at least one unit's I_u is super-additive; contradicted if
  every I_u is additive or sub-additive; otherwise unresolved.
- The m_raw class is reported as readout-level joint sufficiency only, with m_raw(dd) and its interval; it decides
  nothing about the circuit.

dd's own m_raw interval is reported; r1's "dd shows no crossing on any seed" veto is dropped (uncalibrated). Stop
states and missing seeds follow H05a. I per seed needs all four cells on that seed, so n is the number of complete
seeds and must be >= 10 of 12; the Holm family stays 3.

## Seeds and power (DERIVED; scripts and their output in `docs/laminar_motif/design_h05_h03/`)

- H05a: per-seed D_u-change SDs in T8B are 0.07-0.41 (`results/laminar_e2/t8b_summary.json`, per_seed D, four
  arms × three units, each SD on 2 df). Power to reject at the Holm first step (t(1 - 0.05/12)), noncentral t
  (`power_wall.py`): at SD 0.413 and true mean change 0.5, 0.48 at n = 8, 0.81 at n = 12, 0.95 at n = 16; the
  change reaching 80% power is 0.68, 0.49, 0.41. At SD 0.32, n = 12 reaches 80% at 0.38. Proposal: n = 12, test seeds
  21-32. These SDs come from other arms on 2 df each; the one-sided 95% upper bound of a 2-df SD is 4.4 times the
  estimate; at the upper bounds of SDs 0.32 and 0.413 no n here has useful power (at the bound of SD 0.14, n = 12
  reaches 0.81 at a change of 0.75). Powers are per member at the first Holm step, upper tail only, and are power to
  reject. The effect class also needs the sample mean >= SESOI; class power (Monte Carlo, seed 0) at SD 0.413 and
  n = 12 is 0.49, 0.98, 1.00 at true changes 0.5, 0.75, 1.0, so a true change equal to the SESOI is classed an
  effect about half the time (first Holm step only, so a lower bound). Stage A estimates the pc - ref SD on 12 seeds before stage B is
  scored and reports the achieved power; n does not change after stage A unless a sealed extension rule says so
  (owner decision).
- Seeds 21-32 and 41-42 appear in no result file name: the largest seed in any `results/` file name is 10
  (OBSERVED, `find results -type f`).
- H03 I_u (decisive): I sums four independent cells, so SD(I_u) = √2 × the paired D_u SD, 0.20-0.58. Power at the
  first Holm step over 3 for I_u = 0.5 (`power_wall.py`): at paired SD 0.32, 0.54 at n = 8 and 0.82 at n = 12; at
  0.413, 0.33 and 0.57. Super-additive class power at SD(I_u) 0.584 and n = 12 is 0.45, 0.90, 1.00 at I_u 0.5,
  0.75, 1.0. Half-widths below are in `outputs.txt`. The additive class needs the plain interval inside ±0.5: at SD(I_u) 0.58 and n = 12 the
  half-width is 0.37, so it is reachable only when |mean I_u| < 0.13. Proposal: n = 12, seeds 21-32, the H05a
  seeds, sharing ref. Power at the larger SDs stays low; the extension rule (owner decisions) applies to both.
- H03 m_raw (readout level): cell SD ≤ 0.0087 in T8B, SD(I) = 2 × 0.0087, 95% half-width 0.011 at n = 12 against
  delta 0.066. On r_gm (T8 paired SD 0.154, driven by one ref seed; Table S6) the I half-width is 0.14 at n = 12.
- Calibration seeds 41-42.
- r_ab paired SDs in T8 are 0.013-0.038 (`paper/jomission_lansa/data/t8_paired_intervals.json`).

## Resources (DERIVED from the 15 T8B run records, vlix, 8 s, n4000, CPU: `wall_s.total` 239-475 s, median 463 s; `power_wall.py`)

The T8B records do not state how many runs ran in parallel; the batch times below assume a run's wall does not grow
at 11 parallel workers (ASSUMED).

| lineage | runs | wall at 11 parallel workers (INFERRED: batches × 463-475 s) |
|---|---|---|
| H05a A+B | ref, pc, sp0, sp2, spD0 × 12 = 60 | 6 batches, about 47 min |
| H05a C | calibration about 12 + dc × 12 = 24 | 3 batches plus serial calibration rounds, about 1-1.5 h |
| H03 | dflat, rflat, dd × 12 = 36 (ref shared) | 4 batches, about 32 min |

Storage: about 3.7 MB per `.npz` run. Host cap 11 workers, BLAS threads 1 (`~/.claude/rules/host.md`).

## Order and open decisions (owner)

1. Order: H03 first (no builder change, strong positive control, one new cell), then H05a stage 0, A, B, then C,
   then H05b. Sharing ref needs both seals before either runs.
2. ASSUMED values: SESOI 0.5 (H05a and H03 I_u), stage A floor 0.25, phi cuts 0.8-1.2 and ±0.2, dc rate tolerance
   2%, regime-exit bounds, n = 12 (H05a and H03), H03 m_raw delta 0.066 (fixed from T8B).
3. Whether to seal a seed-extension rule for H05a (for example n = 16 if the stage A pc - ref SD exceeds 0.41),
   decided before any stage B score is read.
4. The `mraw.py` inputs (T8B motif JSONs) are untracked and pinned only by SHA-256 in `outputs.txt`: track or
   archive them before sealing.
5. Engine: the version ruling that covers these runs (JaxFNE commit and delivery recorded per run, as in T8B).

## Disposition of the Neon review of r1 (2026-12-03)

| Neon finding | check | action |
|---|---|---|
| H03 support and contradiction overlap; delta from test seeds | OBSERVED in r1 text | rules made disjoint; delta fixed from T8B |
| pc passes on a_u; +50 pA too small; wrong mechanism | r1 gate OBSERVED; magnitudes INFERRED (Neon) | gate on D_u; pc = PV→PV removal |
| I on crossing margin mixes readout and circuit | normalization OBSERVED (`e2_scorer.py:66`); I(G) INFERRED | I reported on six readouts; circuit reading conditioned on D_u |
| power ignores D_u SDs and √2 for I | SDs recomputed (0.07-0.41) | n = 12 for H05a; √2 applied |
| moderate effect classed as contradicted; no multiplicity, stop or missing-seed rules | OBSERVED in r1 text | four classes, Holm over 6, stop and missing-seed rules |
| rate-matched control confounds shunt, SST volleys, synchrony; phi undefined | INFERRED, accepted | renamed DC mimicry, limits stated, phi defined with floor |
| column SST totals differ across cells | OBSERVED: 880, 1025, 996, 996 | scope statement |
| 8 ms `sst_pv`; RWS fixed V_ref and equal GABA weight | OBSERVED (`caminos_stack.py:324-325`, `e2_motif_figure.py:48,74`) | stated; GABA shares reported in C |
| H05b bundles deltas | OBSERVED | split |
| r_ab SD misquoted | OBSERVED 0.013-0.038 | corrected |
| E/PV regime collapse under sp0 or sp2 | INFERRED | regime-exit stop state |

## Disposition of the Sonnet evidence review of r2 (0764dbd; 62/100, no blocker)

| finding | check | action |
|---|---|---|
| half-widths given, not power; SDs on 2 df | true | noncentral-t power and 80%-power effect per SD (`power_wall.py`); 2-df uncertainty stated; extension rule to owner |
| H03 super-additive near-foregone on m_raw; readout floor | recomputed: I = 0.180 + m_raw(dd), flip at m_raw(dd) < -0.114 | circuit-level I_u on D_u decides; m_raw class readout-level only |
| "Holm-adjusted interval" undefined | true | Holm step-down on p-values decides rejection; classes restated, exclusivity stated |
| stage A gate: no multiplicity, no size floor | true | Holm over 3, floor 0.25 |
| wall-time source unscripted; seeds unchecked; motif inputs untracked | reviewer's 156-run filter mixes hosts and lengths | walls from the 15 T8B records (script); seeds checked in file names; tracking to owner list |

## Disposition of the Sonnet review of r2b (ef9c5c3)

| finding | check | action |
|---|---|---|
| H03 at n = 8 underpowered for I_u; no I_u power given | true: 0.54 and 0.33 at I_u = 0.5, paired SDs 0.32 and 0.413 | I_u power in `power_wall.py`; H03 to n = 12, seeds shared with H05a |
| H03 means: 0.177 and -0.111 mix rounded and unrounded values | true | 0.180 and -0.114 from the T8B means |
| H03 classes: plain and Holm intervals mixed | true | I_u: Holm step-down rejection, additive by plain interval; m_raw: plain interval only |
| an excluded arm could let H05a read Contradicted | true | excluded arm is unresolved and blocks contradiction |
| "no n has useful power" too broad | true at the SD 0.14 bound (0.81 at 0.75, n = 12) | restricted to the SD 0.32 and 0.413 bounds |
| suggested SD(I_u) = 2 × paired SD | rejected: I sums four cells, each cell SD = paired SD / √2, so SD(I_u) = √2 × paired SD | kept |
| `power.py` superseded by `power_wall.py` | true | removed; `outputs.txt` regenerated |

## Disposition of the review of r2c (f5029af; PUSH-OK)

| finding | check | action |
|---|---|---|
| quoted powers are power to reject, not to be classed an effect (mean >= SESOI not modelled) | true | class power by Monte Carlo in `power_wall.py`; stated for H05a and H03 I_u |
| half-widths 0.37, 0.011, 0.14 produced by no script | true | added to `power_wall.py` and `outputs.txt` |
| Holm family under exclusion; H03 seeds with a missing cell | true | family fixed (6, 3), excluded counts as not rejected; I_u n = complete seeds >= 10 |
