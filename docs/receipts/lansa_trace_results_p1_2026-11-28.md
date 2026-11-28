numeric tokens found: 721; rows: 697

# Trace: numeric tokens in results.tex lines 1-318 (lane A, part 1)

Dispatcher corrections (2026-11-28, after the agy review; the rows below are not rewritten):
- 44 to 45 PASS rows check a verdict tag label, not a result (35 run-tag rows, 9 verdict-tag seed rows). The 35 literal-constant rows are UNKNOWN, not PASS.
- Rows 179 say "B = 1 deep-21 level". The records are B = 1.41: `results/laminar_e2/t1_sstd21_n4000_s{1,2,3}_T8.json` (layout `kd1p41_sst15_sstd21`), verdicts r_ab 0.3200, 0.4728, 0.3765.
- The rows at p1 lines 404 and 796 (both results.tex line 190) say `results/viz/paper_w7/band_scatter.json` is absent. It is on disk and hashed at `paper/jomission_lansa/data/sources_sha256.txt:138`.
- Six rows (p1 lines 193-194, 199-200, 219-220) carry "invalid literal" in the value-in-source column: script errors, not missing sources. The agy review also flagged p1 lines 270 and 434-436; not checked here.

Clone: /home/hamm/workspace/dev/lansa-lane-A at aa868ca (detached). Text: paper/jomission_lansa/sections/results.tex. Each row is one token, matched in order to its spec entry (line, token text checked); values read from the repo file named at run time. Verdict: PASS = text equals source rounded to the text's decimals (ROUND_HALF_UP); DEFECT = not equal, both values shown; UNKNOWN = no source key, or two keys both match. `derived` in the source column = recomputed from keyed source values; `doc` = a repo document line. Not-a-result tokens are gaps under OPEN.

