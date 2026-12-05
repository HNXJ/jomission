# Receipt: Test 3 `eph1_power` — EPH-1 Positive-Control Power & TOST Equivalence (2026-12-04)

Seal `docs/laminar_motif/SEAL_EPH1_POWER.md` governs. Sealed EPH-1 STOP verdict unchanged.

- **K1:** `eph1_readouts.positive_control` reproduces `eph1_stage_b.json` (max diff `0.00e+00`). **K2:** PASS.

## Exhaustive Sign-Flip Power ($2^{10} = 1024$ patterns, $\alpha = 0.0125$)

| $g$ (power ratio) | $\log(1+g)$ | Amp equiv | S | M | D | Family |
|---|---|---|---|---|---|---|
| 0.00 | 0.0000 | +0.0% | 0.0176 | 0.0078 | 0.0098 | 0.0273 |
| 0.05 | 0.0488 | +2.5% | 0.0664 | 0.0830 | 0.0273 | 0.1162 |
| 0.10 | 0.0953 | +4.9% | 0.2969 | 0.3232 | 0.0801 | 0.4072 |
| 0.15 | 0.1398 | +7.2% | 0.7568 | 0.7969 | 0.1855 | 0.8594 |
| 0.20 | 0.1823 | +9.5% | 1.0000 | 1.0000 | 0.3545 | 1.0000 |
| 0.30 | 0.2624 | +14.0% | 1.0000 | 1.0000 | 0.8164 | 1.0000 |

- **MDE (power $\ge 0.80$):** S `0.2`, M `0.2`, D `0.3`, Family `0.15`.

## TOST Equivalence ($\pm \log 1.1 = \pm 0.0953$, $\alpha = 0.05/3$ per side)

| Module | Mean $\log a_u$ | $1 - 2\alpha$ CI | Equivalent ($\pm 10\%$)? |
|---|---|---|---|
| S | -0.0005 | [-0.0950, 0.0940] | True |
| M | -0.0134 | [-0.1055, 0.0787] | False |
| D | -0.0723 | [-0.2423, 0.0977] | False |
