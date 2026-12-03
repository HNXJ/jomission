# LANSA next lineages: H05 (SST→PV) and H03 (density × SST/PV), design draft (2026-12-03)

Status: DRAFT design, not a spec, not sealed, not authorized to run. Owner order 2026-12-03 (second message):
"Prepare the next scientific lineage around H05 and H03, prioritizing mechanistic identification over additional
correlation optimization. Develop falsifiable designs, controls, physiological constraints and resource estimates
before requesting seals." Every value marked ASSUMED is a proposal for the owner to fix at sealing.

Shared lessons carried in (each with its source):
- A failed positive control stops a lineage without testing its hypothesis (`docs/receipts/eph1_result.md`):
  each lineage below opens with a readout-sensitivity stage on a perturbation whose effect is already known or
  large.
- Scored-map changes can be pure source gain (`docs/receipts/t8b_result.md`): every arm is read through the T8B
  gain-null decomposition (a_u, D_u, G, dC_uv, phi), not through r_ab and r_gm alone.
- Three seeds give a 95% t-interval 2.15 times the T8 rule bound (Table S6): the seed count below is derived from
  T8 paired SDs, and the t-interval is prospectively specified.
- Paired seeds preserved little in EPH-1 (r 0.16-0.39, `docs/receipts/eph1_diag/eph1_diagnostics.md` D7): the
  power estimate assumes independent-seed variance, not the paired gain.

## Lineage H05a: SST→PV weight at fixed counts

**Question.** Does the within-unit SST→PV synapse organize each unit's frequency composition, with SST and PV
counts and every other rule fixed? (LANSA-H05, status untested within the model, owner-ratified 2026-12-03.)

