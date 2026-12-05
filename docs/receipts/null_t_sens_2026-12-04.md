# Receipt: Test 5 `t_sens` — Small-Sample $t$-Quantile Sensitivity (2026-12-04)

Seal `docs/laminar_motif/SEAL_T_SENS.md` governs. Stored verdicts unchanged.

- **K1:** Threshold `2.0` reproduces `166/166` `halves` calls and `64/64` `crossing_2se` calls with `0` mismatches.
- **`halves` (Welch--Satterthwaite, 166 verdict files):** **20 / 166** calls flip (all `False -> True` under wider $t$-quantiles).
- **`crossing_2se` ($t_{0.975,4} = 2.7764$, 64 motif files):** **8 / 64** calls flip (all `True -> False` under stricter $2.776\,\text{SE}$; 3 `n_windows=9` runs lack motif/npz files and are unrecoverable).

## `halves` by family
| Family | Total | Stored True | $t$ True | Flips |
|---|---|---|---|---|
| eph1 | 1 | 1 | 1 | 0 |
| ladder | 10 | 5 | 8 | 3 |
| o38s | 47 | 42 | 47 | 5 |
| reference | 2 | 2 | 2 | 0 |
| t1_confirm | 3 | 3 | 3 | 0 |
| t1_sel | 60 | 53 | 57 | 4 |
| t8 | 15 | 13 | 15 | 2 |
| t8ab | 16 | 15 | 16 | 1 |
| weights | 12 | 7 | 12 | 5 |

## `crossing_2se` by family
| Family | Total | Stored True | $t$ True | Flips |
|---|---|---|---|---|
| eph1 | 1 | 1 | 0 | 1 |
| o38s | 47 | 7 | 2 | 5 |
| t8ab | 16 | 4 | 2 | 2 |
