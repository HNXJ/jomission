# LANSA next lineages: H05 (SST→PV) and H03 (density × SST/PV), design draft r6 (2026-12-03)

Status: DRAFT design, not a spec, not sealed, not authorized to run. Revision r6 applies the closure reviews of
r5: Neon 96/100 SEAL-READY, Sonnet 90/100 REVISE (disposition at the end). Revision r5 applies the Neon (84/100) and
Sonnet (88/100) closure reviews of r4, both REVISE (disposition at the end). Revision r4 applies the Neon closure
review of r3 (70/100, REVISE). Revision r3 applies the owner rulings of
2026-12-03 ("LANSA — owner decision recommendations"): H03 first, then H05a, sharing ref; H03 joint generation
separated from non-additivity, with two-sided interaction inference; fixed n = 16 paired seeds 21-36, calibration
seeds 41-42, no adaptive extension; H05a thresholds adopted, phi categories descriptive; JaxFNE `41beee6` preferred,
with route-specific parity verified; T8B inputs archived; regime exits and missingness explicit outcomes; the stage C
calibration algorithm fully specified. Earlier text: Owner order 2026-12-03 (second message):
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
  gain-null decomposition (a_u, ΔB_u, G, dC_uv, phi; T8B's own name for ΔB_u is -D), not through r_ab and r_gm alone.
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

**Estimand.** Per unit u, B_u = log(alpha-beta / gamma power) of the unit's source in one arm (`scripts/e2_t8a.py`,
`B`), and its paired change against ref on matched seeds, ΔB_u = B_u(arm) - B_u(ref) (primary); a_u, PV rate and
PV-population peak frequency; secondary r_ab, r_gm, G, dC_uv. T8B's `D` field is B_u(ref) - B_u(control)
(`scripts/e2_t8a.py:95`), i.e. -ΔB_u; T8B values below are converted to ΔB_u.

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

r1's pc (`ipva50`, +50 pA on every PV cell) is dropped: it could pass on a_u while B_u stayed blind, and its size
is a small fraction of the PV input change sp0 makes (Neon estimate ~0.8 mV against ~88-326 pA; INFERRED, not
re-derived here). pc has also never been run, so its own effect size is UNKNOWN.

**Stages.**
- 0, builder: red-first tests that `wspU0` and `wppU0` yield zero realized conductance on their rule in unit U,
  that zero-weight edges deliver zero conductance under the run's delivery route, and that every other rule's
  edges and weights stay bitwise equal; V0 schematic per arm. Engine parity on JaxFNE `41beee6` (event delivery),
  seed 1, 8 s, before any test seed: ref is already bitwise equal to `t8b_ref` s1
  (`docs/receipts/eph1_engine_parity_2026-12-02.md`, check 1); four further smokes, each compared with
  `scripts/t8a_compare.py --npz`: dflat and rflat against `t8b_dflat` s1 and `t8b_rflat` s1, and the identity
  layouts `wspS1_wspM1_wspD1` and `ipvS0_ipvM0_ipvD0` against `t8b_ref` s1. Each must have
  `npz_bitwise_equal` true in the printed JSON (the script's exit code tests only `gate_pass`,
  `scripts/t8a_compare.py:47`, so it is not the check); any failure is a STOP (engine route
  not established for that knob). The identity smokes test only that the layouts parse to the ref configuration
  (`wsp` x1 multiplies by 1.0, `caminos_stack.py:328`; `ipv` 0 attaches zero drive, `:225,345`), not the routes at
  non-identity values. For those: red-first builder tests that `wspU2` doubles realized `sst_pv` conductance in unit
  U only, and that `ipvS100` and `ipvSm100` add +100 and -100 pA to S PV cells only, with the sign and units of the
  engine's drive input and no change elsewhere; and cross-engine smokes, 1 s, seed 1, on T8B's JaxFNE `351f6048` and
  on `41beee6`, of ref, `wspS0_wspM0_wspD0`, `wspS2_wspM2_wspD2`, `wppS0_wppM0_wppD0`, `ipvS100_ipvM0_ipvD0`,
  `ipvSm100_ipvM0_ipvD0` and dd. A 1 s run yields no verdict file, which `t8a_compare.py` opens, so these use the
  same array test on the `.npz` alone (same keys, every array equal, as `t8a_compare.same`). Each engine pair must
  be equal (parity), and each non-ref smoke must differ from the 1 s ref on `41beee6` (non-null: a route both
  engines ignored would pass parity), with S PV spike count above ref for `ipvS100` and below for `ipvSm100`; any
  failure is a STOP. These rest on `351f6048`'s own correctness for the knobs, which no earlier run establishes
  (stated gap; the builder tests are the direct check).