| line | value as written | source path and key | value in source | verdict |
|---|---|---|---|---|
| 8 | 11 | paper/jomission_lansa/data/readout_capacity_loao.json areas (count) | 11 | PASS |
| 9 | 21 | docs/laminar_motif/data/lansa_density_X.json axes.bin_center_rel_L4 (count) | 21 | PASS |
| 9 | -0.6 | docs/laminar_motif/data/lansa_density_X.json axes.bin_center_rel_L4[0] | -0.6 | PASS |
| 9 | +0.4 | docs/laminar_motif/data/lansa_density_X.json axes.bin_center_rel_L4[-1] | 0.4 | PASS |
| 10 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 10 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 11 | 10 | docs/laminar_motif/SEAL_T1.md line 33 'r_ab, image 10-30 Hz' | 10 | PASS |
| 11 | 30 | docs/laminar_motif/SEAL_T1.md line 33 'r_ab, image 10-30 Hz' | 30 | PASS |
| 11 | -0.2 | derived: depth argmax of 50-150 Hz relative power, docs/laminar_motif/data/lansa_lfp_Y.json (mean over 11 areas) | -0.2 | PASS |
| 16 | three | results/laminar_e2/lfs_n4000_s2_T8.json depth_rel_L4 (count) | 3 | PASS |
| 16 | -0.4 | results/laminar_e2/lfs_n4000_s2_T8.json depth_rel_L4.S | -0.4 | PASS |
| 16 | 0 | results/laminar_e2/lfs_n4000_s2_T8.json depth_rel_L4.M | 0 | PASS |
| 16 | +0.3 | results/laminar_e2/lfs_n4000_s2_T8.json depth_rel_L4.D | 0.3 | PASS |
| 19 | 0.25 | results/laminar_e2/lfs_n4000_s2_T8.json rho.S | 0.25 | PASS |
| 19 | 1 | results/laminar_e2/lfs_n4000_s2_T8.json rho.M | 1 | PASS |
| 19 | 2 | results/laminar_e2/lfs_n4000_s2_T8.json rho.D | 2 | PASS |
| 20 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 20 | 14251 | results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json N | 1.425e+04 | PASS |
| 20 | 6870 | results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json modules[S].N | 6870 | PASS |
| 20 | 4356 | results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json modules[M].N | 4356 | PASS |
| 20 | 3025 | results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json modules[D].N | 3025 | PASS |
| 22 | -0.10 | derived: depth argmax of median-over-areas PV density, docs/laminar_motif/data/lansa_density_X.json | -0.1 | PASS |
| 22 | 0.28 | derived: PV median density / max, at +0.30, docs/laminar_motif/data/lansa_density_X.json | 0.283353 | PASS |
| 22 | +0.30 | docs/laminar_motif/data/lansa_density_X.json axes.bin_center_rel_L4 (+0.30 bin) | 0.3 | PASS |
| 22 | 868 | results/laminar_e2/lfs_n4000_s2_T8.json sizes.S.PV | 868 | PASS |
| 22 | 344 | results/laminar_e2/lfs_n4000_s2_T8.json sizes.M.PV | 344 | PASS |
| 22 | 159 | results/laminar_e2/lfs_n4000_s2_T8.json sizes.D.PV | 159 | PASS |
| 32 | 11 | docs/laminar_motif/data/lansa_density_X.json axes.areas (count) | 11 | PASS |
| 34 | 11 | docs/laminar_motif/data/lansa_density_X.json axes.areas (count) | 11 | PASS |
| 34 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 35 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 37 | 21 | results/laminar_e2/t1_sstd21_n4000_s1_T8.json tau_sst_e_ms.D | 21 | PASS |
| 40 | two | structural count (two curves: SOM and CB); no stored key — no source key | — | UNKNOWN |
| 47 | one | structural count (one isolated module); no stored module-count key — no source key | — | UNKNOWN |
| 47 | five | results/laminar_e0/e0_result.json estimands.f_pk_Hz.per_seed (count) | 5 | PASS |
| 48 | 34.0 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.mean | 34 | PASS |
| 48 | 33.8 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.reference | 33.8 | PASS |
| 48 | 1 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.limit | 1 | PASS |
| 48 | 7.16 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.mean | 7.16 | PASS |
| 48 | 7.04 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.reference | 7.04 | PASS |
| 48 | 0.34 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.limit | 0.34 | PASS |
| 49 | 1.08 | results/laminar_e0/e0_result.json estimands.rate_E_Hz.mean | 1.07955 | PASS |
| 49 | 11.28 | results/laminar_e0/e0_result.json estimands.rate_PV_Hz.mean | 11.2806 | PASS |
| 49 | 6.78 | results/laminar_e0/e0_result.json estimands.rate_SST_Hz.mean | 6.77608 | PASS |
| 51 | 34.0 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.mean (comment) | 34 | PASS |
| 51 | 7.16 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.mean (comment) | 7.16 | PASS |
| 51 | 1.07955 | results/laminar_e0/e0_result.json estimands.rate_E_Hz.mean (comment) | 1.07955 | PASS |
| 51 | 11.28056 | results/laminar_e0/e0_result.json estimands.rate_PV_Hz.mean (comment) | 11.2806 | PASS |
| 51 | 6.77608 | results/laminar_e0/e0_result.json estimands.rate_SST_Hz.mean (comment) | 6.77608 | PASS |
| 53 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 53 | 2 | results/laminar_e1/e1_result.json per_seed key '2.0' | 2 | PASS |
| 54 | 46.0 | derived: mean over seeds 1-3 of E1 peak_freq_E_Hz at rho 0.25 | 46 | PASS |
| 54 | 39.7 | derived: mean over seeds 1-3 of E1 peak_freq_E_Hz at rho 0.5 | 39.6667 | PASS |
| 54 | 34.0 | derived: mean over seeds 1-3 of E1 peak_freq_E_Hz at rho 1.0 | 34 | PASS |
| 54 | 27.0 | derived: mean over seeds 1-3 of E1 peak_freq_E_Hz at rho 2.0 | 27 | PASS |
| 54 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 54 | 0.5 | results/laminar_e1/e1_result.json per_seed key '0.5' | 0.5 | PASS |
| 54 | 1 | results/laminar_e1/e1_result.json per_seed key '1.0' | 1 | PASS |
| 54 | 2 | results/laminar_e1/e1_result.json per_seed key '2.0' | 2 | PASS |
| 54 | -6.27 | results/laminar_e1/e1_result.json conditions.c2_negative_slope_per_seed.mean_slope | -6.26667 | PASS |
| 55 | -6.6 | results/laminar_e1/e1_result.json conditions.c2.per_seed_slope.1 | -6.6 | PASS |
| 55 | -5.9 | results/laminar_e1/e1_result.json conditions.c2.per_seed_slope.2 | -5.9 | PASS |
| 55 | -6.3 | results/laminar_e1/e1_result.json conditions.c2.per_seed_slope.3 | -6.3 | PASS |
| 55 | 95 | derived: 100 x (1 - alpha), results/laminar_e1/e1_result.json conditions.c4.alpha | 95 | PASS |
| 55 | -7.14 | derived: t-interval (n=3) of E1 per_seed_slope | -7.13907 | PASS |
| 55 | -5.39 | derived: t-interval (n=3) of E1 per_seed_slope | -5.39427 | PASS |
| 55 | 3 | derived: count of E1 per_seed_slope | 3 | PASS |
| 55 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1/e1_result.json conditions.c4.n_draws — literal in spec; no repo key read | — | UNKNOWN |
| 55 | 10001 | derived: n_draws + 1, results/laminar_e1/e1_result.json conditions.c4.n_draws | 1e+04 | PASS |
| 55 | 10000 | results/laminar_e1/e1_result.json conditions.c4.n_draws | 1e+04 | PASS |
| 56 | 3 | derived: count of E1 per_seed_slope | 3 | PASS |
| 56 | one | structural count (one module); no stored module-count key — no source key | — | UNKNOWN |
| 58 | 2 | results/laminar_e1/e1_result.json per_seed key '2.0' | 2 | PASS |
| 58 | 27 | derived: mean over seeds 1-3 of E1 peak_freq_E_Hz at rho 2.0 | 27 | PASS |
| 58 | 4 | results/laminar_e1/e1_result.json per_seed key '4.0' | 4 | PASS |
| 58 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 58 | 4 | results/laminar_e1/e1_result.json per_seed key '4.0' (oscillates false) | 4 | PASS |
| 62 | 6 | results/laminar_e1b/e1b_result.json arm_A.seed_labels.1 | 6 | PASS |
| 62 | 8 | results/laminar_e1b/e1b_result.json arm_A.seed_labels.3 | 8 | PASS |
| 62 | 10 | results/laminar_e1b/e1bB_rho0.25_seed6.receipt.json peak_e1b.band_Hz[0] | 10 | PASS |
| 62 | 80 | results/laminar_e1b/e1bB_rho0.25_seed6.receipt.json peak_e1b.band_Hz[1] | 80 | PASS |
| 62 | 750 | results/laminar_e1b/e1bB_rho0.25_seed6.receipt.json declared_sizes.PV | 750 | PASS |
| 62 | 10 | results/laminar_e1b/e1bB_rho0.25_seed6.receipt.json peak_e1b.band_Hz[0] | 10 | PASS |
| 62 | 80 | results/laminar_e1b/e1bB_rho0.25_seed6.receipt.json peak_e1b.band_Hz[1] | 80 | PASS |
| 62 | 1 | results/laminar_e1/e1_result.json per_seed key '1' (seeds 1-3) | 1 | PASS |
| 62 | 3 | results/laminar_e1/e1_result.json per_seed key '3' (seeds 1-3) | 3 | PASS |
| 62 | 6 | results/laminar_e1b/e1b_result.json arm_A.seed_labels.1 | 6 | PASS |
| 62 | 8 | results/laminar_e1b/e1b_result.json arm_A.seed_labels.3 | 8 | PASS |
| 62 | one | docs/laminar_motif/E1B_SEAL.md line 97-98 ('the smoke run'); count structural — no source key | — | UNKNOWN |
| 62 | 0 | docs/laminar_motif/E1B_SEAL.md lines 97-98 'On seed 0' | 0 | PASS |
| 62 | 4 | docs/laminar_motif/E1B_SEAL.md lines 97-98 'arm B rho = 4' | 4 | PASS |
| 62 | 26 | docs/laminar_motif/E1B_SEAL.md lines 97-98 '26 Hz peak' | 26 | PASS |
| 62 | 22 | docs/laminar_motif/E1B_SEAL.md lines 97-98 'excess 22' | 22 | PASS |
| 62 | -6.2 | results/laminar_e1b/e1b_result.json arm_A.conditions.c2.mean_slope | -6.2 | PASS |
| 62 | 95 | derived: 100 x (1 - alpha), results/laminar_e1b/e1b_result.json arm_A.conditions.c4.alpha | 95 | PASS |
| 62 | -7.75 | derived: t-interval (n=3) of arm A per_seed_slope | -7.75134 | PASS |
| 62 | -4.65 | derived: t-interval (n=3) of arm A per_seed_slope | -4.64866 | PASS |
| 63 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1b/e1b_result.json arm_A.c4.n_draws — literal in spec; no repo key read | — | UNKNOWN |
| 63 | 10001 | derived: n_draws + 1, results/laminar_e1b/e1b_result.json arm_A.c4.n_draws | 1e+04 | PASS |
| 63 | 4 | results/laminar_e1b/e1b_result.json arm_A.per_seed.1 key '4.0' (rho 4) | 4 | PASS |
| 63 | two | derived: count of arm A seeds with rho 4 not oscillating | 2 | PASS |
| 64 | 3.4 | results/laminar_e1b/e1b_result.json arm_A.per_seed.1.'4.0'.peak_excess_E | 3.41593 | PASS |
| 64 | 3.7 | results/laminar_e1b/e1b_result.json arm_A.per_seed.3.'4.0'.peak_excess_E | 3.68422 | PASS |
| 64 | 4 | docs/laminar_motif/E1B_SEAL.md line 10 'excess threshold of 4' | 4 | PASS |
| 64 | 4.5 | results/laminar_e1b/e1b_result.json arm_A.per_seed.2.'4.0'.peak_excess_E | 4.52558 | PASS |
| 64 | 21 | results/laminar_e1b/e1b_result.json arm_A.conditions.c3.per_seed_drop_Hz.2 | 21 | PASS |
| 64 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 65 | four | derived: count of E1b arm B criteria (c1..c4) | 4 | PASS |
| 65 | five | derived: count of arm B rho levels oscillating in seed 1 (c1 per_seed) | 5 | PASS |
| 65 | five | derived: count of arm B rho levels oscillating in every seed (c1 per_seed) | 5 | PASS |
| 66 | -4.3 | results/laminar_e1b/e1b_result.json arm_B.conditions.c2.mean_slope | -4.3 | PASS |
| 66 | 95 | derived: 100 x (1 - alpha), results/laminar_e1b/e1b_result.json arm_B.c4.alpha | 95 | PASS |
| 66 | -5.29 | derived: t-interval (n=3) of arm B per_seed_slope | -5.29366 | PASS |
| 66 | -3.31 | derived: t-interval (n=3) of arm B per_seed_slope | -3.30634 | PASS |
| 66 | 17 | results/laminar_e1b/e1b_result.json arm_B.conditions.c3.mean_drop_Hz | 17 | PASS |
| 66 | 95 | derived: 100 x (1 - alpha), results/laminar_e1b/e1b_result.json arm_B.c4.alpha | 95 | PASS |
| 66 | 12.0 | derived: t-interval (n=3) of arm B per_seed_drop_Hz | 12.0317 | PASS |
| 66 | 22.0 | derived: t-interval (n=3) of arm B per_seed_drop_Hz | 21.9683 | PASS |
| 66 | 17 | results/laminar_e1b/e1b_result.json arm_B.conditions.c3.per_seed_drop_Hz.1 | 17 | PASS |
| 66 | 15 | results/laminar_e1b/e1b_result.json arm_B.conditions.c3.per_seed_drop_Hz.2 | 15 | PASS |
| 66 | 19 | results/laminar_e1b/e1b_result.json arm_B.conditions.c3.per_seed_drop_Hz.3 | 19 | PASS |
| 66 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1b/e1b_result.json arm_B.c4.n_draws — literal in spec; no repo key read | — | UNKNOWN |
| 66 | 10001 | derived: n_draws + 1, results/laminar_e1b/e1b_result.json arm_B.c4.n_draws | 1e+04 | PASS |
| 67 | 938 | derived: min over arm B receipts of PV + SOM (rho 0.25) | 938 | PASS |
| 67 | 3750 | derived: max over arm B receipts of PV + SOM (rho 4) | 3750 | PASS |
| 68 | two | derived: count of E1b arms (arm_A, arm_B) | 2 | PASS |
| 68 | three | derived: count of E1b seed labels | 3 | PASS |
| 69 | 46 | results/laminar_e1/e1_result.json per_seed.1.0.25.peak_freq_E_Hz | 46 | PASS |
| 69 | 40 | results/laminar_e1/e1_result.json per_seed.1.0.5.peak_freq_E_Hz | 40 | PASS |
| 69 | 34 | results/laminar_e1/e1_result.json per_seed.1.1.0.peak_freq_E_Hz | 34 | PASS |
| 69 | 26 | results/laminar_e1/e1_result.json per_seed.1.2.0.peak_freq_E_Hz | 26 | PASS |
| 69 | 45 | results/laminar_e1/e1_result.json per_seed.2.0.25.peak_freq_E_Hz | 45 | PASS |
| 69 | 39 | results/laminar_e1/e1_result.json per_seed.2.0.5.peak_freq_E_Hz | 39 | PASS |
| 69 | 34 | results/laminar_e1/e1_result.json per_seed.2.1.0.peak_freq_E_Hz | 34 | PASS |
| 69 | 27 | results/laminar_e1/e1_result.json per_seed.2.2.0.peak_freq_E_Hz | 27 | PASS |
| 69 | 47 | results/laminar_e1/e1_result.json per_seed.3.0.25.peak_freq_E_Hz | 47 | PASS |
| 69 | 40 | results/laminar_e1/e1_result.json per_seed.3.0.5.peak_freq_E_Hz | 40 | PASS |
| 69 | 34 | results/laminar_e1/e1_result.json per_seed.3.1.0.peak_freq_E_Hz | 34 | PASS |
| 69 | 28 | results/laminar_e1/e1_result.json per_seed.3.2.0.peak_freq_E_Hz | 28 | PASS |
| 69 | -6.2667 | results/laminar_e1/e1_result.json conditions.c2.mean_slope | -6.26667 | PASS |
| 69 | 0.0 | results/laminar_e1/e1_result.json conditions.c4.p_value | 0 | PASS |
| 78 | 34.0 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.mean | 34 | PASS |
| 78 | 33.8 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.reference | 33.8 | PASS |
| 78 | 1 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.limit | 1 | PASS |
| 79 | 7.16 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.mean | 7.16 | PASS |
| 79 | 7.04 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.reference | 7.04 | PASS |
| 79 | 0.34 | results/laminar_e0/e0_result.json estimands.lag_PV_SOM_ms.limit | 0.34 | PASS |
| 80 | 1.08 | results/laminar_e0/e0_result.json estimands.rate_E_Hz.mean | 1.07955 | PASS |
| 80 | 11.28 | results/laminar_e0/e0_result.json estimands.rate_PV_Hz.mean | 11.2806 | PASS |
| 80 | 6.78 | results/laminar_e0/e0_result.json estimands.rate_SST_Hz.mean | 6.77608 | PASS |
| 80 | 6.1 | derived: 100 x E rate limit / reference | 6.1 | PASS |
| 80 | 1.2 | derived: 100 x PV rate limit / reference | 1.2 | PASS |
| 80 | 8.2 | derived: 100 x SST rate limit / reference | 8.2 | PASS |
| 81 | 5 | results/laminar_e0/e0_result.json estimands.f_pk_Hz.per_seed (count) | 5 | PASS |
| 83 | -6.27 | results/laminar_e1/e1_result.json conditions.c2.mean_slope | -6.26667 | PASS |
| 83 | 1 | derived: numerator of 1/(n_draws+1) — literal in spec; no repo key read | — | UNKNOWN |
| 83 | 10001 | derived: n_draws + 1, results/laminar_e1/e1_result.json conditions.c4.n_draws | 1e+04 | PASS |
| 84 | 4 | results/laminar_e1/e1_result.json conditions.c1.per_seed.1 | 4 | PASS |
| 84 | 5 | derived: count of E1 rho levels | 5 | PASS |
| 84 | 4 | results/laminar_e1/e1_result.json conditions.c1.threshold | 4 | PASS |
| 85 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 85 | 4 | results/laminar_e1/e1_result.json per_seed key '4.0' | 4 | PASS |
| 85 | 4 | results/laminar_e1/e1_result.json per_seed key '4.0' (no oscillation) | 4 | PASS |
| 85 | 3 | results/laminar_e1/e1_result.json conditions.c3.threshold_Hz | 3 | PASS |
| 86 | 3 | derived: count of E1 per_seed_slope | 3 | PASS |
| 89 | five | derived: count of E0 seeds | 5 | PASS |
| 89 | 12 | docs/laminar_motif/E0_SEAL.md line 24 'T 12 s' | 12 | PASS |
| 89 | 2 | docs/laminar_motif/E0_SEAL.md line 24 'first 2 s discarded' | 2 | PASS |
| 89 | three | derived: count of E1 seeds | 3 | PASS |
| 89 | 0.25 | results/laminar_e1/e1_result.json per_seed key '0.25' | 0.25 | PASS |
| 89 | 0.5 | results/laminar_e1/e1_result.json per_seed key '0.5' | 0.5 | PASS |
| 89 | 1 | results/laminar_e1/e1_result.json per_seed key '1.0' | 1 | PASS |
| 89 | 2 | results/laminar_e1/e1_result.json per_seed key '2.0' | 2 | PASS |
| 89 | 4 | results/laminar_e1/e1_result.json per_seed key '4.0' | 4 | PASS |
| 90 | 10000 | results/laminar_e1/e1_result.json conditions.c4.n_draws | 1e+04 | PASS |
| 90 | 0 | results/laminar_e1/e1_result.json conditions.c4.p_value | 0 | PASS |
| 90 | 1 | derived: numerator of 1/(n_draws+1) — literal in spec; no repo key read | — | UNKNOWN |
| 90 | 10001 | derived: n_draws + 1, results/laminar_e1/e1_result.json conditions.c4.n_draws | 1e+04 | PASS |
| 95 | 1 | derived: lowest seed of the N=4000 reference runs (mid_gamma.json runs) — min(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 95 | 3 | derived: highest seed of the N=4000 reference runs (mid_gamma.json runs) — max(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 97 | 810 | derived: realized E-to-E edges per E cell, S, results/viz/paper_w3 details edges.e_e_S / modules[S].N_E | 809.79 | PASS |
| 97 | 513 | derived: realized E-to-E edges per E cell, M | 513.294 | PASS |
| 97 | 356 | derived: realized E-to-E edges per E cell, D | 356.312 | PASS |
| 98 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 98 | 1 | derived: lowest seed of the N=4000 reference runs — min(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 98 | 3 | derived: highest seed of the N=4000 reference runs — max(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 98 | two | structural count (two band profiles); no stored key — no source key | — | UNKNOWN |
| 98 | two | derived: count of reference seeds with crossing_2se true | 2 | PASS |
| 99 | -0.4 | results/viz/paper_w3 details modules[S].depth_rel_L4 | -0.4 | PASS |
| 100 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 100 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 101 | -0.2 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[0] | -0.2 | PASS |
| 101 | 0 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[-1] | 0 | PASS |
| 101 | 0.19 | paper/jomission_lansa/data/readout_sensitivity.json runs.sigma.0.15.mid_gamma (12 runs, min) | 0.185582 | PASS |
| 101 | 0.31 | paper/jomission_lansa/data/readout_sensitivity.json runs.sigma.0.15.mid_gamma (12 runs, max) | 0.30807 | PASS |
| 101 | twelve | derived: count of runs in readout_sensitivity.json | 12 | PASS |
| 102 | 0.23 | paper/jomission_lansa/data/mid_gamma.json runs[reference 3] 'mid [-0.2,0]' (min) | 0.230683 | PASS |
| 102 | 0.26 | paper/jomission_lansa/data/mid_gamma.json runs[reference 3] 'mid [-0.2,0]' (max) | 0.264003 | PASS |
| 102 | 0.85 | paper/jomission_lansa/data/mid_gamma.json observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 102 | -0.6 | paper/jomission_lansa/data/mid_gamma.json key 'S [-0.6,-0.3]' (band limit) — literal in spec; no repo key read | — | UNKNOWN |
| 102 | -0.3 | paper/jomission_lansa/data/mid_gamma.json key 'S [-0.6,-0.3]' (band limit) — literal in spec; no repo key read | — | UNKNOWN |
| 102 | 0.66 | paper/jomission_lansa/data/mid_gamma.json runs 'S [-0.6,-0.3]' (min over 12 runs) | 0.655087 | PASS |
| 103 | 0.80 | paper/jomission_lansa/data/mid_gamma.json observed 'S [-0.6,-0.3]' | 0.798755 | PASS |
| 104 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 104 | 1 | derived: lowest reference seed — min(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 104 | 3 | derived: highest reference seed — max(int(k.split('_s')[1].split('_')[0]) for k in MID_REF) | expr error: invalid literal for int() with base 10: 'st15' | UNKNOWN |
| 104 | 2 | results/laminar_e2/lfs_n4000_s2_T8_verdict.json discard_s | 2 | PASS |
| 104 | 0.39 | results/laminar_e2 t8_summary.json runs.ref rates_E_hz.S (min) | 0.390896 | PASS |
| 104 | 0.41 | results/laminar_e2 t8_summary.json runs.ref rates_E_hz.S (max) | 0.410285 | PASS |
| 104 | 0.73 | paper/jomission_lansa/data/t8_summary.json runs.ref rates_E_hz.M (min) | 0.731916 | PASS |
| 104 | 0.75 | paper/jomission_lansa/data/t8_summary.json runs.ref rates_E_hz.M (max) | 0.754226 | PASS |
| 105 | 1.45 | paper/jomission_lansa/data/t8_summary.json runs.ref rates_E_hz.D (min) | 1.44857 | PASS |
| 105 | 1.58 | paper/jomission_lansa/data/t8_summary.json runs.ref rates_E_hz.D (max) | 1.57761 | PASS |
| 105 | 5.6 | paper/jomission_lansa/data/t8_summary.json? no: results/laminar_e2 t1_kd selection level 1 rates S.PV (min) | 5.62346 | PASS |
| 105 | 5.7 | results/laminar_e2 t1_kd selection level 1 rates S.PV (max) | 5.68164 | PASS |
| 105 | 11.8 | results/laminar_e2 t1_kd selection level 1 rates M.PV (min) | 11.8169 | PASS |
| 105 | 11.9 | results/laminar_e2 t1_kd selection level 1 rates M.PV (max) | 11.8813 | PASS |
| 105 | 22.1 | results/laminar_e2 t1_kd selection level 1 rates D.PV (min) | 22.0954 | PASS |
| 105 | 22.6 | results/laminar_e2 t1_kd selection level 1 rates D.PV (max) | 22.5639 | PASS |
| 105 | 4.7 | results/laminar_e2 t1_kd selection level 1 rates S.SOM (min) | 4.69508 | PASS |
| 105 | 5.0 | results/laminar_e2 t1_kd selection level 1 rates S.SOM (max) | 5.0169 | PASS |
| 105 | 6.8 | results/laminar_e2 t1_kd selection level 1 rates M.SOM (min) | 6.82074 | PASS |
| 105 | 6.9 | results/laminar_e2 t1_kd selection level 1 rates M.SOM (max) | 6.92297 | PASS |
| 105 | 9.0 | results/laminar_e2 t1_kd selection level 1 rates D.SOM (min) | 9.0303 | PASS |
| 105 | 9.4 | results/laminar_e2 t1_kd selection level 1 rates D.SOM (max) | 9.38976 | PASS |
| 106 | 1 | results/laminar_e2/t1_kd_n4000_selection.json level '1' (B = 1) | 1 | PASS |
| 107 | two | structural count (two band profiles); no stored key — no source key | — | UNKNOWN |
| 107 | 0.6 | UNKNOWN threshold: no 0.6 criterion stored in docs/laminar_motif seals or JSON — no source key | — | UNKNOWN |
| 108 | two | structural count (two nulls); no stored key — no source key | — | UNKNOWN |
| 108 | two | derived: count of 'halves' (r1, r2) in sw verdict | 2 | PASS |
| 112 | three | structural count (three accounts); no stored key — no source key | — | UNKNOWN |
| 113 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 113 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 115 | 10 | no stored tolerance key for identity check (grep for 1e-9 in results and data found none) — no source key | — | UNKNOWN |
| 115 | -9 | no stored tolerance key for identity check — no source key | — | UNKNOWN |
| 116 | 12 | derived: count of runs in readout_sensitivity.json | 12 | PASS |
| 116 | 0 | derived: min over 12 runs of cross_fraction_mid_gamma (percent) | 0 | PASS |
| 116 | 12 | derived: max over 12 runs of cross_fraction_mid_gamma (percent) | 12 | PASS |
| 116 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 116 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 116 | -0.2 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[0] | -0.2 | PASS |
| 116 | 0 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[-1] | 0 | PASS |
| 117 | 0.19 | derived: min over 12 runs of mid_gamma_auto_only | 0.187959 | PASS |
| 117 | 0.30 | derived: max over 12 runs of mid_gamma_auto_only | 0.303882 | PASS |
| 117 | 72 | derived: min over 12 runs of auto_share_mid_gamma.M (percent) | 72 | PASS |
| 117 | 81 | derived: max over 12 runs of auto_share_mid_gamma.M (percent) | 81 | PASS |
| 118 | -0.4 | results/viz/paper_w3 details modules[S].depth_rel_L4 | -0.4 | PASS |
| 119 | 97 | derived: min over 12 runs of max_contact_lead_unit_counts.S | 97 | PASS |
| 119 | 101 | derived: max over 12 runs of max_contact_lead_unit_counts.S | 101 | PASS |
| 119 | 101 | derived: number of integer frequencies in 50-150 Hz — literal in spec; no repo key read | — | UNKNOWN |
| 119 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 119 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 119 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 119 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 120 | two | structural count (two observations); no stored key — no source key | — | UNKNOWN |
| 121 | 43 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=4000) — DOCN('docs/laminar_motif/FINDINGS_2026-11-10.md', r'seed-mean S peak (\d+), (\d+), (\d+) Hz', 3) | expr error: doc pattern not found: docs/laminar_motif/FINDINGS_2026-11-10.md seed-mean S peak (\d+), (\d+), (\d+) Hz | UNKNOWN |
| 121 | 11 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 '(M 9.3, 10, 11' (N=4000) | 11 | PASS |
| 121 | 12 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'D 10.3, 11.3, 12' (N=4000) | 12 | PASS |
| 121 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 122 | 46 | derived: mean over seeds 1-3 of E1 peak at rho 0.25 | 46 | PASS |
| 122 | 34 | derived: mean over seeds 1-3 of E1 peak at rho 1.0 | 34 | PASS |
| 122 | 27 | derived: mean over seeds 1-3 of E1 peak at rho 2.0 | 27 | PASS |
| 123 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 123 | 26 | derived: min of E1 peaks at rho <= 2 over seeds 1-3 | 26 | PASS |
| 123 | 47 | derived: max of E1 peaks at rho <= 2 over seeds 1-3 | 47 | PASS |
| 123 | 2 | derived: rho bound 2 (key '2.0') | 2 | PASS |
| 123 | 24 | derived: min of E1b arm B peaks at rho 4 over seeds 6-8 | 24 | PASS |
| 123 | 26 | derived: max of E1b arm B peaks at rho 4 over seeds 6-8 | 26 | PASS |
| 123 | 4 | results/laminar_e1b/e1b_result.json arm_B.per_seed.1 key '4.0' (rho 4) | 4 | PASS |
| 124 | 10 | no stored scale key for 'up to 10^4' M spectrum scaling — no source key | — | UNKNOWN |
| 124 | 4 | structural scale exponent ('up to 10^4'); no stored scale key in repo — no source key | — | UNKNOWN |
| 125 | 0.85 | paper/jomission_lansa/data/mid_gamma.json observed 'mid [-0.2,0]' (0.848) | 0.848049 | PASS |
| 126 | 0 | UNKNOWN: source depth 0 of the probe (design parameter), no stored key — no source key | — | UNKNOWN |
| 126 | five | derived: count of contacts_mid in readout_capacity.json | 5 | PASS |
| 126 | -0.2 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[0] | -0.2 | PASS |
| 126 | 0 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[-1] | 0 | PASS |
| 126 | 0.615 | derived: mean over contacts of exp(-z^2/0.15^2) (t8_summary kernel check) | 0.614582 | PASS |
| 127 | 0.15 | paper/jomission_lansa/data/readout_sensitivity.json declared_sigma | 0.15 | PASS |
| 129 | 12 | derived: count of runs in readout_sensitivity.json | 12 | PASS |
| 129 | four | derived: count of sigma widths in readout_sensitivity.json | 4 | PASS |
| 130 | 0.6 | UNKNOWN threshold: r_gm >= 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 130 | 9 | derived: count of 12 runs with r_gm >= 0.6 at sigma 0.20 | 9 | PASS |
| 130 | 12 | derived: count of runs | 12 | PASS |
| 130 | 0.20 | paper/jomission_lansa/data/readout_sensitivity.json sigmas | 0.2 | PASS |
| 130 | 11 | derived: count of 12 runs with r_gm >= 0.6 at sigma 0.25 | 11 | PASS |
| 130 | 12 | derived: count of runs | 12 | PASS |
| 130 | 0.25 | paper/jomission_lansa/data/readout_sensitivity.json sigmas | 0.25 | PASS |
| 131 | 0.15 | paper/jomission_lansa/data/readout_sensitivity.json declared_sigma | 0.15 | PASS |
| 132 | -0.2 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[0] | -0.2 | PASS |
| 132 | 0 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[-1] | 0 | PASS |
| 132 | 0.10 | derived: min of mid_gamma over sigma 0.10-0.25 and 12 runs | 0.104825 | PASS |
| 132 | 0.62 | derived: max of mid_gamma over sigma 0.10-0.25 and 12 runs | 0.62007 | PASS |
| 132 | 0.85 | paper/jomission_lansa/data/mid_gamma.json observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 140 | 0.6 | UNKNOWN threshold: r_gm >= 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 140 | 0.6 | UNKNOWN threshold: r_ab >= 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 142 | 0.10 | paper/jomission_lansa/data/readout_sensitivity.json sigmas[0] (row label) | 0.1 | PASS |
| 142 | 0.13 | derived: min r_proto over 12 runs at sigma 0.10 | 0.133159 | PASS |
| 142 | 0.26 | derived: max r_proto over 12 runs at sigma 0.10 | 0.264972 | PASS |
| 142 | -0.12 | derived: min r_ab over 12 runs at sigma 0.10 | -0.11879 | PASS |
| 142 | 0.66 | derived: max r_ab over 12 runs at sigma 0.10 | 0.664428 | PASS |
| 142 | 0.06 | derived: min r_gm over 12 runs at sigma 0.10 | 0.0624022 | PASS |
| 142 | 0.36 | derived: max r_gm over 12 runs at sigma 0.10 | 0.358183 | PASS |
| 142 | 0 | derived: count r_gm >= 0.6 at sigma 0.10 | 0 | PASS |
| 142 | 0 | derived: count r_gm >= 0.6 and r_ab >= 0.6 at sigma 0.10 | 0 | PASS |
| 142 | 0.10 | derived: min mid_gamma over 12 runs at sigma 0.10 | 0.104825 | PASS |
| 142 | 0.19 | derived: max mid_gamma over 12 runs at sigma 0.10 | 0.190525 | PASS |
| 143 | 0.15 | paper/jomission_lansa/data/readout_sensitivity.json sigmas[1] (row label) | 0.15 | PASS |
| 143 | 0.21 | derived: min r_proto over 12 runs at sigma 0.15 | 0.21084 | PASS |
| 143 | 0.43 | derived: max r_proto over 12 runs at sigma 0.15 | 0.434259 | PASS |
| 143 | -0.20 | derived: min r_ab over 12 runs at sigma 0.15 | -0.198963 | PASS |
| 143 | 0.86 | derived: max r_ab over 12 runs at sigma 0.15 | 0.85683 | PASS |
| 143 | 0.14 | derived: min r_gm over 12 runs at sigma 0.15 | 0.137262 | PASS |
| 143 | 0.51 | derived: max r_gm over 12 runs at sigma 0.15 | 0.505626 | PASS |
| 143 | 0 | derived: count r_gm >= 0.6 at sigma 0.15 | 0 | PASS |
| 143 | 0 | derived: count r_gm >= 0.6 and r_ab >= 0.6 at sigma 0.15 | 0 | PASS |
| 143 | 0.19 | derived: min mid_gamma over 12 runs at sigma 0.15 | 0.185582 | PASS |
| 143 | 0.31 | derived: max mid_gamma over 12 runs at sigma 0.15 | 0.30807 | PASS |
| 144 | 0.20 | paper/jomission_lansa/data/readout_sensitivity.json sigmas[2] (row label) | 0.2 | PASS |
| 144 | 0.29 | derived: min r_proto over 12 runs at sigma 0.20 | 0.294208 | PASS |
| 144 | 0.59 | derived: max r_proto over 12 runs at sigma 0.20 | 0.590901 | PASS |
| 144 | -0.22 | derived: min r_ab over 12 runs at sigma 0.20 | -0.21607 | PASS |
| 144 | 0.88 | derived: max r_ab over 12 runs at sigma 0.20 | 0.878218 | PASS |
| 144 | 0.28 | derived: min r_gm over 12 runs at sigma 0.20 | 0.276387 | PASS |
| 144 | 0.70 | derived: max r_gm over 12 runs at sigma 0.20 | 0.700631 | PASS |
| 144 | 9 | derived: count r_gm >= 0.6 at sigma 0.20 | 9 | PASS |
| 144 | 2 | derived: count r_gm >= 0.6 and r_ab >= 0.6 at sigma 0.20 | 2 | PASS |
| 144 | 0.31 | derived: min mid_gamma over 12 runs at sigma 0.20 | 0.308959 | PASS |
| 144 | 0.47 | derived: max mid_gamma over 12 runs at sigma 0.20 | 0.465314 | PASS |
| 145 | 0.25 | paper/jomission_lansa/data/readout_sensitivity.json sigmas[3] (row label) | 0.25 | PASS |
| 145 | 0.40 | derived: min r_proto over 12 runs at sigma 0.25 | 0.395362 | PASS |
| 145 | 0.69 | derived: max r_proto over 12 runs at sigma 0.25 | 0.691055 | PASS |
| 145 | -0.16 | derived: min r_ab over 12 runs at sigma 0.25 | -0.160263 | PASS |
| 145 | 0.89 | derived: max r_ab over 12 runs at sigma 0.25 | 0.887014 | PASS |
| 145 | 0.50 | derived: min r_gm over 12 runs at sigma 0.25 | 0.496582 | PASS |
| 145 | 0.83 | derived: max r_gm over 12 runs at sigma 0.25 | 0.831009 | PASS |
| 145 | 11 | derived: count r_gm >= 0.6 at sigma 0.25 | 11 | PASS |
| 145 | 4 | derived: count r_gm >= 0.6 and r_ab >= 0.6 at sigma 0.25 | 4 | PASS |
| 145 | 0.44 | derived: min mid_gamma over 12 runs at sigma 0.25 | 0.444533 | PASS |
| 145 | 0.62 | derived: max mid_gamma over 12 runs at sigma 0.25 | 0.62007 | PASS |
| 148 | 9 | derived: count of ladder runs (lfs_n* and sw_n4000 keys) | 9 | PASS |
| 148 | 3 | derived: count of confirmation runs (t1_confirm keys) | 3 | PASS |
| 149 | 12 | derived: count of runs | 12 | PASS |
| 149 | -0.2 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[0] | -0.2 | PASS |
| 149 | 0 | paper/jomission_lansa/data/readout_capacity.json contacts_mid[-1] | 0 | PASS |
| 149 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 149 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 149 | 0.85 | paper/jomission_lansa/data/mid_gamma.json observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 149 | 0.15 | paper/jomission_lansa/data/readout_sensitivity.json declared_sigma | 0.15 | PASS |
| 157 | 1 | results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8_verdict.json seed (tag s1) — literal in spec; no repo key read | — | UNKNOWN |
| 157 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s (T8 protocol) | 8 | PASS |
| 157 | 2 | results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8_verdict.json discard_s | 2 | PASS |
| 158 | 10 | docs/laminar_motif/SEAL_T1.md line 33 'r_ab, image 10-30 Hz' | 10 | PASS |
| 158 | 30 | docs/laminar_motif/SEAL_T1.md line 33 'r_ab, image 10-30 Hz' | 30 | PASS |
| 158 | 50 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 50 | PASS |
| 158 | 150 | docs/laminar_motif/SEAL_T8.md line 26 '(50-150 Hz' | 150 | PASS |
| 159 | 0.15 | paper/jomission_lansa/data/readout_sensitivity.json declared_sigma | 0.15 | PASS |
| 159 | 11 | derived: count of areas in docs/laminar_motif/data/lansa_density_X.json | 11 | PASS |
| 160 | two | structural count (two units' E cell counts); no stored key — no source key | — | UNKNOWN |
| 169 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 169 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 170 | 1 | derived: seed of the scored figure run (tag s1) — literal in spec; no repo key read | — | UNKNOWN |
| 170 | 21 | docs/laminar_motif/data/lansa_lfp_Y.json axes.bin_center_rel_L4 (count) | 21 | PASS |
| 170 | 150 | docs/laminar_motif/data/lansa_lfp_Y.json axes.freq_hz (count) | 150 | PASS |
| 177 | 0.6 | UNKNOWN threshold: both band correlations 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 177 | 1 | derived: seed 1 (selection seed) — literal in spec; no repo key read | — | UNKNOWN |
| 178 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 178 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 178 | 21 | results/laminar_e2/t1_sstd21_n4000_s1_T8.json tau_sst_e_ms.D | 21 | PASS |
| 178 | 0.6 | UNKNOWN threshold: r_ab 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 179 | 0.32 | derived: min r_ab over sstd21 selection seeds (B = 1 deep-21 level, see OPEN) | 0.320023 | PASS |
| 179 | 0.47 | derived: max r_ab over sstd21 selection seeds (B = 1 deep-21 level, see OPEN) | 0.472763 | PASS |
| 179 | three | derived: count of confirmation seeds (fresh seeds 4-6) — literal in spec; no repo key read | — | UNKNOWN |
| 179 | 12 | results/laminar_e2/t1_confirm_..._s4_T12_verdict.json (T12 protocol); T_s from confirm config — literal in spec; no repo key read | — | UNKNOWN |
| 179 | 0.35 | derived: min r_ab over fresh seeds 4-6 (T1 confirm) | 0.354121 | PASS |
| 179 | 0.47 | derived: max r_ab over fresh seeds 4-6 (T1 confirm) | 0.465659 | PASS |
| 180 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s | 8 | PASS |
| 181 | 0.83 | derived: min r_ab over reference seeds 1-3 (t8_summary ref) | 0.827433 | PASS |
| 181 | 0.86 | derived: max r_ab over reference seeds 1-3 (t8_summary ref) | 0.85683 | PASS |
| 181 | 0.58 | derived: min r_ab over kd 1.41 selection seeds | 0.581153 | PASS |
| 181 | 0.79 | derived: max r_ab over kd 1.41 selection seeds | 0.792801 | PASS |
| 182 | 0.32 | derived: min r_ab over sstd21 selection seeds | 0.320023 | PASS |
| 182 | 0.47 | derived: max r_ab over sstd21 selection seeds | 0.472763 | PASS |
| 183 | three | structural count (three kinds of run); no stored key — no source key | — | UNKNOWN |
| 184 | 1 | derived: seed range 1-3 (reference and ladder) — literal in spec; no repo key read | — | UNKNOWN |
| 184 | 3 | derived: seed range 1-3 (reference and ladder) — literal in spec; no repo key read | — | UNKNOWN |
| 184 | 1 | derived: seed range 1-3 (T1 search) — literal in spec; no repo key read | — | UNKNOWN |
| 184 | 3 | derived: seed range 1-3 (T1 search) — literal in spec; no repo key read | — | UNKNOWN |
| 185 | 4 | derived: fresh seed range 4-6 (T1 confirmation) — literal in spec; no repo key read | — | UNKNOWN |
| 185 | 6 | derived: fresh seed range 4-6 (T1 confirmation) — literal in spec; no repo key read | — | UNKNOWN |
| 190 | 93 | UNKNOWN: results/viz/paper_w7/band_scatter.json is absent (only the PNG is in repo) — no source key | — | UNKNOWN |
| 190 | 90 | UNKNOWN: distinct-simulation count has no JSON source in repo — no source key | — | UNKNOWN |
| 191 | 0.6 | UNKNOWN threshold: band part of the pass rule (0.6) not stored in repo — no source key | — | UNKNOWN |
| 192 | 1000 | results/laminar_e2/lfs_n1000_s1_T8.json modifiers.n | 1000 | PASS |
| 192 | 2000 | results/laminar_e2/lfs_n2000_s1_T8.json modifiers.n | 2000 | PASS |
| 192 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 192 | 1 | derived: seed range (seed 1) — literal in spec; no repo key read | — | UNKNOWN |
| 192 | 3 | derived: seed range (seed 3) — literal in spec; no repo key read | — | UNKNOWN |
| 193 | 1 | derived: seed 1 (weights runs) — literal in spec; no repo key read | — | UNKNOWN |
| 194 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 199 | 1000 | results/laminar_e2/lfs_n1000_s1_T8.json modifiers.n | 1000 | PASS |
| 199 | 2000 | results/laminar_e2/lfs_n2000_s1_T8.json modifiers.n | 2000 | PASS |
| 199 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 199 | 3562 | derived: total cells (E+PV+SOM, three units), N=1000 seed 1 | 3562 | PASS |
| 199 | 7125 | derived: total cells (E+PV+SOM, three units), N=2000 seed 1 | 7125 | PASS |
| 199 | 14251 | derived: total cells (E+PV+SOM, three units), N=4000 seed 1 (details N) | 1.425e+04 | PASS |
| 199 | three | derived: count of seeds per size (1, 2, 3) | 3 | PASS |
| 200 | 0.6 | UNKNOWN threshold: r_gm < 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 201 | 0.15 | derived: mean r_ab over seeds 1-3, N=1000 | 0.153214 | PASS |
| 201 | 0.63 | derived: mean r_ab over seeds 1-3, N=2000 | 0.634829 | PASS |
| 201 | 0.84 | derived: mean r_ab over seeds 1-3, N=4000 | 0.840938 | PASS |
| 201 | 0.48 | derived: mean r_gm over seeds 1-3, N=1000 | 0.481708 | PASS |
| 201 | 0.46 | derived: mean r_gm over seeds 1-3, N=2000 | 0.463706 | PASS |
| 201 | 0.31 | derived: mean r_gm over seeds 1-3, N=4000 | 0.314526 | PASS |
| 201 | three | derived: count of seeds per size — literal in spec; no repo key read | — | UNKNOWN |
| 202 | 2 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51-52 '2 of 3 seeds at n2000' (INFERRED in source) | 2 | PASS |
| 202 | 3 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51-52 '2 of 3 seeds' (INFERRED in source) | 3 | PASS |
| 202 | 2000 | results/laminar_e2 lfs_n2000 config modifiers.n | 2000 | PASS |
| 202 | 3 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51-52 '3 of 3 at n4000' (INFERRED in source) | 3 | PASS |
| 203 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 203 | 8 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=1000) — DOCN('docs/laminar_motif/FINDINGS_2026-11-10.md', r'seed-mean S peak (\d+), (\d+), (\d+) Hz', 1) | expr error: doc pattern not found: docs/laminar_motif/FINDINGS_2026-11-10.md seed-mean S peak (\d+), (\d+), (\d+) Hz | UNKNOWN |
| 203 | 31 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=2000) — DOCN('docs/laminar_motif/FINDINGS_2026-11-10.md', r'seed-mean S peak (\d+), (\d+), (\d+) Hz', 2) | expr error: doc pattern not found: docs/laminar_motif/FINDINGS_2026-11-10.md seed-mean S peak (\d+), (\d+), (\d+) Hz | UNKNOWN |
| 204 | 43 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=4000) — DOCN('docs/laminar_motif/FINDINGS_2026-11-10.md', r'seed-mean S peak (\d+), (\d+), (\d+) Hz', 3) | expr error: doc pattern not found: docs/laminar_motif/FINDINGS_2026-11-10.md seed-mean S peak (\d+), (\d+), (\d+) Hz | UNKNOWN |
| 204 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n (T1 used N=4000) | 4000 | PASS |
| 205 | 0.62 | derived: min seed-pair SSIM over N (results/viz/paper_w6/seed_diff.json pairs) | 0.615248 | PASS |
| 205 | 0.71 | derived: max seed-pair SSIM over N | 0.708964 | PASS |
| 205 | 0.87 | derived: min seed-pair r over N | 0.869787 | PASS |
| 205 | 0.93 | derived: max seed-pair r over N | 0.928564 | PASS |
| 205 | 0.04 | derived: min seed-vs-observed (key vs_proto) SSIM over N, assumes vs_proto = observed map | 0.040344 | PASS |
| 205 | 0.12 | derived: max seed-vs-observed SSIM over N | 0.117554 | PASS |
| 206 | 0.20 | derived: min seed-vs-observed r over N | 0.19766 | PASS |
| 206 | 0.43 | derived: max seed-vs-observed r over N | 0.425713 | PASS |
| 216 | 1000 | results/laminar_e2 lfs_n1000 config modifiers.n | 1000 | PASS |
| 216 | 3562 | derived: sum of E+PV+SOM over three units, config sizes (N=1000 seed 1) | 3562 | PASS |
| 216 | 1 | results/laminar_e2 verdict tag seed (N=1000 seed 1) | 1 | PASS |
| 216 | 0.293 | results/laminar_e2 verdict r_proto (N=1000 seed 1) | 0.293426 | PASS |
| 216 | -0.199 | results/laminar_e2 verdict r_ab (N=1000 seed 1) | -0.198963 | PASS |
| 216 | 0.506 | results/laminar_e2 verdict r_gm (N=1000 seed 1) | 0.505626 | PASS |
| 217 | 1000 | results/laminar_e2 lfs_n1000 config modifiers.n | 1000 | PASS |
| 217 | 3562 | derived: sum of E+PV+SOM over three units, config sizes (N=1000 seed 2) | 3562 | PASS |
| 217 | 2 | results/laminar_e2 verdict tag seed (N=1000 seed 2) | 2 | PASS |
| 217 | 0.342 | results/laminar_e2 verdict r_proto (N=1000 seed 2) | 0.342081 | PASS |
| 217 | 0.274 | results/laminar_e2 verdict r_ab (N=1000 seed 2) | 0.274157 | PASS |
| 217 | 0.450 | results/laminar_e2 verdict r_gm (N=1000 seed 2) | 0.449959 | PASS |
| 218 | 1000 | results/laminar_e2 lfs_n1000 config modifiers.n | 1000 | PASS |
| 218 | 3562 | derived: sum of E+PV+SOM over three units, config sizes (N=1000 seed 3) | 3562 | PASS |
| 218 | 3 | results/laminar_e2 verdict tag seed (N=1000 seed 3) | 3 | PASS |
| 218 | 0.367 | results/laminar_e2 verdict r_proto (N=1000 seed 3) | 0.366707 | PASS |
| 218 | 0.384 | results/laminar_e2 verdict r_ab (N=1000 seed 3) | 0.384447 | PASS |
| 218 | 0.490 | results/laminar_e2 verdict r_gm (N=1000 seed 3) | 0.489539 | PASS |
| 219 | 2000 | results/laminar_e2 lfs_n2000 config modifiers.n | 2000 | PASS |
| 219 | 7125 | derived: sum of E+PV+SOM over three units, config sizes (N=2000 seed 1) | 7125 | PASS |
| 219 | 1 | results/laminar_e2 verdict tag seed (N=2000 seed 1) | 1 | PASS |
| 219 | 0.434 | results/laminar_e2 verdict r_proto (N=2000 seed 1) | 0.434259 | PASS |
| 219 | 0.786 | results/laminar_e2 verdict r_ab (N=2000 seed 1) | 0.78614 | PASS |
| 219 | 0.501 | results/laminar_e2 verdict r_gm (N=2000 seed 1) | 0.500588 | PASS |
| 220 | 2000 | results/laminar_e2 lfs_n2000 config modifiers.n | 2000 | PASS |
| 220 | 7125 | derived: sum of E+PV+SOM over three units, config sizes (N=2000 seed 2) | 7125 | PASS |
| 220 | 2 | results/laminar_e2 verdict tag seed (N=2000 seed 2) | 2 | PASS |
| 220 | 0.316 | results/laminar_e2 verdict r_proto (N=2000 seed 2) | 0.31604 | PASS |
| 220 | 0.453 | results/laminar_e2 verdict r_ab (N=2000 seed 2) | 0.4527 | PASS |
| 220 | 0.420 | results/laminar_e2 verdict r_gm (N=2000 seed 2) | 0.420217 | PASS |
| 221 | 2000 | results/laminar_e2 lfs_n2000 config modifiers.n | 2000 | PASS |
| 221 | 7125 | derived: sum of E+PV+SOM over three units, config sizes (N=2000 seed 3) | 7125 | PASS |
| 221 | 3 | results/laminar_e2 verdict tag seed (N=2000 seed 3) | 3 | PASS |
| 221 | 0.410 | results/laminar_e2 verdict r_proto (N=2000 seed 3) | 0.409918 | PASS |
| 221 | 0.666 | results/laminar_e2 verdict r_ab (N=2000 seed 3) | 0.665647 | PASS |
| 221 | 0.470 | results/laminar_e2 verdict r_gm (N=2000 seed 3) | 0.470315 | PASS |
| 222 | 4000 | results/laminar_e2 lfs_n4000 config modifiers.n | 4000 | PASS |
| 222 | 14251 | derived: sum of E+PV+SOM over three units, config sizes (N=4000 seed 1) | 1.425e+04 | PASS |
| 222 | 1 | results/laminar_e2 verdict tag seed (N=4000 seed 1) | 1 | PASS |
| 222 | 0.376 | results/laminar_e2 verdict r_proto (N=4000 seed 1) | 0.376464 | PASS |
| 222 | 0.839 | results/laminar_e2 verdict r_ab (N=4000 seed 1) | 0.838551 | PASS |
| 222 | 0.400 | results/laminar_e2 verdict r_gm (N=4000 seed 1) | 0.399698 | PASS |
| 223 | 4000 | results/laminar_e2 lfs_n4000 config modifiers.n | 4000 | PASS |
| 223 | 14251 | derived: sum of E+PV+SOM over three units, config sizes (N=4000 seed 2) | 1.425e+04 | PASS |
| 223 | 2 | results/laminar_e2 verdict tag seed (N=4000 seed 2) | 2 | PASS |
| 223 | 0.211 | results/laminar_e2 verdict r_proto (N=4000 seed 2) | 0.21084 | PASS |
| 223 | 0.857 | results/laminar_e2 verdict r_ab (N=4000 seed 2) | 0.85683 | PASS |
| 223 | 0.137 | results/laminar_e2 verdict r_gm (N=4000 seed 2) | 0.137262 | PASS |
| 224 | 4000 | results/laminar_e2 lfs_n4000 config modifiers.n | 4000 | PASS |
| 224 | 14251 | derived: sum of E+PV+SOM over three units, config sizes (N=4000 seed 3) | 1.425e+04 | PASS |
| 224 | 3 | results/laminar_e2 verdict tag seed (N=4000 seed 3) | 3 | PASS |
| 224 | 0.396 | results/laminar_e2 verdict r_proto (N=4000 seed 3) | 0.395946 | PASS |
| 224 | 0.827 | results/laminar_e2 verdict r_ab (N=4000 seed 3) | 0.827433 | PASS |
| 224 | 0.407 | results/laminar_e2 verdict r_gm (N=4000 seed 3) | 0.406619 | PASS |
| 227 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s (T8 protocol) | 8 | PASS |
| 227 | 2 | results/laminar_e2/lfs_n4000_s2_T8_verdict.json discard_s | 2 | PASS |
| 227 | 0.6 | UNKNOWN threshold: r_gm < 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 232 | one | structural count (one parameter at a time); no stored key — no source key | — | UNKNOWN |
| 232 | seven | derived: levels of the kd axis in t1_kd_n4000_selection.json | 7 | PASS |
| 232 | 1 | derived: T1 search seeds 1-3 (lowest) — literal in spec; no repo key read | — | UNKNOWN |
| 232 | 3 | derived: T1 search seeds 1-3 (highest) — literal in spec; no repo key read | — | UNKNOWN |
| 235 | -0.36 | derived: mean over seeds 1-3 of verdict r_gm, kd level 0p25 | -0.363429 | PASS |
| 235 | 0.46 | derived: mean over seeds 1-3 of verdict r_gm, kd level 2 | 0.455147 | PASS |
| 235 | 0.92 | derived: mean over seeds 1-3 of verdict r_ab, kd level 0p25 | 0.922278 | PASS |
| 235 | -0.08 | derived: mean over seeds 1-3 of verdict r_ab, kd level 2 | -0.0794592 | PASS |
| 235 | 0.93 | derived: max over kd levels of the seed-mean r_ab | 0.930627 | PASS |
| 235 | 0.35 | derived: kd level at the max seed-mean r_ab | 0.35 | PASS |
| 236 | 0.6 | UNKNOWN threshold: 'both above 0.6' criterion not stored in repo — no source key | — | UNKNOWN |
| 236 | 0.25 | derived: lowest kd level | 0.25 | PASS |
| 236 | 2 | derived: highest kd level | 2 | PASS |
| 236 | 50 | docs/laminar_motif/SEAL_T8.md line 26 (50-150 Hz) | 50 | PASS |
| 236 | 150 | docs/laminar_motif/SEAL_T8.md line 26 (50-150 Hz) | 150 | PASS |
| 236 | 220 | derived: seed mean of unit power S gm (1e12), kd 0p25, t1_kd_n4000_unit_power.json | 219.698 | PASS |
| 236 | 395 | derived: seed mean of unit power S gm (1e12), kd 2 | 395.087 | PASS |
| 237 | 116 | derived: seed mean of unit power D gm (1e12), kd 0p25 | 115.686 | PASS |
| 237 | 32 | derived: seed mean of unit power D gm (1e12), kd 2 | 32.2474 | PASS |
| 237 | 67 | derived: min over kd levels of seed-mean M gm (1e12) | 67.2574 | PASS |
| 237 | 88 | derived: max over kd levels of seed-mean M gm (1e12) | 88.0834 | PASS |
| 238 | 0.40 | derived: seed-mean M/S gm ratio, kd 0p25 | 0.40093 | PASS |
| 238 | 0.17 | derived: seed-mean M/S gm ratio, kd 2 | 0.172817 | PASS |
| 238 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 239 | 5.3 | derived: lowest sst level (t1_sst_n4000_selection.json) | 5.3 | PASS |
| 239 | 42 | derived: highest sst level | 42 | PASS |
| 239 | 0.6 | UNKNOWN threshold: r_gm 0.6 criterion not stored in repo — no source key | — | UNKNOWN |
| 240 | 0.57 | derived: max verdict r_gm over all sst-axis seeds | 0.568592 | PASS |
| 240 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 240 | 7.5 | derived: lowest sstd level (t1_sstd_n4000_selection.json) | 7.5 | PASS |
| 240 | 60 | derived: highest sstd level | 60 | PASS |
| 240 | 21 | results/laminar_e2/t1_sstd_n4000_selection.json winner | 21 | PASS |
| 241 | 0.48 | derived: min verdict r_gm over sstd21 seeds (deep-21 level) | 0.47685 | PASS |
| 241 | 0.50 | derived: max verdict r_gm over sstd21 seeds (deep-21 level) | 0.50365 | PASS |
| 241 | 0.32 | derived: min verdict r_ab over sstd21 seeds (deep-21 level) | 0.320023 | PASS |
| 241 | 0.47 | derived: max verdict r_ab over sstd21 seeds (deep-21 level) | 0.472763 | PASS |
| 241 | 63 | derived: level-seed scores over the three selection files | 63 | PASS |
| 241 | 21 | derived: levels over the three selection files | 21 | PASS |
| 241 | 3 | derived: seeds per level | 3 | PASS |
| 241 | 57 | derived: distinct runs (signature of seed r_proto and rates) across the three selection files | 57 | PASS |
| 241 | 54 | derived: distinct runs minus the reference runs | 54 | PASS |
| 241 | 3 | derived: reference runs (t1_kd1, B = 1) — literal in spec; no repo key read | — | UNKNOWN |
| 241 | 1 | derived: reference level B = 1 (kd level list) | 1 | PASS |
| 241 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 241 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 241 | one | structural count (configuration count); no stored key — no source key | — | UNKNOWN |
| 241 | 54 | derived: distinct new runs | 54 | PASS |
| 241 | three | derived: axes in which the B 1.41 / 15 ms run signature appears | 3 | PASS |
| 241 | 3 | derived: runs of the B 1.41 / 15 ms configuration | 3 | PASS |
| 241 | three | derived: scored times (one per axis) | 3 | PASS |
| 242 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 242 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 242 | 21 | results/laminar_e2/t1_sstd21_n4000_s1_T8.json tau_sst_e_ms.D | 21 | PASS |
| 243 | 4 | derived: fresh seeds 4-6 (lowest) — literal in spec; no repo key read | — | UNKNOWN |
| 243 | 6 | derived: fresh seeds 4-6 (highest) — literal in spec; no repo key read | — | UNKNOWN |
| 243 | 12 | results/laminar_e2/t1_confirm_kd1p41_sst15_sstd21_n4000_s4_T12.json T_s | 12 | PASS |
| 243 | 0.377 | results/laminar_e2 t1_confirm s4 T12 verdict r_proto | 0.376769 | PASS |
| 243 | 0.365 | results/laminar_e2 t1_confirm s5 T12 verdict r_proto | 0.365178 | PASS |
| 243 | 0.377 | results/laminar_e2 t1_confirm s6 T12 verdict r_proto | 0.377228 | PASS |
| 244 | 95 | key name 'smooth_p95' (95th percentile of the smooth null) — literal in spec; no repo key read | — | UNKNOWN |
| 244 | 0.380 | results/laminar_e2 t1_confirm s4 T12 verdict smooth_p95 | 0.380144 | PASS |
| 244 | 0.47 | results/laminar_e2 t1_confirm s4 T12 verdict r_ab | 0.465659 | PASS |
| 244 | 0.35 | results/laminar_e2 t1_confirm s5 T12 verdict r_ab | 0.354121 | PASS |
| 244 | 0.37 | results/laminar_e2 t1_confirm s6 T12 verdict r_ab — ambiguous: both keys match | 0.370122 | UNKNOWN |
| 244 | 0.46 | results/laminar_e2 t1_confirm s4 T12 verdict r_gm | 0.463796 | PASS |
| 244 | 0.48 | results/laminar_e2 t1_confirm s5 T12 verdict r_gm | 0.479955 | PASS |
| 244 | 0.50 | results/laminar_e2 t1_confirm s6 T12 verdict r_gm | 0.497888 | PASS |
| 245 | 2 | key name 'crossing_2se' (2 SE) — literal in spec; no repo key read | — | UNKNOWN |
| 245 | 6 | results/laminar_e2 t1_confirm verdicts: seeds with crossing_2se true | 6 | PASS |
| 246 | 0.83 | derived: min r_ab over reference seeds (t8_summary runs.ref) | 0.827433 | PASS |
| 246 | 0.86 | derived: max r_ab over reference seeds (t8_summary runs.ref) | 0.85683 | PASS |
| 246 | 1 | derived: lowest reference seed | 1 | PASS |
| 246 | 3 | derived: highest reference seed | 3 | PASS |
| 247 | 21 | results/laminar_e2/t1_sstd21_n4000_s1_T8.json tau_sst_e_ms.D | 21 | PASS |
| 248 | 0.32 | derived: min verdict r_ab over sstd21 selection seeds | 0.320023 | PASS |
| 248 | 0.47 | derived: max verdict r_ab over sstd21 selection seeds | 0.472763 | PASS |
| 248 | 0.35 | derived: min r_ab over fresh seeds 4-6 | 0.354121 | PASS |
| 248 | 0.47 | derived: max r_ab over fresh seeds 4-6 | 0.465659 | PASS |
| 258 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 258 | 0.361 | results/laminar_e2/t1_kd_n4000_selection.json levels[1p41].r_proto_mean | 0.360554 | PASS |
| 258 | 0.58 | derived: min verdict r_ab over kd 1.41 seeds 1-3 | 0.581153 | PASS |
| 258 | 0.79 | derived: max verdict r_ab over kd 1.41 seeds 1-3 | 0.792801 | PASS |
| 258 | 0.42 | derived: min verdict r_gm over kd 1.41 seeds 1-3 | 0.423337 | PASS |
| 258 | 0.45 | derived: max verdict r_gm over kd 1.41 seeds 1-3 | 0.450073 | PASS |
| 258 | 0 | results/laminar_e2/t1_kd_n4000_selection.json sum of n_pass over levels | 0 | PASS |
| 258 | 21 | derived: kd-axis scores (7 levels x 3 seeds) | 21 | PASS |
| 259 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 259 | 0.361 | results/laminar_e2/t1_sst_n4000_selection.json levels[15].r_proto_mean (same runs as kd 1.41) | 0.360554 | PASS |
| 259 | 0.58 | derived: min verdict r_ab over kd 1.41 seeds (same runs as sst 15) | 0.581153 | PASS |
| 259 | 0.79 | derived: max verdict r_ab over kd 1.41 seeds (same runs as sst 15) | 0.792801 | PASS |
| 259 | 0.42 | derived: min verdict r_gm over kd 1.41 seeds (same runs as sst 15) | 0.423337 | PASS |
| 259 | 0.45 | derived: max verdict r_gm over kd 1.41 seeds (same runs as sst 15) | 0.450073 | PASS |
| 259 | 0 | results/laminar_e2/t1_sst_n4000_selection.json sum of n_pass over levels | 0 | PASS |
| 259 | 21 | derived: sst-axis scores (7 levels x 3 seeds) | 21 | PASS |
| 260 | 21 | results/laminar_e2/t1_sstd_n4000_selection.json winner | 21 | PASS |
| 260 | 0.372 | results/laminar_e2/t1_sstd_n4000_selection.json levels[21].r_proto_mean | 0.371563 | PASS |
| 260 | 0.32 | derived: min verdict r_ab over sstd21 seeds | 0.320023 | PASS |
| 260 | 0.47 | derived: max verdict r_ab over sstd21 seeds | 0.472763 | PASS |
| 260 | 0.48 | derived: min verdict r_gm over sstd21 seeds | 0.47685 | PASS |
| 260 | 0.50 | derived: max verdict r_gm over sstd21 seeds | 0.50365 | PASS |
| 260 | 0 | results/laminar_e2/t1_sstd_n4000_selection.json sum of n_pass over levels | 0 | PASS |
| 260 | 21 | derived: sstd-axis scores (7 levels x 3 seeds) | 21 | PASS |
| 263 | 4000 | results/laminar_e2/lfs_n4000_s2_T8.json modifiers.n | 4000 | PASS |
| 263 | 1 | derived: T1 seeds 1-3 (lowest) — literal in spec; no repo key read | — | UNKNOWN |
| 263 | 3 | derived: T1 seeds 1-3 (highest) — literal in spec; no repo key read | — | UNKNOWN |
| 263 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s | 8 | PASS |
| 263 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 265 | three | derived: seeds per T1 range (kd 1.41 seeds) | 3 | PASS |
| 269 | one | structural count (one weight across units); no stored key — no source key | — | UNKNOWN |
| 269 | one | structural count (one to four rules); no stored key — no source key | — | UNKNOWN |
| 269 | four | derived: distinct within-unit rule classes in the e2x run tags | 4 | PASS |
| 270 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 270 | 1 | derived: seed 1 (weights runs) — literal in spec; no repo key read | — | UNKNOWN |
| 270 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s | 8 | PASS |
| 272 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 272 | 0.64 | results/laminar_e2 e2x weeM1p68 verdict r_gm | 0.643841 | PASS |
| 273 | 10 | docs/laminar_motif/SEAL_T1.md line 33 (10-30 Hz) | 10 | PASS |
| 273 | 30 | docs/laminar_motif/SEAL_T1.md line 33 (10-30 Hz) | 30 | PASS |
| 273 | 12.9 | structural ratio (M/D 10-30 Hz power at the weight setting); no stored key — no source key | — | UNKNOWN |
| 274 | 2 | 2 s smoke run for the weights (M E->E 2.0); no receipt for it in repo — no source key | — | UNKNOWN |
| 275 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_ab — ambiguous: both keys match | 0.921341 | UNKNOWN |
| 275 | 1.5 | run tag 'wpeM1p5' (decoded) | 1.5 | PASS |
| 275 | 0.53 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_gm — ambiguous: both keys match | 0.530049 | UNKNOWN |
| 275 | 0.50 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_gm | 0.501192 | PASS |
| 275 | 50 | docs/laminar_motif/SEAL_T8.md line 26 (50-150 Hz) | 50 | PASS |
| 275 | 150 | docs/laminar_motif/SEAL_T8.md line 26 (50-150 Hz) | 150 | PASS |
| 275 | 0.25 | structural M/S 50-150 Hz ratio; no stored key — no source key | — | UNKNOWN |
| 275 | 1.25 | run tag 'wpeM1p25' (decoded) | 1.25 | PASS |
| 275 | 0.78 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_ab | 0.779924 | PASS |
| 276 | 0.54 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_gm | 0.541552 | PASS |
| 276 | 0.45 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_proto | 0.445538 | PASS |
| 276 | 1.5 | run tag 'wpeM1p5' (decoded) | 1.5 | PASS |
| 276 | 1.5 | run tag 'wepM1p5' (decoded) | 1.5 | PASS |
| 277 | 0.25 | M E-rate 0.25 Hz: not in any e2x verdict; no config for e2x runs in repo — no source key | — | UNKNOWN |
| 288 | 1.41 | results/laminar_e2 t1_kd1p41 seed 1 row ('none') | 1.41 | PASS |
| 288 | 1 | derived: seed 1 — literal in spec; no repo key read | — | UNKNOWN |
| 288 | 0.36 | results/laminar_e2/t1_kd1p41_n4000_s1_T8_verdict.json r_proto | 0.362019 | PASS |
| 288 | 0.75 | results/laminar_e2/t1_kd1p41_n4000_s1_T8_verdict.json r_ab | 0.750249 | PASS |
| 288 | 0.42 | results/laminar_e2/t1_kd1p41_n4000_s1_T8_verdict.json r_gm | 0.423337 | PASS |
| 289 | 1.2 | run tag 'weeM1p2' (decoded) | 1.2 | PASS |
| 289 | 0.30 | results/laminar_e2 e2x weeM1p2 verdict r_proto | 0.301399 | PASS |
| 289 | 0.54 | results/laminar_e2 e2x weeM1p2 verdict r_ab | 0.543532 | PASS |
| 289 | 0.38 | results/laminar_e2 e2x weeM1p2 verdict r_gm | 0.379758 | PASS |
| 290 | 1.41 | run tag 'weeM1p41' (decoded) | 1.41 | PASS |
| 290 | 0.27 | results/laminar_e2 e2x weeM1p41 verdict r_proto | 0.273137 | PASS |
| 290 | -0.46 | results/laminar_e2 e2x weeM1p41 verdict r_ab | -0.464482 | PASS |
| 290 | 0.54 | results/laminar_e2 e2x weeM1p41 verdict r_gm | 0.535893 | PASS |
| 291 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 291 | 0.42 | results/laminar_e2 e2x weeM1p68 verdict r_proto | 0.4201 | PASS |
| 291 | 0.29 | results/laminar_e2 e2x weeM1p68 verdict r_ab | 0.286239 | PASS |
| 291 | 0.64 | results/laminar_e2 e2x weeM1p68 verdict r_gm | 0.643841 | PASS |
| 292 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 292 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 292 | 0.49 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_proto | 0.485545 | PASS |
| 292 | 0.57 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_ab — ambiguous: both keys match | 0.568003 | UNKNOWN |
| 292 | 0.53 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_gm — ambiguous: both keys match | 0.530049 | UNKNOWN |
| 293 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 293 | 0.5 | run tag 'wesS0p5' (decoded; wesM0p5 is also present) | 0.5 | PASS |
| 293 | 0.54 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5 verdict r_proto | 0.543225 | PASS |
| 293 | 0.55 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5 verdict r_ab | 0.553175 | PASS |
| 293 | 0.64 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5 verdict r_gm | 0.643232 | PASS |
| 294 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 294 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 294 | 1.5 | run tag 'wesD1p5' (decoded) | 1.5 | PASS |
| 294 | 0.42 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesD1p5 verdict r_proto | 0.415628 | PASS |
| 294 | 0.26 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesD1p5 verdict r_ab | 0.262025 | PASS |
| 294 | 0.63 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesD1p5 verdict r_gm — ambiguous: both keys match | 0.625911 | UNKNOWN |
| 295 | 1.41 | run tag 'weeM1p41' (decoded) | 1.41 | PASS |
| 295 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 295 | 1.5 | run tag 'wesD1p5' (decoded) | 1.5 | PASS |
| 295 | 0.40 | results/laminar_e2 e2x weeM1p41_wesS0p5_wesD1p5 verdict r_proto | 0.402739 | PASS |
| 295 | 0.59 | results/laminar_e2 e2x weeM1p41_wesS0p5_wesD1p5 verdict r_ab — ambiguous: both keys match | 0.590406 | UNKNOWN |
| 295 | 0.42 | results/laminar_e2 e2x weeM1p41_wesS0p5_wesD1p5 verdict r_gm | 0.418663 | PASS |
| 296 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 296 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 296 | 1.25 | run tag 'wpeM1p25' (decoded) | 1.25 | PASS |
| 296 | 0.45 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_proto | 0.445538 | PASS |
| 296 | 0.78 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_ab | 0.779924 | PASS |
| 296 | 0.54 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p25 verdict r_gm | 0.541552 | PASS |
| 297 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 297 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 297 | 1.5 | run tag 'wpeM1p5' (decoded) | 1.5 | PASS |
| 297 | 0.45 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_proto | 0.454649 | PASS |
| 297 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_ab — ambiguous: both keys match | 0.921341 | UNKNOWN |
| 297 | 0.50 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_gm | 0.501192 | PASS |
| 298 | 0.5 | run tag 'wesM0p5' (decoded) | 0.5 | PASS |
| 298 | 0.45 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5_wpeM1p5 verdict r_proto | 0.450987 | PASS |
| 298 | 0.89 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5_wpeM1p5 verdict r_ab | 0.890395 | PASS |
| 298 | 0.51 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesM0p5_wpeM1p5 verdict r_gm | 0.505167 | PASS |
| 299 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 299 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 299 | 1.5 | run tag 'wpeM1p5' (decoded) | 1.5 | PASS |
| 299 | 1.5 | run tag 'wepM1p5' (decoded) | 1.5 | PASS |
| 299 | 0.44 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5_wepM1p5 verdict r_proto | 0.437771 | PASS |
| 299 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5_wepM1p5 verdict r_ab — ambiguous: both keys match | 0.919909 | UNKNOWN |
| 299 | 0.47 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5_wepM1p5 verdict r_gm | 0.468213 | PASS |
| 300 | 2 | run tag 'weeM2' (decoded) | 2 | PASS |
| 300 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 300 | 1.5 | run tag 'wpeM1p5' (decoded) | 1.5 | PASS |
| 300 | 0.42 | results/laminar_e2 e2x weeM2_wesS0p5_wpeM1p5 verdict r_proto | 0.418118 | PASS |
| 300 | 0.89 | results/laminar_e2 e2x weeM2_wesS0p5_wpeM1p5 verdict r_ab | 0.886212 | PASS |
| 300 | 0.48 | results/laminar_e2 e2x weeM2_wesS0p5_wpeM1p5 verdict r_gm | 0.48005 | PASS |
| 303 | 1 | derived: seed 1 (weights runs) — literal in spec; no repo key read | — | UNKNOWN |
| 303 | 8 | results/laminar_e2/lfs_n4000_s2_T8.json T_s | 8 | PASS |
| 303 | 1.41 | results/laminar_e2/t1_kd_n4000_selection.json winner | 1.41 | PASS |
| 303 | 15 | results/laminar_e2/lfs_n4000_s2_T8.json tau_sst_e_ms.S | 15 | PASS |
| 312 | 1.68 | run tag 'weeM1p68' (decoded) | 1.68 | PASS |
| 313 | 0.5 | run tag 'wesS0p5' (decoded) | 0.5 | PASS |
| 314 | 1.25 | run tag 'wpeM1p25' (decoded) | 1.25 | PASS |

## OPEN

Gaps (tokens not counted as rows; the rule for N is in the header): 24

| line | token | reason |
|---|---|---|
| 34 | 1 | axis index label ('axis-1'), identifier not a value |
| 37 | 1 | axis index label ('axis-1'), identifier not a value |
| 106 | 1 | axis index label ('axis 1'), identifier not a value |
| 115 | 2 | exponent in K_{zu}^2 (formula), not a result |
| 121 | one | pronoun ('a misplaced one'), not a count |
| 126 | 2 | exponent in formula exp(-z^2/sigma^2), not a result |
| 126 | 2 | exponent in formula exp(-z^2/sigma^2), not a result |
| 159 | 0.5 | figure colour-scale limit (layout), not a result |
| 159 | 1 | figure colour-scale limit (layout), not a result |
| 161 | 1 | axis index label ('axis-1'), identifier not a value |
| 169 | 1 | axis index label ('T1 axis 1'), identifier not a value |
| 181 | 1 | axis index label ('axis-1'), identifier not a value |
| 189 | 4.6 | figure width in \includegraphics (layout), not a result |
| 207 | 2 | section reference (§2) in a comment, not a result |
| 237 | 10 | unit base in 10^{12} (units label), not a result |
| 237 | 12 | unit exponent in 10^{12} (units label), not a result |
| 249 | 2 | section reference (S2b) in a comment, not a result |
| 249 | 2 | section reference (2c) in a comment, not a result |
| 249 | 25 | locator 'SEAL_T1.md line 25' (file line number), not a result |
| 263 | 1 | table row label (Rows 1 and 2), not a result |
| 263 | 2 | table row label (Rows 1 and 2), not a result |
| 265 | 2 | section reference (S2b--2c) in a table note, not a result |
| 279 | 2 | section reference (S2d) in a comment, not a result |
| 310 | 0.4 | vertical space \[0.4em] (layout), not a result |

UNKNOWN rows: 91 (each is in the table with its reason).

| line | value as written | what is missing |
|---|---|---|
| 40 | two | structural count (two curves: SOM and CB); no stored key |
| 47 | one | structural count (one isolated module); no stored module-count key |
| 55 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1/e1_result.json conditions.c4.n_draws |
| 56 | one | structural count (one module); no stored module-count key |
| 62 | one | docs/laminar_motif/E1B_SEAL.md line 97-98 ('the smoke run'); count structural |
| 63 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1b/e1b_result.json arm_A.c4.n_draws |
| 66 | 1 | derived: numerator of 1/(n_draws+1), results/laminar_e1b/e1b_result.json arm_B.c4.n_draws |
| 83 | 1 | derived: numerator of 1/(n_draws+1) |
| 90 | 1 | derived: numerator of 1/(n_draws+1) |
| 95 | 1 | derived: lowest seed of the N=4000 reference runs (mid_gamma.json runs) |
| 95 | 3 | derived: highest seed of the N=4000 reference runs (mid_gamma.json runs) |
| 98 | 1 | derived: lowest seed of the N=4000 reference runs |
| 98 | 3 | derived: highest seed of the N=4000 reference runs |
| 98 | two | structural count (two band profiles); no stored key |
| 102 | -0.6 | paper/jomission_lansa/data/mid_gamma.json key 'S [-0.6,-0.3]' (band limit) |
| 102 | -0.3 | paper/jomission_lansa/data/mid_gamma.json key 'S [-0.6,-0.3]' (band limit) |
| 104 | 1 | derived: lowest reference seed |
| 104 | 3 | derived: highest reference seed |
| 107 | two | structural count (two band profiles); no stored key |
| 107 | 0.6 | UNKNOWN threshold: no 0.6 criterion stored in docs/laminar_motif seals or JSON |
| 108 | two | structural count (two nulls); no stored key |
| 112 | three | structural count (three accounts); no stored key |
| 115 | 10 | no stored tolerance key for identity check (grep for 1e-9 in results and data found none) |
| 115 | -9 | no stored tolerance key for identity check |
| 119 | 101 | derived: number of integer frequencies in 50-150 Hz |
| 120 | two | structural count (two observations); no stored key |
| 121 | 43 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=4000) |
| 124 | 10 | no stored scale key for 'up to 10^4' M spectrum scaling |
| 124 | 4 | structural scale exponent ('up to 10^4'); no stored scale key in repo |
| 126 | 0 | UNKNOWN: source depth 0 of the probe (design parameter), no stored key |
| 130 | 0.6 | UNKNOWN threshold: r_gm >= 0.6 criterion not stored in repo |
| 140 | 0.6 | UNKNOWN threshold: r_gm >= 0.6 criterion not stored in repo |
| 140 | 0.6 | UNKNOWN threshold: r_ab >= 0.6 criterion not stored in repo |
| 157 | 1 | results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8_verdict.json seed (tag s1) |
| 160 | two | structural count (two units' E cell counts); no stored key |
| 170 | 1 | derived: seed of the scored figure run (tag s1) |
| 177 | 0.6 | UNKNOWN threshold: both band correlations 0.6 criterion not stored in repo |
| 177 | 1 | derived: seed 1 (selection seed) |
| 178 | 0.6 | UNKNOWN threshold: r_ab 0.6 criterion not stored in repo |
| 179 | three | derived: count of confirmation seeds (fresh seeds 4-6) |
| 179 | 12 | results/laminar_e2/t1_confirm_..._s4_T12_verdict.json (T12 protocol); T_s from confirm config |
| 183 | three | structural count (three kinds of run); no stored key |
| 184 | 1 | derived: seed range 1-3 (reference and ladder) |
| 184 | 3 | derived: seed range 1-3 (reference and ladder) |
| 184 | 1 | derived: seed range 1-3 (T1 search) |
| 184 | 3 | derived: seed range 1-3 (T1 search) |
| 185 | 4 | derived: fresh seed range 4-6 (T1 confirmation) |
| 185 | 6 | derived: fresh seed range 4-6 (T1 confirmation) |
| 190 | 93 | UNKNOWN: results/viz/paper_w7/band_scatter.json is absent (only the PNG is in repo) |
| 190 | 90 | UNKNOWN: distinct-simulation count has no JSON source in repo |
| 191 | 0.6 | UNKNOWN threshold: band part of the pass rule (0.6) not stored in repo |
| 192 | 1 | derived: seed range (seed 1) |
| 192 | 3 | derived: seed range (seed 3) |
| 193 | 1 | derived: seed 1 (weights runs) |
| 200 | 0.6 | UNKNOWN threshold: r_gm < 0.6 criterion not stored in repo |
| 201 | three | derived: count of seeds per size |
| 203 | 8 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=1000) |
| 203 | 31 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=2000) |
| 204 | 43 | docs/laminar_motif/FINDINGS_2026-11-10.md line 51 'seed-mean S peak 8, 31, 43 Hz' (N=4000) |
| 227 | 0.6 | UNKNOWN threshold: r_gm < 0.6 criterion not stored in repo |
| 232 | one | structural count (one parameter at a time); no stored key |
| 232 | 1 | derived: T1 search seeds 1-3 (lowest) |
| 232 | 3 | derived: T1 search seeds 1-3 (highest) |
| 236 | 0.6 | UNKNOWN threshold: 'both above 0.6' criterion not stored in repo |
| 239 | 0.6 | UNKNOWN threshold: r_gm 0.6 criterion not stored in repo |
| 241 | 3 | derived: reference runs (t1_kd1, B = 1) |
| 241 | one | structural count (configuration count); no stored key |
| 243 | 4 | derived: fresh seeds 4-6 (lowest) |
| 243 | 6 | derived: fresh seeds 4-6 (highest) |
| 244 | 95 | key name 'smooth_p95' (95th percentile of the smooth null) |
| 244 | 0.37 | results/laminar_e2 t1_confirm s6 T12 verdict r_ab |
| 245 | 2 | key name 'crossing_2se' (2 SE) |
| 263 | 1 | derived: T1 seeds 1-3 (lowest) |
| 263 | 3 | derived: T1 seeds 1-3 (highest) |
| 269 | one | structural count (one weight across units); no stored key |
| 269 | one | structural count (one to four rules); no stored key |
| 270 | 1 | derived: seed 1 (weights runs) |
| 273 | 12.9 | structural ratio (M/D 10-30 Hz power at the weight setting); no stored key |
| 274 | 2 | 2 s smoke run for the weights (M E->E 2.0); no receipt for it in repo |
| 275 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_ab |
| 275 | 0.53 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_gm |
| 275 | 0.25 | structural M/S 50-150 Hz ratio; no stored key |
| 277 | 0.25 | M E-rate 0.25 Hz: not in any e2x verdict; no config for e2x runs in repo |
| 288 | 1 | derived: seed 1 |
| 292 | 0.57 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_ab |
| 292 | 0.53 | results/laminar_e2 e2x weeM1p68_wesS0p5 verdict r_gm |
| 294 | 0.63 | results/laminar_e2 e2x weeM1p68_wesS0p5_wesD1p5 verdict r_gm |
| 295 | 0.59 | results/laminar_e2 e2x weeM1p41_wesS0p5_wesD1p5 verdict r_ab |
| 297 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5 verdict r_ab |
| 299 | 0.92 | results/laminar_e2 e2x weeM1p68_wesS0p5_wpeM1p5_wepM1p5 verdict r_ab |
| 303 | 1 | derived: seed 1 (weights runs) |

