# `H_CL1_T3` Stage 2A Evidence Packet: `2 × 2` (`Factor A: FF Routing` × `Factor C: Layer-S SST Shunting`) (2026-12-07)

**Outcome:** **`STAGE2A_NO_SHIELDING_INTERACTION_NULL`**  
**Pre-Execution Seal & Provenance:** Sealed before `wave` execution at [SEAL_CL1_T3_STAGE2A_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_CL1_T3_STAGE2A_2026-12-07.md) (`jomission@dev@497221cf`, `i_som_s_pA = 700.0 pA`), canonical JaxFNE code SHA `3153d973b49503f512409839d6431c306ce12f90` across all `32` runs (`jaxfne` `dev` HEAD `755e999e` for `C0` & `C1 s1..s4`, `9cbfd8fc7b1ffa095b43bfc640b2c5bba9bf7b4f` for `C1 s5..s8` with zero emitter code diff). Reuses `16` sealed Stage 1 `C0` runs + `16` new `8.0 s` `C1` runs (`32` total).  
**Driver & Receipt:** [lansa_cl1_t3_stage2a_run.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage2a_run.py), [stage2a_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage2a/stage2a_summary.json) (`gates.all_ok = true`).  
**Visualization Contract (`V0`–`V3`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/jaxfne_network_hspice.png)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/raster_initial_1000ms.png)  
- `V2`: [raster_final.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/raster_final.png)  
- `V3`: [atlas/index.html](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/atlas/index.html) (`fig1`: [fig1_stage2a_shunting_interaction.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/fig1_stage2a_shunting_interaction.png), `fig2`: [fig2_stage2a_sst_conductance_and_lfp.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/fig2_stage2a_sst_conductance_and_lfp.png))

---

## 1. Primary `2 × 2` Interaction Contrasts (`n = 8` Paired Seeds `s1..s8`, `8.0 s`)

| Primary Contrast (`m = 2`, Holm `alpha = 0.05`) | Paired Diff `Mean ± SD` | `95% t-CI` (`df = 7`) | `p_perm_exact` | `p_holm` | Disposition |
|---|---|---|---|---|---|
| **`I_log_G_FF`** (`log(A1_C1/A1_C0) - log(A0_C1/A0_C0)`) | `-0.03806 ± 0.35082` | `[-0.33136, 0.25523]` | `0.7734375` | **`1.0000`** | **NULL** |
| **`I_DAI_MS`** (`(A1_C1-A1_C0) - (A0_C1-A0_C0)`) | `+0.07615 ± 0.43006` | `[-0.28339, 0.43569]` | `0.6328125` | **`1.0000`** | **NULL** |

**Per-`nS` Shunting Sensitivity Control:** `A0` `d log|G_{M->S}| / d g_SST = +0.00518 ± 0.01577 nS^-1` (`p_perm_exact = 0.375`), `A1` `+0.00420 ± 0.03207 nS^-1` (`p_perm_exact = 0.7109`), paired difference `A1 - A0 = -0.00099 ± 0.04116 nS^-1` (`p_perm_exact = 0.96875`).

---

## 2. Cell Means, Manipulation Check & Reverse-Transfer Disambiguation

| Readout (`50–100 Hz` / Layer `S`) | `A0_B0_C0` | `A1_B0_C0` | `A0_B0_C1` (`+700 pA`) | `A1_B0_C1` (`+700 pA`) |
|---|---|---|---|---|
| **`\|G_{M->S}\|_gm`** (Hz/pA) | `0.06117` | `0.30481` | `0.06483` (`106.0%`) | `0.30949` (`101.5%`) |
| **`\|G_{S->M}\|_gm`** (Hz/pA, **Reverse**) | `0.07915` | `0.10824` | `0.08900` | `0.10704` |
| **`DAI_G_gm`** | `-0.2386` | `+0.7537` | `-0.2930` | `+0.7755` |
| **Closed-loop `\|T_{M->S}\|_gm`** (Hz/Hz) | `0.8392` | `3.4390` | `2.2621` | `4.1099` |
| **`S_SOM` Firing Rate** (Hz) | `14.301` | `21.605` | `24.828` (`+73.6%`) | `27.562` (`+27.6%`) |
| **`S_E` `g_SST_dend`** (nS, **Manipulation Check**) | `17.335` | `26.279` | `30.157` (`+12.82 nS`, `p=0.0078`) | `33.496` (`+7.22 nS`, `p=0.0078`) |
| **`S_E` Firing Rate** (Hz) | `0.924` | `3.358` | `0.985` | `3.350` |
| **`\|Z_sd(80 Hz)\|` (MOhm)** | `2.288` | `1.949` | `2.038` | `1.787` |
| **12-ch `gt200` `r_ab` / `r_gm`** | `-0.6023 / +0.5065` | `-0.5750 / +0.5425` | `-0.5953 / +0.5362` | `-0.5704 / +0.5551` |

**Mechanistic Interpretation (Observed):** The `C1` (`+700.0 pA` onto `S_SOM`) manipulation robustly elevated `S_SOM` firing and `S_E` dendritic `g_SST` (`+12.82 nS` in `A0`, `+7.22 nS` in `A1`, `p_perm_exact = 0.0078125` in both) and lowered `|Z_sd(80 Hz)|` (`2.288 -> 2.038 MOhm` in `A0`). However, dendritic `FF` gamma transfer (`A0`) was **not** degraded (`106.0%` retention, `p = 0.375`) because at `80 Hz` the dendritic capacitive susceptance `2*pi*80*1e-3 * 100 pF = 50.27 nS` already dominates the baseline `g_d` and buffers a `+12.82 nS` `SST` increase, leaving `A1` somatic `FF` routing's `~5×` baseline gain advantage intact without a significant `A × C` shunting-shielding interaction.

---

## 3. Gates, Observed Cost & Explicit Scope Boundary

- **Gates (`all_ok = true`):** `32` total runs (`16` new `C1`), `max_probe_diff_pA = 0.0`, `sst_manipulation_ok = true`, `max_cov_identity_rel_err = 2.70e-8 < 1e-4`, `max_decomp_rel_err = 8.23e-16 < 1e-12`, `max_kirchhoff_err = 3.36e-13 < 1e-12`.
- **Observed `C1` Resource Cost (`16` runs, `4` workers):** `wall_total_s` mean `541.49 ± 141.42 s` (`min 393.44`, `max 710.42 s`), `vmhwm_mb` mean `11,330.99 ± 35.52 MiB`.
- **Scope Boundary:** Stage 2A tests `Factor A × Factor C` only; `Factor B` (dendritic `FB` routing) remains untested here.