- A, sensitivity: pc first on calibration seeds 41-42; if either run is a regime exit or missing (stop states
  below), STOP (H05 untested with this control; pc never ran, and PV→PV removal may destabilize S, where PV
  outnumber SST 4:1, `design_h05_h03/outputs.txt:46`; INFERRED). Then ref and pc on the test seeds. ΔB_u under pc per unit, two-sided paired t, Holm over
  the 3 units at familywise 0.05. STOP (H05 stays untested with this readout) unless at least one unit is
  Holm-rejected with |mean| >= 0.25 (half the SESOI; owner-adopted 2026-12-03). a_u is reported and not used for the gate.
- B, principal: sp0, sp2, spD0. V1 rasters before any score is read.
- C, mechanism separation. Runs only if at least one unit's sp0 member is classed effect (which already requires
  the valid-seed rule on ref and sp0); otherwise C is not run and phi is not computed (reported as such). Calibrate
  dc on calibration seeds 41-42 only, then run dc on the test seeds. All three units are calibrated and must pass,
  because dc mimics sp0's PV rate change in every unit and the units couple; a unit without an effect still fixes
  its own current. Calibration algorithm (every choice fixed here; PV rate = scored-window 2-8 s mean PV rate of the
  unit; rate_u is its mean over seeds 41 and 42, rate_u,s its value on seed s; every calibration run is checked
  against the stop states on each seed). STOP (calibration failed, dc not run, every phi unresolved) on: a missing
  run; an exit of sp0 or ref on seed 41 or 42; r*_u < 0.5 Hz; or, at a probe point (outer end or round), an exit other
  than a PV bound. A probe point where a unit's PV rate leaves its bounds on either seed is not a STOP: that unit's
  rate counts as below r*_u (PV < 0.5 Hz) or above it (PV > 100 Hz) for steps 2 and 3, and the point cannot be
  chosen in step 4. An E or SST exit at a probe point carries no per-unit direction and stays a STOP; at ±200-400
  pA it is plausible (removing PV drive disinhibits E; INFERRED, no PV-current run exists), so the bracket can cost
  stage C. That loss is accepted here and listed in open decision 1.
  1. Targets: sp0 on seeds 41-42 gives r*_u and r*_u,s. Reference: ref on seeds 41-42 gives r0_u. A unit with
     |r*_u / r0_u - 1| <= 0.02 is fixed at x_u = 0 and not bisected.
  2. Bracket per other unit: [L_u, H_u] = [0, 400] pA if r*_u > r0_u, else [-400, 0] pA (400 ASSUMED; Neon's
     estimate of sp0's PV input change is 88-326 pA, INFERRED). Run the outer ends (`ipvS±400_...`, `m` for minus);
     STOP as above if rate_u < r*_u at +400 or rate_u > r*_u at -400 for any bisected unit. If all three units are
     fixed, dc equals ref: dc is not run and phi is reported as "PV rate unchanged by sp0", not computed.
  3. Eight rounds. Each round sets x_u = (L_u + H_u) / 2, rounded to 0.1 pA (token `p` for the point, e.g.
     `ipvS12p5`, `caminos_stack.py:80`), for all bisected units at once, runs `ipvS{x_S}_ipvM{x_M}_ipvD{x_D}` on
     seeds 41-42, then per unit sets L_u = x_u if rate_u < r*_u, else H_u = x_u (PV rate increasing in its own
     current, ASSUMED; the rule holds for either bracket sign). Resolution 400 / 2^8 = 1.6 pA.
  4. Candidates are the outer-end point and the eight round points with no exit on either seed and, on each seed s,
     max_u |rate_u,s / r*_u,s - 1| <= 0.05 (seed-matched; per-seed bound ASSUMED; it stops seed errors cancelling in
     the mean); max_u runs over all three units, fixed ones included, since coupling moves their rates. Take the
     candidate with the smallest max_u |rate_u / r*_u - 1| (ties: the earlier round). If a
     candidate exists and that value is <= 0.02, its currents are dc; otherwise STOP: calibration outside tolerance,
     dc not run, phi unresolved.
  Units are updated together because they couple through inter-unit E inputs. Per-unit monotonicity of PV rate in
  its own current is ASSUMED. Coupling or non-monotonicity can move a unit's root out of its shrinking bracket; the
  procedure then ends in the step-4 STOP, never in a silent wrong value, because acceptance tests the realized rates
  of the chosen point. A collapsed state reaching r*_u is excluded because the chosen point must have no exit. Calibration costs 22 runs (sp0,
  ref, outer end, 8 rounds; 2 seeds each) in 10 serial batches (sp0 and ref in one). On the test seeds the realized
  match, |mean rate_u(dc) / mean rate_u(sp0) - 1| over the seeds valid in both, is reported per unit beside phi. dc is DC-excitability mimicry, not a pure rate control: it keeps SST→PV volleys and their conductance
  shunt, and it does not match PV rate variance, PV synchrony, E or SST rates. Those are reported per unit (E, PV,
  SST rates; PV CV and population synchrony; `gaba` and `gaba_sst` shares of the RWS proxy).
  phi_dc,u = mean ΔB_u(dc) / mean ΔB_u(sp0), a ratio of means over the seeds valid in ref, sp0 and dc, computed only
  for units whose sp0 member is classed effect and whose mean ΔB_u(sp0) on these seeds is at least the SESOI in
  size (else phi unresolved). phi in [0.8, 1.2]: "reproduced by DC excitability"; phi in [-0.2, 0.2]: "not reproduced";
  otherwise unresolved. These categories are descriptive (owner ruling); phi is reported with a 95% percentile
  interval from a paired bootstrap over those seeds (10,000 resamples, seed 0), and the category is read from the point value.
  A resample whose mean ΔB_u(sp0) is below half the SESOI in size (zero included) or opposite in sign to the point
  estimate is counted, not dropped; its fraction is reported, and at 2.5% or more the interval is reported as
  unbounded.

**Stop states (per run; operational bounds, owner-adopted 2026-12-03, not a physiological validation).** A run whose scored-window mean rate leaves E 0.1-50 Hz in any unit, or
drops PV or SST below 0.5 Hz in any unit, or raises PV or SST above 100 Hz in any unit (upper bound ASSUMED,
proposed for owner adoption; T8B ref sampled-cell rates PV 5.7-22.7 Hz, SST 4.8-9.8 Hz, seeds 1-3,
`results/laminar_e2/t8b_ref_n4000_s{1,2,3}_T8.npz`), is labelled regime exit: reported with V1 rasters and excluded
from the falsifier. Reference E rates are 0.39-1.58 Hz (Results, T8).

**Missing seeds.** A run that fails (exception or non-finite output) is rerun once on the same seed and engine; if
it fails again it is recorded missing.

**Valid-seed rule.** A seed is valid for an arm if its run is neither a regime exit nor missing. Every estimate needs
at least 14 of the 16 test seeds valid in all arms it uses: both arms for a paired ΔB_u (H05a, stage A), all four
cells for I_u (H03b), the cell for an H03a cell outcome, and ref, sp0 and dc for phi_dc,u. Below 14 the estimate is
unresolved. Invalid seeds (exits plus missing) are counted per arm over all 16 test seeds. An estimate that uses an
arm with more invalid seeds than ref has (for an H03a cell, a cell with more than ref) cannot yield "null within
SESOI", "additive" or "absent" (classed unresolved), because the surviving seeds are a selected subset; an effect or
"present" may still be classed.

**Exits and missingness are outcomes.** Per arm and seed, the run's status (valid, regime exit with the unit and
rate that left the bounds, missing) is reported in the result table. Paired effects use the valid seeds; they are
conditional on staying in the regime, so each is reported with the exit counts beside it and is not read as the
arm's effect on all seeds.

