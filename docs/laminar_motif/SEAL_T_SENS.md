# Seal: Test 5, Small-Sample $t$-Quantile Sensitivity in `halves` and `crossing_2se` (`t_sens`), 2026-12-04

## Authority
- **Owner order in chat 2026-12-04 (Hamm):** "D4: Execute informative remaining analyses under sealed specifications."
- **Source text:** `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` Test 5.
- **Class:** Retrospective sensitivity analysis. Stored verdicts unchanged. Outputs: `results/lansa_nulls/t_sens/summary.json`, `docs/receipts/null_t_sens_2026-12-04.md`.

## Inputs
- All 166 `results/laminar_e2/*_verdict.json` files (`halves`, 163 at `n_windows = 5`, 3 at `n_windows = 9`).
- All 64 `results/laminar_e2/*_motif.json` files (`crossing_2se`, all at `n_windows = 5`) plus the 21 distinct `.npz` files (cross-checked by recomputing per window). Note: the 3 `n_windows = 9` runs have no `_motif.json` or `.npz`, so `crossing_2se` at `n = 9` is unrecoverable and reported as such.

## Design
- **`halves`:** Jackknife dof assumed `m - 1` per half (`1` and `2` at `n = 5`; `3` and `4` at `n = 9`; nonlinear `r_proto` approximation explicitly noted). Welch--Satterthwaite effective dof $\nu$ gives threshold $t_{0.975, \nu} \times \text{SE}_\text{diff}$ vs stored $2 \times \text{SE}_\text{diff}$.
- **`crossing_2se`:** Compare stored $2\,\text{SE}$ threshold at contacts $-0.6$ and $+0.4$ against $t_{0.975, 4} = 2.7764451\,\text{SE}$.
- Report flip counts and flip identities by family and `n_windows`.

## Known-Answer Checks (failure = STOP)
- **K1:** At threshold `2.0`, reproduces every stored `halves` and `crossing_2se` call 100% identically (`0` mismatches across all 166 verdict files and 64 motif files).