**Estimand.** Per unit u, the paired change against the reference on matched seeds of D_u (log alpha-beta/gamma
power ratio of the unit's source), a_u (frequency-independent gain), PV rate and PV-population peak frequency;
secondary r_ab, r_gm, G, dC_uv. Principal delta: the SST→PV weight. Nothing else changes.

**Physiological constraint.** Cortical SST cells inhibit PV cells, and PV→SST and SST→SST connections are weak
(review: Tremblay2016, in `refs.bib`, cited from recall and not re-read here; the primary paired-recording source, Pfeffer et al. 2013, is not in
`refs.bib` and is UNVERIFIED here). Weight scaling at 0 and 2 stays within the model's existing rule set; arms
that add PV→SST or SST→SST are counterfactual and go to H05b.

**Arms** (all layouts parse in `caminos_stack.variant` at 78c687e; the `wRUX` knob is built and has never been
used in a run, `docs/receipts/lansa_h05_reconciliation_2026-12-02.md`):

| arm | layout suffix on `e2_3unit_n4000_dens_k1_kd1_sst15` | role |
|---|---|---|
| ref | none | reference |
| pc | `ipva50` | stage A positive control: +50 pA on every PV cell (the T4 magnitude, sealed in S6, never run) |
| sp0 | `wspS0_wspM0_wspD0` | principal: SST→PV removed in every unit |
| sp2 | `wspS2_wspM2_wspD2` | principal: SST→PV doubled in every unit |
| spD0 | `wspD0` | locality: SST→PV removed in D only, where SST/PV is highest (rho 2) |
| rm | `ipvS{x}_ipvM{y}_ipvD{z}` | stage C rate-matched control: PV currents set to reproduce sp0's per-unit PV rates |

**Stages.**
- 0, builder: red-first tests that `wspU0` yields zero realized SST→PV conductance in unit U and leaves every
  other rule's edges and weights bitwise equal; V0 schematic per arm.
- A, sensitivity: ref and pc on the test seeds. STOP if no unit's D_u or a_u under pc has a 95% t-interval that
  excludes 0 (readout blind to PV dynamics; H05 then stays untested with this readout).
- B, principal: sp0, sp2, spD0. V1 rasters before any score is read.
- C, mechanism separation (only if B shows an effect): calibrate rm on calibration seeds only, by a sealed
  rule (ASSUMED: grid of PV currents, tolerance 5% of each unit's sp0 PV rate), then run rm on the test seeds.
  phi_rate = fraction of sp0's D_u change that rm reproduces. phi_rate >= 0.8 (ASSUMED) reads as "SST→PV acts
  through PV rate"; phi_rate <= 0.2 as "through timing or structure, not rate"; between is unresolved.

**Prediction and falsifier (within the model).** Supported if sp0 or sp2 changes D_u in at least one unit with a
95% t-interval excluding 0 and |mean D_u| >= 0.5 (ASSUMED minimum effect; T8B ratio arms moved D_S by -2.6 to -3.0
and D_D by 1.7 to 4.3). Contradicted if stage A passes and both sp0 and sp2 leave every D_u with t-intervals inside
+-0.5. Anything else is unresolved. The direction is not predicted in advance (two-sided).

## Lineage H05b: reversed asymmetry (counterfactual; after H05a)

Adds PV→SST and SST→SST rules (`ITEM03_SEAL_PROPOSAL.md:96` C4 planned "SST→PV removed; PV→SST and SST→SST added",
never run). Needs a builder delta with its own qualification and red tests, so it is a separate lineage, sealed
only after H05a, and labelled counterfactual against the physiological constraint above.

## Lineage H03: density × SST/PV factorial

**Question.** Do density and the SST/PV ramp jointly generate the crossover, beyond the sum of their single
effects? (LANSA-H03, candidate; joint sufficiency not established.) T8 ran three of four cells of a 2×2
factorial (ref, dflat, rflat; `SEAL_T8.md`); the double-flat cell was never run.

**Cells** (fresh test seeds, one engine, all rerun; the double-flat layout parses at 78c687e):

| | SST/PV ramp | SST/PV flat 0.794 |
|---|---|---|
| density (dens, kd) | ref `e2_3unit_n4000_dens_k1_kd1_sst15` | rflat `..._dens_k1_kd1_sst15_rhof0p794` |
| flat density | dflat `e2_3unit_n4000_k1_sst15` | dd `e2_3unit_n4000_k1_sst15_rhof0p794` (new) |

**Estimands.** Main effects and the interaction contrast I = (ref - dflat) - (rflat - dd), per seed, for r_ab,
r_gm, a continuous crossing margin (to be defined from the scorer's crossing_2se code before sealing; the binary
crossing reached 2 of 3 reference seeds in T8 and is too unreliable as a primary), D_u and a_u.

**Positive control.** dflat versus ref on r_gm: T8 measured a paired mean of 1.14, 95% t-interval [0.76, 1.53]
(Table S6). STOP if the fresh-seed 95% t-interval includes 0 (readout or engine drift).

**Prediction and falsifier.** Joint generation (within the model) is supported if I on the crossing margin has a
95% t-interval excluding 0 in the direction ref > sum of single effects, and dd shows no crossing on any seed.
Contradicted if I's t-interval lies inside +-delta (ASSUMED delta: half the ref-minus-dflat margin effect). The
gain-null fraction phi is reported per cell, so a gain-only interaction is labelled as such.

## Seeds and power (DERIVED, assumptions stated)

Test seeds 21-28 (n = 8) and calibration seeds 31-32: disjoint from every seed used so far (1-10 EPH-1, 4-6 T1,
6-8 E1b). From T8 paired SDs (Table S6): r_gm SD 0.154 gives a 95% t-interval half-width of
2.365 × 0.154 / sqrt(8) = 0.129 at n = 8, against 0.38 at n = 3; r_ab SD 0.015-0.05 is already small. D_u seed SDs
are not in Table S6 and are UNKNOWN; the half-width for D_u is computed after stage A and reported, not used to
change n.

## Resources (DERIVED from 24 recorded n4000, 8 s runs: wall 239-683 s, median 463 s, CPU, `wall_s.total`)

| lineage | runs | wall at 11 parallel workers (INFERRED: batches × 463-683 s) |
|---|---|---|
| H05a A+B | ref, pc, sp0, sp2, spD0 × 8 = 40 | 4 batches, 31-46 min |
| H05a C | calibration about 12 + rm × 8 = 20 | about 2-3 batches plus serial bisection rounds, about 1 h |
| H03 | 4 cells × 8 = 32; ref shared with H05a if sealed together: 24 | 3 batches, 23-34 min |

Storage: about 3.7 MB per `.npz` run. Host cap 11 workers, BLAS threads 1 (`~/.claude/rules/host.md`).

## Order and open decisions (owner)

1. Order proposal: H03 first (no builder change, a known positive control, one new cell), then H05a A-B, then C,
   then H05b. Sharing the ref arm across H03 and H05a needs both seals before either runs.
2. Values marked ASSUMED: minimum D_u effect 0.5, phi_rate cuts 0.8 and 0.2, rm tolerance 5%, H03 delta.
3. Crossing-margin definition, from the scorer, before sealing H03.
4. Engine: the version ruling that covers these runs (JaxFNE commit and delivery recorded per run, as in T8B).