**Prediction and falsifier (within the model).** Primary family: {sp0, sp2} × {S, M, D}, 6 paired ΔB_u,
each tested by a two-sided paired t (direction not predicted); Holm step-down on the 6 p-values at familywise 0.05
decides rejection. SESOI 0.5 in ΔB_u (provisional, owner-adopted 2026-12-03; the T8B ratio arms gave ΔB_S +2.6 to +3.0 and ΔB_D
-1.7 to -4.3, `design_h05_h03/outputs.txt:4-5`), compared
with the sample mean. Each member is classed:
- effect: Holm-rejected and |mean| >= SESOI;
- small effect: Holm-rejected and |mean| < SESOI;
- null within SESOI: not Holm-rejected, and the plain 95% t-interval lies inside (-SESOI, SESOI);
- unresolved: anything else.

The classes are mutually exclusive (rejected or not) and exhaustive (unresolved takes the rest).

Supported if stage A passed and at least one member is an effect. Contradicted if stage A passed and all six are
null within SESOI; a member left unresolved by the valid-seed rule blocks contradiction (support stays possible from the other arm). The Holm family stays 6 when members are
excluded; an excluded member counts as not rejected. A small effect alone is reported as such and is
neither. spD0 is reported with plain intervals.

## Lineage H05b: reversed asymmetry (counterfactual; after H05a)

