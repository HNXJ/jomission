# Seal draft: H05a SST→PV weight at fixed counts (lineage `lansa_h05a`), 2026-12-03

DRAFT: not sealed, not authorized to run. Becomes a seal only when the owner ratifies it, the open choices below are
filled, and this file is committed and pushed before stage 0. Runs after `lansa_h03` (owner order 2026-12-03),
sharing its ref runs.

- **Specification:** `docs/laminar_motif/DESIGN_LANSA_H05_H03_2026-12-03.md` at commit `<r6 commit, filled at
  seal>`, sections "Lineage H05a" (stages 0, A, B, C, stage C calibration steps 1-4, phi), "Stop states", "Missing
  seeds", "Valid-seed rule", "Exits and missingness are outcomes", "Prediction and falsifier", "Seeds and power".
  That text is the decision rule; this file fixes the run identity and the choices the design leaves to the seal.
- **Question:** does the within-unit SST→PV synapse (8 ms `gaba` receptor) organize each unit's frequency
  composition at fixed counts? Primary family {sp0, sp2} × {S, M, D}, paired ΔB_u, two-sided, Holm over 6, SESOI
  0.5, four classes; stage A floor 0.25; phi descriptive with a 95% bootstrap interval.
- **Arms (tag `lansa_{arm}_n4000_s{seed}`), suffix on `e2_3unit_n4000_dens_k1_kd1_sst15`:** ref (shared), pc
  `wppS0_wppM0_wppD0`, sp0 `wspS0_wspM0_wspD0`, sp2 `wspS2_wspM2_wspD2`, spD0 `wspD0`, dc
  `ipvS{x}_ipvM{y}_ipvD{z}` from stage C calibration.
- **Engine and runner:** as `SEAL_LANSA_H03.md`.
- **Seeds:** test 21-36 (n = 16, fixed); calibration 41-42 (pc pre-check, stage C). No extension.
- **Stage 0 (before any test seed):** builder tests red first (`wspU0`, `wppU0`, `wspU2`, `ipvS100`, `ipvSm100`);
  identity smokes `wspS1_wspM1_wspD1`, `ipvS0_ipvM0_ipvD0` (8 s, seed 1, `npz_bitwise_equal` true); cross-engine
  smokes ref, wsp 0, wsp 2, wpp 0, `ipvS100`, `ipvSm100`, dd (1 s, `351f6048` and `41beee6`, npz-only equality,
  non-null against 1 s ref with the S PV spike-count sign). Any failure is a STOP.
- **Not retuned:** arms, seeds, SESOI, floor, classes, calibration algorithm, tolerance and phi cuts are fixed here.
- **Visualization (`results/viz/lansa_h05a/`):** V0 per arm; V1 per arm, seed 21, before any score is read; V2 per
  arm, seed 36; V3 atlas of the seed-mean maps.
- **Cost (DERIVED, `design_h05_h03/power_wall.py`):** pc pre-check 2, pc 16, sp0/sp2/spD0 48, calibration 22 in 10
  serial batches, dc 16; with stage C 104 runs, 20 batches; without stage C 66 runs, 8 batches.

Open at seal (owner):
1. ASSUMED values: stage C bracket ±400 pA, eight rounds, per-seed bound 5%, no-bisection band 2%, acceptance that
   an E or SST probe exit ends stage C; PV and SST upper bound 100 Hz; phi bootstrap threshold 2.5% and bad-resample
   cut SESOI/2; premises in design "Order and open decisions" item 1 (monotonicity, engine
   comparability, 2-df SD transfer).
2. Engine ruling for `41beee6` route parity on `wsp`, `wpp`, `ipv`, recorded here.
3. LFP proxy form, as in `SEAL_LANSA_H03.md`.
4. Code that must exist and pass at the seal commit: builder tests above; ΔB_u per seed and unit
   (`scripts/e2_t8a.py` B); Holm and the four classes; stage C driver implementing steps 1-4; phi with the bootstrap
   rule; each with a red-first test.