## EVIDENCE

Counts: N = 721 tokens; rows M = 697 (PASS 606, DEFECT 0, UNKNOWN 91); gaps = 24; N = M + gaps holds.
Checked 697 of 697 rows (every row carries a verdict).
PASS by source kind: direct 308, derived 217, doc 46, other 35.

DEFECT rows (0):

Controls:
- results.tex:102 0.23 -> PASS (source paper/jomission_lansa/data/mid_gamma.json runs[reference 3] 'mid [-0.2,0]' (min), value 0.230683)
- results.tex:102 0.26 -> PASS (source paper/jomission_lansa/data/mid_gamma.json runs[reference 3] 'mid [-0.2,0]' (max), value 0.264003)
- results.tex:102 0.85 -> PASS (source paper/jomission_lansa/data/mid_gamma.json observed 'mid [-0.2,0]', value 0.848049)
- reference alone (mid_gamma.json runs: sw_n4000_dens_k1_kd1_sst15_s1_T8, lfs_n4000_s2_T8, lfs_n4000_s3_T8): mid [-0.2,0] = 0.25787, 0.264003, 0.230683
- LANSA orientation check: computed observed gamma (50-150 Hz) at mid [-0.2,0] = 0.848049 vs observed 0.848; at S [-0.6,-0.3] = 0.798755 vs observed 0.799.
- LANSA gamma depth argmax = -0.2; PV median argmax = -0.1; PV normalized at +0.30 = 0.283353.
- E1 slope t-interval check (n=3, df=2): [-7.13907, -5.39427] vs text [-7.14, -5.39].
- Distinct T1 runs by signature: 57 (text: 57); runs in the B 1.41 / 15 ms configuration appear in 3 selection axes.
- Tokens checked against spec in order: 318 lines; alignment errors: 0.

