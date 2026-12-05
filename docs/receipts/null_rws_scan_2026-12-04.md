# Receipt: Test 4 `rws_scan` — RWS Sign Reversal, Spectral Decomposition, and Signed $\rho$ Scan (2026-12-04)

Seal `docs/laminar_motif/SEAL_RWS_SCAN.md` governs. Retrospective sensitivity analysis; all sealed verdicts unchanged.

## Known-Answer Checks (all PASS)
- **K1:** Baseline $L_-$ reproduces stored `<tag>_verdict.json` across all 21 runs (max abs diff `4.213e-14`, `crossing_2se` 21/21 exact).
- **K2:** Spectral identity $|P_\pm - (P_A + P_G \pm P_\text{cross})|/\max P$ max rel err `1.558e-15` (< 1e-9).
- **K3:** Synthetic $\rho_\text{eff}=0.60$, amplitude ratio $1.00$ -> $P_+/P_A = 3.200016$ (expected 3.20), $P_-/P_A = 0.800006$ (expected 0.80).

## Part A — Baseline Sign Reversal ($L_+$ additive vs $L_-$ subtractive)

| Run | $r_{ab}$ ($L_- \to L_+$) | $r_{gm}$ ($L_- \to L_+$) | mid-$\gamma$ ($L_- \to L_+$) | crossing ($L_- \to L_+$) |
|---|---|---|---|---|
| `t8_ref_n4000_s1_T8` | 0.839 -> 0.884 | 0.400 -> 0.319 | 0.258 -> 0.432 | True -> True |
| `t8_ref_n4000_s2_T8` | 0.857 -> 0.909 | 0.137 -> 0.075 | 0.264 -> 0.410 | False -> True |
| `t8_ref_n4000_s3_T8` | 0.827 -> 0.881 | 0.407 -> 0.364 | 0.231 -> 0.395 | True -> True |
| `t8b_ref_n4000_s1_T8` | 0.862 -> 0.907 | 0.330 -> 0.225 | 0.263 -> 0.430 | True -> True |
| `t8b_ref_n4000_s2_T8` | 0.861 -> 0.897 | 0.316 -> 0.167 | 0.278 -> 0.438 | True -> True |
| `t8b_ref_n4000_s3_T8` | 0.827 -> 0.857 | 0.398 -> 0.263 | 0.239 -> 0.418 | True -> True |
| `t8b_dflat_n4000_s1_T8` | 0.835 -> 0.842 | -0.820 -> -0.828 | 0.224 -> 0.241 | False -> False |
| `t8b_dflat_n4000_s2_T8` | 0.820 -> 0.829 | -0.839 -> -0.841 | 0.163 -> 0.201 | False -> False |
| `t8b_dflat_n4000_s3_T8` | 0.856 -> 0.869 | -0.808 -> -0.831 | 0.230 -> 0.230 | False -> False |
| `t8b_drev_n4000_s1_T8` | 0.695 -> 0.714 | -0.852 -> -0.853 | 0.041 -> 0.045 | False -> False |
| `t8b_drev_n4000_s2_T8` | 0.693 -> 0.712 | -0.851 -> -0.853 | 0.058 -> 0.060 | False -> False |
| `t8b_drev_n4000_s3_T8` | 0.705 -> 0.724 | -0.852 -> -0.855 | 0.045 -> 0.065 | False -> False |
| `t8b_rflat_n4000_s1_T8` | -0.706 -> -0.670 | 0.510 -> 0.529 | 0.205 -> 0.205 | False -> False |
| `t8b_rflat_n4000_s2_T8` | -0.717 -> -0.681 | 0.502 -> 0.522 | 0.213 -> 0.195 | False -> False |
| `t8b_rflat_n4000_s3_T8` | -0.709 -> -0.674 | 0.514 -> 0.543 | 0.228 -> 0.219 | False -> False |
| `t8b_rrev_n4000_s1_T8` | -0.739 -> -0.734 | 0.496 -> 0.506 | 0.109 -> 0.116 | False -> False |
| `t8b_rrev_n4000_s2_T8` | -0.738 -> -0.734 | 0.497 -> 0.505 | 0.099 -> 0.105 | False -> False |
| `t8b_rrev_n4000_s3_T8` | -0.740 -> -0.736 | 0.491 -> 0.505 | 0.107 -> 0.109 | False -> False |
| `e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8` | 0.553 -> 0.404 | 0.643 -> 0.411 | 0.558 -> 0.531 | False -> False |
| `e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8` | 0.780 -> 0.772 | 0.542 -> 0.524 | 0.377 -> 0.465 | True -> True |
| `e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8` | 0.920 -> 0.895 | 0.468 -> 0.413 | 0.254 -> 0.347 | True -> True |

## T8B Gain Decomposition ($L_-$ vs $L_+$)

| Arm | $L_-$ class | $L_+$ class | $L_-$ $\varphi_{r_{gm}}$ | $L_+$ $\varphi_{r_{gm}}$ | $L_-$ $\varphi_{r_{ab}}$ | $L_+$ $\varphi_{r_{ab}}$ |
|---|---|---|---|---|---|---|
| `dflat` | composition change | composition change | [1.014, 1.006, 1.019] | [0.995, 0.999, 0.999] | [] | [0.586, 0.815] |
| `drev` | composition change | composition change | [1.001, 1.002, 1.001] | [1.001, 1.003, 1.002] | [0.719, 0.659, 0.794] | [0.898, 0.819, 0.833] |
| `rflat` | composition change | composition change | [0.904, 0.935, 0.829] | [0.953, 0.955, 0.906] | [0.372, 0.436, 0.397] | [0.655, 0.731, 0.737] |
| `rrev` | composition change | composition change | [0.954, 0.942, 0.937] | [0.993, 0.981, 0.963] | [0.859, 0.932, 0.896] | [0.935, 0.967, 0.967] |

## Part B — 42-Point Signed $\rho$ Scan
- **Weight-dependence call:** **not weight-dependent over the grid**
- Reference cells with $r_{gm} \ge 0.6$ on $\ge 2/3$ seeds: `0` ([])
- Max reference $r_{gm}$ over 42-point grid: `0.4137` (`t8_ref_n4000_s3_T8`, `sub_V55_a2.0`)
- Max mid-depth gamma over 42-point grid: `0.6403` (`e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8`, `pure_ampa`)
