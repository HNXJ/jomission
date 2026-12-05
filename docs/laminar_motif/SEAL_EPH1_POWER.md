# Seal: Test 3, Sensitivity & Equivalence of the EPH-1 Positive Control (`eph1_power`), 2026-12-04

## Authority
- **Owner order in chat 2026-12-04 (Hamm):** "D4: Execute informative remaining analyses under sealed specifications."
- **Source text:** `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` Test 3.
- **Class:** Retrospective sensitivity analysis. Sealed EPH-1 STOP verdict unchanged. Outputs: `results/lansa_nulls/eph1_power/summary.json`, `docs/receipts/null_eph1_power_2026-12-04.md`.

## Inputs
- `results/laminar_e2/eph1_stage_b.json` (SHA-256 `37162fcbe0929ca2b1ba96c4cbff98efec6862e19de546164f019623cd322534`).
- Unchanged rule: `eph1_readouts.positive_control` (Bonferroni `alpha = 0.0125`, `n = 10` paired seeds, `stopped_a3` and `stopped_off` held fixed from `eph1_stage_b.json`).

## Design
- Units: `a_u` is a power gain (`log a_u` from `eph1_stage_b.json`). Planting power-ratio shift `g in {0.0, 0.05, 0.10, 0.15, 0.20, 0.30}` scales unit `u` RWS by `(1+g)**0.5`, shifting `log a_u` by `log(1 + g)` (amplitude equivalents `(1+g)**0.5 - 1` reported alongside).
- Exhaustive sign-flip null over $2^{10} = 1024$ patterns on centered observed `d_i = log a_u,i`:
  - Report per-module (`S`, `M`, `D`) and family (any module rejects) rejection rate at each `g`, MDE (smallest `g` with power $\ge 0.80$), and empirical $g=0$ sign-flip size.
- Equivalence (TOST): per module on observed `d_i`, bounds $\pm\log 1.1$ in log power gain, $\alpha = 0.05 / 3$ per side (Bonferroni over S, M, D).

## Known-Answer Checks (failure = STOP)
- **K1:** Observed `eph1_readouts.positive_control` reproduces `eph1_stage_b.json` (`ci`, `p_stop_excess`, `pass=False`) to `< 1e-12`.
- **K2:** Planted `log(1 + g)` shift alters `log a_u` by exact `log(1 + g)` to `< 1e-9` on every seed and module.
