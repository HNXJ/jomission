# EPH-1 result: sealed STOP at stage B, alpha = 3 positive control failed (2026-12-03)

Protocol `docs/laminar_motif/SEAL_EPH1.md` (spec rev 13, blob f8450581), sealed and pushed before any run (blob
receipt 449d31e). Owner ruling in chat 2026-12-03 (Hamm), on the two options "record the STOP as the EPH-1 result"
and "declare a new lineage (stronger alpha or more sensitive readout)": "proceed with your recommendations; they are
good" (the first). No criterion, arm, seed or constant was changed after any output existed. Stages C-F did not run.

## Execution

- Stage A (log `stageA_20261203T182545Z`, runs at 449d31e, `git_dirty` false): off and rec, alpha 0, seeds 1-10,
  stationary. Gate `scripts/eph1_stage_a.py` rc 0, 0 failures: provenance clean; off s1-3 npz bitwise equal to
  t8b_ref; every rec bitwise equal to its off; no off stop state. Off E rates seed 1: S 0.395, M 0.742, D 1.509 Hz.
  V1 raster viewed before any readout. Committed 386d37b (`results/laminar_e2/eph1_stage_a.json`).
- Stage B (log `stageB_20261203T185305Z`, runs at 386d37b, `git_dirty` false): a300 seeds 1-10, a100 seed 1. V1
  rasters alpha 1 and alpha 3 (seed 1) drawn before the gate. Gate `scripts/eph1_stage_b.py` rc 1, sealed STOP.
  Committed 5af9eb2 (`results/laminar_e2/eph1_stage_b.json`).

## Stage B gate (`results/laminar_e2/eph1_stage_b.json`)

- Provenance: 0 failures. Stop states: none in either arm (10 of 10 seeds each).
- In vivo field check (a100 s1): p99 |field deviation| S 0.611, M 1.178, D 2.310 mV/mm, inside the sealed band
  0.236-23.6 mV/mm.
- Positive control (rev 11 rule, `eph1_readouts.positive_control`): stop-excess route k = 0, p = 1.0; interval route,
  n = 10 non-stop paired seeds, level 1 - 0.0125, mean log a_u [interval]:

| module | mean log a_u | interval |
|---|---|---|
| S | -0.0005 | [-0.118, 0.117] |
| M | -0.013 | [-0.128, 0.101] |
| D | -0.072 | [-0.283, 0.138] |

  No module's interval excludes 0; no acting module. pass false: STOP.

## Result

EPH-1 ends at the stage B STOP. At alpha = 3 (three times the calibrated K_phys coupling) the sealed readout detects
no per-module amplitude change; the interval excludes changes larger than about ±12% in S and M and about -25%/+15%
in D (exp of the bounds, DERIVED). H06 (does physiologically admissible ephaptic coupling change the emerging SL
motif or its recovery) is not tested: the protocol requires the positive control to show the readouts can detect
the coupling, and it did not. T8 stays the uncoupled reference N'; T1 stays FAIL.

Limitation of recovery specificity, recorded at sealing (`SEAL_EPH1.md` section "Knowledge at sealing"): on the
seed-1 smoke pair with alpha 0 and no pulse, 7 of 10 declared onset windows showed an excursion (median 51.35 ms,
0 censored). The ladder's excursion criterion (at least 5 of 10) is met by unperturbed activity at that seed, so a
recovery readout from this protocol would not be specific to the pulse. Stage C, where it applies, did not run.

Additive correction (non-writer review of 62b323e, 93/100): "the readouts can detect the coupling, and it did not"
leaves two readings open, a null effect of the term at alpha = 3 and readout insensitivity; they are not
distinguished (INFERRED that either holds). The specificity limitation rests on one seed (seed 1); "would not be
specific to the pulse" is INFERRED from that seed, not observed across seeds.

## Visualization (contract `manifests/visualization_contract.json`)

- V0 `results/viz/eph1/jaxfne_network_hspice.png`
- V1 `results/viz/eph1/raster_initial_1000ms.png` (off, seed 1, 0-1000 ms); also `_alpha1.png`, `_alpha3.png`
- V2 `results/viz/eph1/raster_final_1000ms_alpha3_7000_8000.png`: a300 seed 1, 7000-8000 ms (the last second of the
  last executed condition), frozen `scripts/eph1_raster.py` with the V1 rows and colours, drawn from the saved npz
  after the STOP (no simulation)
- V3 `results/viz/eph1/atlas_stage_b.png`: per-seed log a_u with the sealed intervals, and the field check against
  the band; `scripts/eph1_stageb_atlas.py` (descriptive, reads `eph1_stage_b.json` only, chooses no rule)
