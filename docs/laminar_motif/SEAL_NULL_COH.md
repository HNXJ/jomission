# Seal: Test 2, T8B Inter-Unit Coherence Null (`null_coh`), 2026-12-04

## Authority
- **Owner order in chat 2026-12-04 (Hamm):** "D4: Execute informative remaining analyses under sealed specifications. Preserve the earlier Test 2 attainable-significance limitation. Do not execute vacuous confirmatory tests."
- **Source text:** `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` Test 2.
- **Class:** Retrospective sensitivity analysis. Sealed verdicts unchanged. Outputs: `results/lansa_nulls/coh/summary.json`, `docs/receipts/null_coh_2026-12-04.md`.

## Inputs
15 T8B `.npz` runs (`t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1,2,3}_T8`) in `results/laminar_e2/`, SHA-256 locked to `docs/laminar_motif/SEAL_NULL_POISSON.md`.

## Question A — Coherence Above Estimator Bias Floor
- Design: 5 arms × 3 seeds × 3 unit pairs (SM, SD, MD) × 2 bands (10--30 Hz, 50--150 Hz) = 90 tests.
- Null: circularly shift one unit's 1 ms post-discard RWS series by a lag drawn uniformly from `[1000, span - 1000]` samples (`[1 s, span - 1 s]`), `B = 2000` draws (`SeedSequence(20261206)`).
- Recompute MSC as `e2_t8a.measures`: `p = (1 + #{null >= obs}) / 2001`, BH-FDR at `q = 0.05` across all 90 tests.

## Question B — Analytic Power Limitation Only (No Vacuous Computation)
- Exact paired sign-flip over $n = 3$ seeds has $2^3 = 8$ patterns, so the minimum attainable two-sided $p = 2/8 = 0.25$. No cell among the 24 `dC` screens can reach $\alpha = 0.05$; the outcome is fixed analytically before running.
- Required sample sizes: $n \ge 6$ uncorrected ($2/64 = 0.03125 < 0.05$) and $n \ge 10$ with Bonferroni over 24 cells ($2/1024 = 0.00195 < 0.05/24$).

## Known-Answer Checks (failure = STOP)
- **K1:** Vectorized MSC matches `e2_t8a.measures` to `< 1e-12` on all 15 runs.
- **K2:** Planted 40 Hz common component gives shift-null `p < 0.01`.
- **K3:** Independent Poisson pairs give uniform `p` across 200 repeats (Kolmogorov--Smirnov `p > 0.01`).
- **K4:** Two distinct RNG seeds alter the shift-null distribution.