`ITEM03_SEAL_PROPOSAL.md:96` C4 planned "SST→PV removed; PV→SST and SST→SST added", never run. That bundles two or
three structural deltas. H05b is split into single-rule arms: +PV→SST, +SST→SST, then the combination. Each needs a
builder delta with its own red tests and qualification, so H05b is a separate lineage, sealed only after H05a, and
labelled counterfactual against the constraint above.

## Lineage H03: density × SST/PV factorial

**Question.** Do the density rule and the SST/PV ramp jointly generate the crossover, and do their effects on the
units' frequency composition add? (LANSA-H03, candidate; joint sufficiency not established.) T8 ran three of four cells of a 2×2 (ref,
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

**Two questions, kept apart (owner ruling 2026-12-03).** Joint generation asks which cells show the crossover;
non-additivity asks whether the two rules' effects on the unit composition add. Two rules can jointly generate a
crossover through additive effects, and a non-zero interaction does not by itself establish joint sufficiency, so
neither answer decides the other.

**H03a, joint generation (cell outcomes; readout m_raw).** Per cell, the m_raw mean with its plain 95% t-interval
over seeds, and the number of seeds whose scorer crossing (2 SE) holds. A cell is "crossover present" if the lower
bound > 0, "absent" if the upper bound < 0, otherwise unresolved; a cell below the valid-seed rule is unresolved.
Cells: ref = density rule and ramp; dflat = ramp only; rflat = density rule only; dd = neither. The pattern is read
by the first matching row (P present, A absent, U unresolved, - any):

| order | ref | dd | dflat, rflat | pattern |
|---|---|---|---|---|
| 1 | A | - | - | not generated: joint generation contradicted for this construction on fresh seeds |
| 2 | U | - | - | unresolved |
| 3 | P | P | - | baseline crossover: the neither-rule cell crosses, so neither rule is needed (dflat, rflat reported; ref P, dd P with dflat and rflat both A flagged non-monotone) |
| 4 | P | A or U | at least one P | single-rule generation: dflat P, the ramp suffices alone; rflat P, the density rule suffices alone (dd reported) |
| 5 | P | A | both A | conjunctive generation: both rules needed, together sufficient, within the model for these construction rules |
| 6 | P | - | - | unresolved (the rest) |

The rows are exclusive by order and exhaustive (row 6). m_raw > 0 has no magnitude floor; the scorer's 2-SE crossing
count is reported beside each cell. No multiplicity correction: H03a reads four cell outcomes against this fixed
table.

**Positive control.** ref - dflat on m_raw (T8B 0.132). STOP if its fresh-seed 95% t-interval includes 0 (readout or
engine drift).

**H03b, non-additivity (circuit level; decides non-additivity only).** I_u = B_u(ref) - B_u(dflat) - B_u(rflat) + B_u(dd) per seed and
unit, two-sided paired t, Holm step-down over the 3 units at familywise 0.05, delta_D = 0.5 (the H05a SESOI):
- non-additive: Holm-rejected and |mean| >= delta_D;
- small non-additivity: Holm-rejected and |mean| < delta_D;
- additive: not Holm-rejected, and the plain 95% t-interval lies inside (-delta_D, delta_D);
- unresolved: anything else.
The sign of I_u is reported and given no mechanistic meaning: each rule moves B_u in opposite directions in S and D,
and the two rules oppose each other in every unit (T8B ΔB_u, S/M/D: rflat +2.57/-0.47/-1.69, dflat -1.03/+0.13/+0.24;
`design_h05_h03/outputs.txt:2,4`), so a direction per unit is not predicted. No H03b class contradicts joint
generation. Lineage class: non-additive if at least one unit is non-additive; additive if all three are additive;
otherwise small non-additivity if at least one unit is, else unresolved.

