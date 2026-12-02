# T8B result: amplitude decomposition of the T8 arms, all realized on vlix (2026-12-02)

Protocol `docs/laminar_motif/SEAL_T8B.md`, sealed and pushed at b41b1d1 before any run (owner approval in chat
2026-12-02). Every number below is in `results/laminar_e2/t8b_summary.json` (`arms` from `scripts/e2_t8a.py decompose`;
`checks` from `scripts/e2_t8b_consistency.py`). Status: the sealed checks 1-3 passed and the decomposition ran. The
classes are descriptive (SEAL_T8A "Decision rule"); no criterion, arm, band or tolerance was chosen after a control
score was read.

## Execution

- 15 runs `t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8`, `scripts/run_t8a.sh t8b ref dflat drev rflat rrev`
  at HEAD b41b1d1, launched 2026-12-02T21:00:18Z after the omission session's jnwb workers finished (11-worker host
  cap), all rc 0, done 21:12:29Z. Engine as SEAL_T8A (JaxFNE 351f6048 via `JAXFNE_SITE`, event delivery, BLAS 1).
- Two waves (`xargs -P 11`): 11 runs at 459-475 s wall each, then rflat s3 and rrev s1-s3 at 239-247 s (log
  `wall_s.total`). Check 1 shows load-independence for ref s1 only, as sealed; it is not shown for the other arms.
- Order kept: launch, check 1, check 2, V0/V1 rendered and viewed, then control scores read, check 3, decomposition.

## Checks

1. Determinism, PASS. `t8a_compare.py t8b_ref_n4000_s1_T8 t8a_port_ref_n4000_s1_T8 --npz`: `npz_bitwise_equal`
   true (no differing array), crossing_2se equal (true, true), r deltas 0. The run under 11-way load equals the solo
   port run bit for bit. Known positive for this comparison: vmac vs vlix t8_ref s1 differed in 21 arrays
   (`docs/receipts/t8a_port.md`).
2. Synthetic, PASS (`e2_t8a.py checks` on t8b_ref s1-s3). Known negative: max |error| 2.9e-15 (gain, e, D, rho, dC).
   Known positive: D_D 2.12, 2.13, 2.12; e_r_gm -0.21, -0.21, -0.30; e_G 1.88, 1.89, 1.86; all "nonzero" with the
   required signs.
3. Cross-host sign consistency, PASS. All 5 required cells and all 3 others keep T8's sign.

| arm | X | req | vmac mean d (SD), t | vlix mean d (SD), t | vlix label |
|---|---|---|---|---|---|
| dflat | r_ab | no | -0.004 (0.038), -0.2 | -0.013 (0.037), -0.6 | no consistent difference |
| dflat | r_gm | yes | -1.143 (0.156), -12.7 | -1.170 (0.031), -66.4 | nonzero |
| drev | r_ab | yes | -0.133 (0.015), -15.2 | -0.152 (0.026), -10.0 | nonzero |
| drev | r_gm | yes | -1.166 (0.155), -13.0 | -1.200 (0.044), -47.7 | nonzero |
| rflat | r_ab | yes | -1.561 (0.013), -209 | -1.561 (0.022), -125 | nonzero |
| rflat | r_gm | no | +0.193 (0.150), +2.2 | +0.161 (0.038), +7.2 | nonzero |
| rrev | r_ab | yes | -1.580 (0.015), -183 | -1.589 (0.019), -144 | nonzero |
| rrev | r_gm | no | +0.178 (0.154), +2.0 | +0.146 (0.047), +5.4 | nonzero |

Ref seed means: vmac r_ab 0.841, r_gm 0.315; vlix r_ab 0.850, r_gm 0.348. Passing is non-rejection of T8's direction.
The vlix r_gm SDs are 3-5 times smaller than the vmac ones (OBSERVED; cause UNKNOWN, n = 3 per host).

## Decomposition (seed means; phi per seed; n = 3 paired seeds)

