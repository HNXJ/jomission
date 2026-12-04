# Seal draft: H03 density × SST/PV factorial (lineage `lansa_h03`), 2026-12-03

DRAFT: not sealed, not authorized to run. Becomes a seal only when the owner ratifies it, the open choices below are
filled, and this file is committed and pushed before stage 0. Under the owner order "LANSA — owner decision
recommendations" (2026-12-03): H03 first, then H05a, sharing ref.

- **Specification:** `docs/laminar_motif/DESIGN_LANSA_H05_H03_2026-12-03.md` at commit `<r6 commit, filled at
  seal>`, sections "Lineage H03", "Stop states", "Missing seeds", "Valid-seed rule", "Exits and missingness are
  outcomes", "Seeds and power", stage 0 of "Lineage H05a". That text is the decision rule; this file fixes the run
  identity and the choices the design leaves to the seal.
- **Question:** do the density rule and the SST/PV ramp jointly generate the crossover (H03a, cell outcomes on
  m_raw, ordered pattern table), and do their effects on B_u add (H03b, I_u, two-sided, Holm over 3 units,
  delta_D 0.5; the sign has no mechanistic meaning)? Readout-level I on m_raw (delta 0.066) is reported, not
  decisive.
- **Cells (tag `lansa_{cell}_n4000_s{seed}`):** ref `e2_3unit_n4000_dens_k1_kd1_sst15` (shared with `lansa_h05a`),
  dflat `e2_3unit_n4000_k1_sst15`, rflat `e2_3unit_n4000_dens_k1_kd1_sst15_rhof0p794`, dd
  `e2_3unit_n4000_k1_sst15_rhof0p794` (new).
- **Engine:** JaxFNE `41beee6` (0.5.10), event delivery, dt 0.1 ms, side install as in
  `docs/receipts/eph1_engine_parity_2026-12-02.md`. Runner `scripts/run_e2_scored_vlix.sh` (bash, `PY` =
  `~/.venvs/jomission058/bin/python`), 8 s, 2 s discard; 1 s smokes call `scripts/run_e2_stack.py` alone.
- **Seeds:** test 21-36 (n = 16, fixed, no extension); no calibration seeds. Positive control ref - dflat on m_raw:
  STOP if its 95% t-interval includes 0.
- **Stage 0 (shared, complete before any test seed of either lineage):** every builder test and smoke of
  `SEAL_LANSA_H05A.md` stage 0, which includes the identity smokes dflat and rflat against `t8b_*` s1 and the
  cross-engine dd smoke. Any failure is a STOP for both lineages.
- **Not retuned:** cells, layouts, seeds, readouts, deltas, classes and the pattern table are fixed here.
- **Visualization (`results/viz/lansa_h03/`):** V0 `jaxfne_network_hspice.png` per cell; V1
  `raster_initial_1000ms.png` per cell, seed 21, before any score is read; V2 `raster_final.png` per cell, seed 36;
  V3 `atlas/index.html`, seed-mean maps of the four cells beside the observed map.
- **Cost (DERIVED, `design_h05_h03/power_wall.py`):** 48 runs (dflat, rflat, dd × 16) plus the shared ref (16) and
  its share of stage 0; 5 batches, 39-40 min at 11 workers.

Open at seal (owner):
1. ASSUMED values: readout-level delta 0.066; PV and SST upper regime bound 100 Hz; the premises in design "Order and
   open decisions" item 1.
2. Engine ruling for `41beee6` route parity on these knobs, recorded here.
3. LFP proxy form (`docs/receipts/mazzoni_rws_sign_2026-12-03.md`): sealed form (recommended) or the paper's form.
4. Code that must exist and pass at the seal commit: H03a classifier, I_u with Holm, m_raw from motif JSON
   (`design_h05_h03/mraw.py`), npz-only smoke comparator, each with a red-first test.