**Readout-level interaction.** I on m_raw, two-sided, delta = 0.066 (half the T8B ref - dflat m_raw effect, fixed
before any test seed), plain 95% t-interval, no multiplicity, the same four classes. It is reported, not decisive:
the probe map normalizes power across depth and m_raw is the minimum of two terms, so I can be non-zero when the
unit composition adds (Neon's T8B estimate I(G) ≈ -0.06 assumes dd ≈ 0; INFERRED). With the T8B means I = 0.180 +
m_raw(dd), so it mostly measures dd's own m_raw: I < delta needs m_raw(dd) < -0.114, below every T8B cell (lowest
-0.054; INFERRED, T8B on the same host and engine). I is also reported on G, contrast_M, r_gm and the gain-null m_raw.

r1's "dd shows no crossing on any seed" veto is dropped (uncalibrated). Stop states, exits and missing seeds follow
H05a. I per seed needs all four cells on that seed, so n is the number of complete seeds and must be >= 14 of 16;
all three units share that complete-seed set, so the Holm family is 3. H03a cell outcomes use each cell's valid
seeds. Scope: the density rule sets each unit's counts and, through p = K/N_E and kd, its local in-degree, and the
ramp sets SST and PV counts within it (`caminos_stack.py:190-197`; counts in Scope above), so I_u includes that multiplicative count and
in-degree interaction of the construction rules.

## Seeds and power (DERIVED; scripts and their output in `docs/laminar_motif/design_h05_h03/`)

Fixed n = 16 paired seeds, test seeds 21-36, calibration seeds 41-42, shared by H03 and H05a (owner ruling
2026-12-03). No adaptive extension: n is not changed after any result. Seeds 21-36 and 41-42 appear in no result
file name (OBSERVED, `find results -type f`; the largest seed in any name is 10).

- H05a: per-seed ΔB_u SDs in T8B are 0.07-0.41 (`results/laminar_e2/t8b_summary.json`, per_seed D, four
  arms × three units, each SD on 2 df). Power to reject at the first Holm step (t(1 - 0.05/12)), noncentral t,
  upper tail (`power_wall.py`): at SD 0.413 and true change 0.5, 0.48, 0.81 and 0.95 at n = 8, 12 and 16; the change
  reaching 80% power is 0.68, 0.49 and 0.41. The effect class also needs the sample mean >= SESOI: class power
  (Monte Carlo, seed 0; first Holm step only, so a lower bound) at SD 0.413 and n = 16 is 0.50, 0.99 and 1.00 at
  true changes 0.5, 0.75 and 1.0. At a true change equal to the SESOI, about half of samples fall below it at any
  n, so class power there stays near 0.5. The SDs come from other arms on 2 df each; the one-sided 95% upper bound
  of a 2-df SD is 4.4 times the estimate, and at the upper bounds of SDs 0.32 and 0.413 power at n = 16 is 0.05-0.45
  for changes 0.5-1.0. Stage A reports the pc - ref SD and the achieved power.
- H03b I_u: I sums four independent cells, so SD(I_u) = √2 × the paired ΔB_u SD, 0.095-0.58. Power to reject at the
  first Holm step over 3 for I_u = 0.5: 0.94 at paired SD 0.32 and 0.76 at 0.413 (n = 16). Non-additive class power
  at SD(I_u) 0.584, one tail: 0.50, 0.95 and 1.00 at |I_u| 0.5, 0.75 and 1.0. The additive class needs the plain
  interval inside ±0.5; at SD(I_u) 0.584 the half-width is 0.31, so it is reachable only when |mean I_u| < 0.19.
- H03a and readout-level I: cell SD of m_raw ≤ 0.0087 in T8B; SD(I) = 2 × 0.0087, 95% half-width 0.009 at n = 16
  against delta 0.066. On r_gm (T8 paired SD 0.154, driven by one ref seed; Table S6) the I half-width is 0.12.
- r_ab paired SDs in T8 are 0.013-0.038 (`paper/jomission_lansa/data/t8_paired_intervals.json`).

## Resources (DERIVED: `power_wall.py` on the 15 T8B run records, vlix, 8 s, n4000, CPU, `wall_s.total` 239-475 s, median 463 s)

Wall per batch is one run's wall at 11 parallel workers; the T8B records do not state their parallelism, so no
inflation at 11 workers is ASSUMED. Runs on JaxFNE `41beee6`, event delivery.