X^ref, X^control, X^null; e = X^c - X^null; phi = (X^ref - X^null)/(X^ref - X^c), the fraction of the change that one
frequency-independent gain per unit reproduces ("-": |change| below the reporting threshold).

| arm | X | ref | control | null | e (label) | phi s1, s2, s3 |
|---|---|---|---|---|---|---|
| dflat | r_ab | 0.850 | 0.837 | 0.878 | -0.041 (nonzero) | -, -, - |
| dflat | r_gm | 0.348 | -0.822 | -0.838 | +0.015 (nonzero) | 1.01, 1.01, 1.02 |
| dflat | G | -2.645 | -3.734 | -2.536 | -1.198 (nonzero) | -0.09, -0.09, -0.12 |
| drev | r_ab | 0.850 | 0.698 | 0.741 | -0.043 (nonzero) | 0.72, 0.66, 0.79 |
| drev | r_gm | 0.348 | -0.852 | -0.853 | +0.002 (nonzero) | 1.00, 1.00, 1.00 |
| drev | G | -2.645 | -4.018 | -2.407 | -1.611 (nonzero) | -0.23, -0.13, -0.18 |
| rflat | r_ab | 0.850 | -0.711 | 0.223 | -0.934 (nonzero) | 0.37, 0.44, 0.40 |
| rflat | r_gm | 0.348 | 0.509 | 0.492 | +0.016 (nonzero) | 0.90, 0.94, 0.83 |
| rflat | G | -2.645 | 1.147 | -2.677 | +3.824 (nonzero) | -0.01, -0.01, -0.01 |
| rrev | r_ab | 0.850 | -0.739 | -0.573 | -0.166 (nonzero) | 0.86, 0.93, 0.90 |
| rrev | r_gm | 0.348 | 0.494 | 0.486 | +0.008 (nonzero) | 0.95, 0.94, 0.94 |
| rrev | G | -2.645 | 2.754 | -2.699 | +5.453 (nonzero) | -0.01, -0.01, -0.01 |

Per unit (S, M, D), seed means: D_u = B_u^ref - B_u^c (label), gain a_u, n_E ratio, rho_u.

| arm | D_u | label S, M, D | a_u | n_E^c/n_E^ref | rho_u |
|---|---|---|---|---|---|
| dflat | 1.03, -0.13, -0.24 | nonzero, no consistent difference, nonzero | 0.29, 1.23, 6.06 | 0.69, 1.09, 1.57 | 0.57, 0.34, 0.49 |
| drev | 1.42, 0.00, -0.34 | nonzero, no consistent difference, nonzero | 0.08, 0.91, 22.83 | 0.44, 1.00, 2.27 | 0.73, 0.37, 0.57 |
| rflat | -2.57, 0.47, 1.69 | nonzero, nonzero, nonzero | 1.77, 0.78, 0.34 | 1, 1, 1 | 1.03, 0.43, 0.78 |
| rrev | -3.01, 0.06, 4.25 | nonzero, no consistent difference, nonzero | 6.66, 0.89, 0.22 | 1, 1, 1 | 1.15, 0.35, 1.65 |

dC_uv nonzero: dflat and drev SD gm and MD ab; rflat SM ab; rrev SM ab and SD ab; all others "no consistent
difference" (24 screens over the four arms, no multiplicity correction, as sealed).

Class (sealed table): "composition change" for every arm and X, because D_u is nonzero in S and D in all four arms.
The table's row 2 takes precedence, so the class alone does not separate the arms; phi and e carry the separation.

## Reading (DERIVED from the tables; INFERRED where marked)

- Frequency-specific structure beyond broadband unit amplitude exists in every arm: within-unit band composition
  changes (D_S and D_D nonzero, same sign in all seeds) and the within-depth band ratio G changes by -1.2 to +5.5 log
  units with phi between -0.23 and -0.01, so per-unit gains reproduce none of the G change.