| stage | runs | batches | wall (median-max run wall) |
|---|---|---|---|
| stage 0 identity smokes (dflat, rflat, `wspS1_wspM1_wspD1`, `ipvS0_ipvM0_ipvD0`; seed 1, 8 s) | 4 | 1 | 8 min |
| stage 0 cross-engine smokes (ref, wsp 0, wsp 2, wpp 0, `ipvS100`, `ipvSm100`, dd on `351f6048` and `41beee6`; seed 1, 1 s; costed as 8 s) | 14 | 2 | ≤ 16 min |
| shared ref, seeds 21-36 | 16 | 2 | 15-16 min |
| H03: dflat, rflat, dd | 48 | 5 | 39-40 min |
| H05a A: pc pre-check, seeds 41-42 | 2 | 1 | 8 min |
| H05a A: pc | 16 | 2 | 15-16 min |
| H05a B: sp0, sp2, spD0 | 48 | 5 | 39-40 min |
| H05a C calibration: sp0 and ref, outer end, 8 rounds, seeds 41-42 | 22 | 10 (serial) | 77-79 min |
| H05a C: dc | 16 | 2 | 15-16 min |
| total | 186 | 30 | 3.9-4.0 h wall; 21.1 run-hours at the mean wall (upper bound: 1 s smokes costed as 8 s) |

Stage C runs only if sp0 has an effect member; without it, 148 runs and 18 batches. Storage about 3.7 MB per `.npz`
(T8B mean), about 0.69 GB for 186 runs. Host cap 11 workers, BLAS threads 1 (`~/.claude/rules/host.md`).

## T8B inputs (archived 2026-12-03)

`mraw.py` reads the 15 `results/laminar_e2/t8b_*_n4000_s?_T8_motif.json`; `du_sd.py` reads
`results/laminar_e2/t8b_summary.json` (tracked). Byte copies of the 15 motif JSONs are tracked in
`design_h05_h03/t8b_inputs/` (154 kB; outside `results/`, whose tracked JSONs must be registered); `mraw.py
docs/laminar_motif/design_h05_h03/t8b_inputs` gives the same output. `design_h05_h03/t8b_inputs_sha256.txt` holds
the SHA-256 of the 15 originals, the 15 copies, the 15 run `.npz` files they are computed from (gitignored, 56 MB)
and `t8b_summary.json`; `sha256sum -c` from the repository root checks all 46 where the files are present (OK on
2026-12-03). Retrieval: each motif JSON is
regenerated from its run with `python scripts/e2_motif_figure.py <TAG> 2`, given `results/laminar_e2/<TAG>.npz` and
`<TAG>.json`; on 2026-12-03 this reproduced `t8b_ref_n4000_s1_T8_motif.json` byte for byte in a shared clone at
`a37f164` (SHA-256 `8912f8f9...abf8c1f5`).

## Order and open decisions

Ruled (owner, 2026-12-03): order H03 first, then H05a A, B, C, then H05b; stage 0 (builder tests and parity
smokes, shared by both) runs before any test seed of either; ref shared, so both seals precede
any ref run. SESOI 0.5 (H05a and H03b), stage A floor 0.25, phi cuts (descriptive), dc tolerance 2%, regime-exit
bounds (operational, not physiological validation), n = 16 fixed, engine `41beee6` preferred, T8B inputs archived.

Open for the seals:
1. ASSUMED values not yet ruled: H03 m_raw delta 0.066; stage C bracket ±400 pA, eight rounds, per-seed
   calibration bound 5%; PV and SST upper regime bound 100 Hz; phi bootstrap threshold 2.5% and bad-resample cut SESOI/2; stage C
   no-bisection band 2%; acceptance that an E or SST exit at a probe point ends stage C (alternative: a smaller
   bracket, which risks the outer-end STOP). ASSUMED premises:
   PV rate increasing in its own current (stage C); fresh ref on `41beee6`, seeds 21-36, comparable to T8B on
   `351f6048` (parity shown for ref seed 1, 8 s; it underlies the positive control, delta 0.066 and every SD);
   T8B SDs on 2 df transfer to the sp0, sp2 and dc arms; no wall inflation at 11 workers.
2. Engine authority: `41beee6` route parity is tested in stage 0 (identity smokes, cross-engine smokes against
   `351f6048` at non-identity values, builder tests); the owner ruling that covers it for these lineages is to be
   recorded in each seal.
3. LFP proxy (`docs/receipts/mazzoni_rws_sign_2026-12-03.md`): the model's proxy subtracts the scaled GABA term,
   Mazzoni 2015's RWS adds its magnitude. Both lineages read B_u, m_raw and the probe map through that proxy, so the
   seals must name which form they use: the sealed form (continuity with T8B, which every SESOI, SD and power figure
   here comes from), or the paper's form (a new readout with no T8B calibration: SDs and power would have to be
   recomputed from the saved T8B conductances before sealing, no new simulation). Recommendation: the sealed form,
   with the paper's form reported descriptively from saved conductances.

Not adopted from Neon r3: replacing simultaneous bisection with damped secant updates. Bisection keeps the
algorithm fixed in advance with no step size to choose; a root lost to coupling ends in the step-4 STOP on realized
rates, not in a wrong dc, so the risk is a lost stage C, not a wrong phi.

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

## Owner rulings applied in r3 (2026-12-03)

| ruling | change |
|---|---|
| H03: joint generation is not super-additivity | H03a cell-outcome patterns on m_raw; H03b two-sided non-additivity on I_u; no H03b class contradicts joint generation; sign reported without mechanistic meaning |
| fixed n = 16, seeds 21-36, calibration 41-42, no extension | seeds, power and resources recomputed (`power_wall.py`); extension rule removed; missing-seed minimum 14 of 16 |
| H05a thresholds; phi descriptive | adopted; phi with paired bootstrap 95% interval |
| engine `41beee6`, route parity | stage 0 parity smokes for dflat, rflat, `wsp` and `ipv` identity layouts |
| exits and missingness explicit; conditional effects | per-seed status table; paired effects on seeds valid in both arms, with exit counts |
| stage C algorithm before sealing | bracket, eight-round simultaneous bisection, selection and stop rules fixed |
| archive T8B inputs | motif JSONs tracked; `t8b_inputs_sha256.txt`; regeneration checked byte for byte |

## Disposition of the Neon closure review of r3 (c20592d; 70/100, REVISE)

Each finding was checked against the cited code or file before use.

| finding | check | action |
|---|---|---|
| B1 identity smokes test no route at non-identity values | true (`caminos_stack.py:328`, `:225,345`) | builder tests for `wspU2` and `ipvS100`; cross-engine smokes `351f6048` vs `41beee6` at wsp 0, wsp 2, wpp 0, `ipvS100`, dd; stated gap: `351f6048`'s own correctness |
| B2 D_u collides with `e2_t8a.py` (`D` = B(ref) - B(arm)); quoted T8B signs reversed; dflat opposition omitted | true (`e2_t8a.py:95`; `outputs.txt:2,4`) | B_u and ΔB_u = B_u(arm) - B_u(ref); signs converted; sign caveat cites both rules; H03b lineage class added |
| B3 stage C: trigger, bracket lower end, exits during calibration, phi definition, seed cancellation | true | trigger on an sp0 effect; ref on 41-42 and a per-unit bracket side, ±400 pA; exits and missing runs STOP calibration; per-seed bound 5%; phi a ratio of means on ref ∩ sp0 ∩ dc valid seeds, percentile bootstrap; realized dc rate match on test seeds reported |
| B3 simultaneous bisection unsound under coupling | partly: a root can leave the bracket | not adopted (Order and open decisions): failure ends in the step-4 STOP on realized rates |
| M4 H03a patterns not exhaustive; (P, P, P, P) misread | true | ordered table with baseline crossover and an exhaustive last row |
| M5 > 1/3 exit rule vs n >= 14; no PV/SST upper bound | true | one valid-seed rule (>= 14 of 16 valid in every arm an estimate uses); differential exits block null and additive classes; PV/SST <= 100 Hz (ASSUMED) |
| M6 pc never run; S PV:SST 4:1 | true (`outputs.txt:46`) | pc pre-check on seeds 41-42 before the test seeds; exit is a STOP |
| m7 Holm family under exclusion; in-degree interaction | true | family 3 on one complete-seed set; scope note added |
| r3 m `t8a_compare.py` exits 0 on `gate_pass` alone | true (`:47`) | the check reads `npz_bitwise_equal` from the JSON |
| `p` decimal token | true (`caminos_stack.py:80`) | named in step 3 |

## Disposition of the Neon (84/100) and Sonnet (88/100) closure reviews of r4 (ad7f99a; both REVISE)

Neon judged the declined simultaneous bisection sound: a wrong dc fails closed in the step-4 STOP. Each finding was
checked against the cited text or code before use.