- The scored depth-normalized map responds differently. In the density arms the r_gm loss (-1.17, -1.20) is
  reproduced by per-unit gains alone (phi 1.00-1.02; residual 0.002-0.016, "nonzero" only by the liberal screen).
  In drev, gains reproduce 66-79% of the r_ab change. INFERRED: in the density arms the scored r_gm change comes
  mostly from which unit dominates the probe, although within-unit band composition also changes (D_S, D_D, G).
- In the SOM/PV arms the r_ab collapse (-1.56, -1.59) is partly frequency-specific: gains reproduce 37-44% in rflat
  and 86-93% in rrev; S shifts toward alpha-beta (D_S -2.6, -3.0) and D toward gamma (D_D 1.7, 4.3). INFERRED: the
  SST/PV ratio sets each unit's spectral composition, in line with the E1 slope (lower peak frequency at higher
  SST/PV, `results/laminar_e1/e1_result.json`).
- a_u lumps cell count and per-cell change (SEAL_T8A). drev a_D 22.8 at n_E ratio 2.27 exceeds both n (2.27) and n^2
  (5.2), so per-cell D power also rose (DERIVED); the exponent is not estimated.
- Coherence: no arm fits the "coherence change" row; collective dynamics is not identified here (SEAL_T8A).

## Visualization (`results/viz/t8b/`)

V0 `t8b_{arm}_n4000_s1_T8_V0_architecture.png`; V1 `t8b_{arm}_n4000_s1_T8_block.png`, rendered and viewed before any
control score (no silent or runaway population; layouts match each arm's sizes and SST:PV ratios in
`*_details.md`); V2 `t8b_{arm}_n4000_s3_T8_block.png`; V3 `V3_t8b_atlas.png` (seed-mean R of the five arms beside the
observed map) and `V3_t8b_decomposition.png` (per control arm: control R, gain-null R, W of ref, control and null),
both from `scripts/e2_t8b_viz.py`. Deviation: the V1 block raster is the 2-4 s post-discard steady state, not the
0-1000 ms initial transient that the visualization contract names, and it spans 2 s against SEAL_T8A's "1 s raster"
wording (`scripts/e2_paper_block.py` has no window option); recorded as `visualization_note` in the registry. The V3 figures hold the lineage's diagnostics, not the contract's full atlas content
(membrane, H, A, plasticity), as for T8.

## Open

| item | note |
|---|---|
| vmac jax version | UNKNOWN; the cross-host cause stays INFERRED |
| vlix vs vmac seed SD | r_gm difference SDs 0.03-0.05 vs 0.15; unexplained |
| class table | row 2 absorbs every arm; separation rests on phi, which is reported, not screened |
| run npz | gitignored; preserved with checksums in the F: warehouse, `docs/receipts/t8b_raw_storage.md` |
| check 1 reference | `t8a_port_ref_n4000_s1_T8` files untracked; preserved as above (npz sha256 fcad6c7e5a77c499...) |
| V1 window | closed additively 2026-12-02: `results/viz/t8b/V1_t8b_startup_0_1000ms.png` (below) |

## Addendum 2026-12-02: start-up raster

Owner closure ruling: "Generate the required startup raster from existing arrays if available; no simulation rerun
solely for visualization." `scripts/e2_t8b_startup_raster.py` draws 0-1000 ms from simulation onset for each arm,
seed 1, from the saved npz spike arrays (sample index and cell index for every population over 0-8 s), with the
sampled rows and colours of `e2_paper_block.py`. Drawn after unblinding; it changes no number above. OBSERVED
(the script's printed onset table: fraction of sampled cells spiking in 0-30 ms / mean per 30 ms bin over
100-1000 ms): PV, SOM and M E fire a synchronous onset volley in every arm (0.96-1.00 vs 0.01-0.50 later); D E does
too (1.00) except in rrev (0.41); S E joins only partly (0.07, 0.14, 0.27, 0.26 in ref, dflat, drev, rflat) except
in rrev (1.00). After ~100 ms each arm shows the pattern of its 2-4 s block; no population is silent or runaway;
SOM fires in periodic volleys (figure).