| finding | source | check | action |
|---|---|---|---|
| step 3 update inverted for a negative bracket | Neon blocker, Sonnet major | true: with [L, H] = [-400, 0], "r0 side" discards the root half | L_u = x_u if rate_u < r*_u, else H_u = x_u, valid for both bracket signs under per-unit monotonicity (ASSUMED) |
| 1 s smokes cannot use `t8a_compare.py`; parity alone vacuous if both engines ignore the drive; negative drive untested | Neon major | true (`t8a_compare.py:26-27`; a 1 s run writes no `_verdict.json`) | npz-only bitwise check; non-null check against 1 s ref with the S PV spike-count sign; `ipvSm100` builder test and smoke; ref added to the smokes (14 runs) |
| calibration exit STOP contradicts step 4's exit filter | Neon major | true | any exit or missing calibration run is an immediate STOP; step 4 filter removed |
| calibration cost 24 runs, 11 batches | Neon major, Sonnet minor | true: 2 + 2 + 2 + 16 = 22 runs, 10 batches | `power_wall.py` STAGES fixed, `outputs.txt` regenerated; total 186 runs, 30 batches with the 14 smokes |
| order puts stage 0 after H03 | Neon minor | true | stage 0 shared and first, then H03, then H05a A, B, C |
| per-seed target ambiguous; `outputs.txt:44` stale; pc pre-check omits missing | Neon minor, Sonnet minor (citation) | true (`outputs.txt:46`) | seed-matched r*_u,s; realized match a ratio of means; citation :46; "or missing" added |
| valid-seed wording; exits plus missing; H03a absent | Neon minor | true | rule counts exits plus missing and blocks "absent"; contradiction line cites the rule |
| phi denominator near 0 or sign-flipped in bootstrap | Sonnet minor | true | requires mean ΔB_u(sp0) ≥ SESOI; flipped or < SESOI/2 resamples counted, > 2.5% reported unbounded |
| ASSUMED premises unlisted | Sonnet minor | true | open decision 1 lists monotonicity, engine comparability, 2-df SD transfer, no wall inflation |
| (P, A, A, P) tuple order unstated | Sonnet minor | true | spelled out as ref, dflat, rflat, dd |
| SD(I_u) range 0.20-0.58 | Sonnet minor | true: √2 × 0.067 = 0.095 | 0.095-0.58 |
| line 22 still names D_u | Sonnet minor | true | ΔB_u, with T8B's -D noted |
| T8B archive checksum gives 16 of 46 OK in a clone | Sonnet, not a defect | true: the npz and motif JSONs live in the canonical tree and the warehouse | none; the doc already says "where the files are present" |

## Disposition of the closure reviews of r5 (2680012; Neon 96/100 SEAL-READY, Sonnet 90/100 REVISE)

Both closed every r4 finding and reproduced the cost totals (186 runs, 30 batches; 148 and 18 without stage C).

| finding | source | check | action |
|---|---|---|---|
| probe points at ±200-400 pA can exit and STOP a working calibration | Sonnet major (inferred) | true: the bracket and the exit STOP were set independently | a PV-bound exit at a probe point gives the direction (below or above r*_u) and bars the point from step 4; any other probe exit, a missing run, or an sp0 or ref exit stays a STOP |
| zero current never a candidate | Sonnet minor | true | a unit within 2% of r0_u is fixed at 0 and not bisected; band listed as ASSUMED |
| stage C gated on one effect unit but calibrates all three | Sonnet minor | true | all three required, with the reason (dc mimics sp0 in every unit; units couple) |
| "more invalid seeds than ref" undefined for I_u and H03a cells | Sonnet minor, Neon minor | true | counted per arm over all 16 test seeds |
| trigger mixes arm and seed exit language | Neon minor | true | trigger is an sp0 effect class, which carries the valid-seed rule |
| bootstrap boundary at exactly 2.5%; zero denominator; SESOI/2 unlisted | Neon minor | true | "2.5% or more"; zero counted bad; SESOI/2 listed in open decision 1 |
| step 4 minimizes before the per-seed bound; step 2 inequalities implicit | Neon minor | true | per-seed bound filters candidates first; step 2 inequalities explicit |
| `power_wall.py:6` says D_u | Neon minor | true | ΔB_u (docstring; output unchanged) |
| r6 re-check (Sonnet, 93/100): E or SST probe exits still STOP | Sonnet | true (inferred risk) | accepted as a possible loss of stage C, stated, owner decision 1 |
| r6 re-check: outer-end check applied to fixed units; fixed units in max_u; all units fixed | Sonnet minor | true | check on bisected units only; max_u over all three, stated; all fixed means dc = ref, phi not computed |
