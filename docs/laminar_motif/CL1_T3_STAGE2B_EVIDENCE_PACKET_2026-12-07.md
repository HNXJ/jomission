# `H_CL1_T3` Stage 2B Evidence Packet: `2 × 2` (`Factor A: FF Routing` × `Factor B: FB Routing` at baseline `C0`) (2026-12-07)

**Outcome:** **`STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP`**  
**Pre-Execution Seal & Provenance:** Sealed before `wave` execution at [SEAL_CL1_T3_STAGE2B_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_CL1_T3_STAGE2B_2026-12-07.md) (`jomission@dev@310f904`), canonical JaxFNE execution-path emitter code SHA `3153d973b49503f512409839d6431c306ce12f90` across all `32` runs (`B_dend` Stage 1 `755e999e56f9b5165c16a3a2e3242c928e23f962`; `B_soma` Stage 2B `a8b820263679957e72f8a87e404b5ab8dc3e63b4` and `36164e0dd0703b0351beaf8e407d09b803e5a5ef`, zero emitter diff). Reuses `16` sealed Stage 1 `B_dend` (`B0`) runs + `16` new `8.0 s` `B_soma` runs (`32` total).  
**Driver & Receipt:** [lansa_cl1_t3_stage2b_run.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage2b_run.py), [stage2b_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage2b/stage2b_summary.json) (`gates.all_ok = true`).  
**Visualization Contract (`V0`–`V3`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/jaxfne_network_hspice.png)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/raster_initial_1000ms.png)  
- `V2`: [raster_final.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/raster_final.png)  
- `V3`: [atlas/index.html](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/atlas/index.html) (`fig1`: [fig1_stage2b_fb_routing_and_dipole_phase.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/fig1_stage2b_fb_routing_and_dipole_phase.png), `fig2`: [fig2_stage2b_m_layer_currents_and_lfp.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/fig2_stage2b_m_layer_currents_and_lfp.png))

---

## 1. Primary `2 × 2` Contrasts (`n = 8` Paired Seeds `s1..s8`, `8.0 s`, `m = 3` Holm)

| Primary Contrast (`B_dend` vs `B_soma`, `10–30 Hz`) | Paired `Mean ± SD` | `95% t-CI` (`df = 7`) | `p_perm_exact` | `p_holm` | Disposition |
|---|---|---|---|---|---|
| **`Delta_G_FB_ab`** (`\|G_{S->M}\|_ab` `B_dend - B_soma`, Hz/pA) | **`-0.21594 ± 0.03919`** | `[-0.24870, -0.18318]` | `0.0078125` | **`0.0234375`** | **PASS (`< 0`)** |
| **`Delta_DAI_SM_ab`** (`DAI_{S->M,ab}` `B_dend - B_soma`) | **`-0.63636 ± 0.18265`** | `[-0.78906, -0.48366]` | `0.0078125` | **`0.0234375`** | **PASS (`< 0`)** |
| **`Cos_Dipole_Flip_ab`** (`cos(Delta phi)` `T_{Iax,M <- r_S}`) | **`+0.30345 ± 0.23397`** | `[+0.10784, +0.49905]` | `0.0078125` | `0.0234375` | **NO FLIP (`> 0`)** |

**Manipulation Check (`m_soma_ampa_ok = true`):** `M_E` `AMPA_soma` realized current (`B_soma - B_dend`, where `B_dend == 0.0`) rises **`+84.02 ± 1.25 pA/cell`** in `A0` (`p_perm_exact = 0.0078125`) and **`+196.10 ± 7.33 pA/cell`** in `A1` (`p_perm_exact = 0.0078125`).

---

## 2. Cell Means, Simple Effects & Dipole Phase Diagnostics

| Readout (`10–30 Hz` / `50–100 Hz` / Layer `M`) | `A0_Bsoma_C0` | `A0_B0_C0` (`B_dend`) | `A1_Bsoma_C0` | `A1_B0_C0` (`B_dend`) |
|---|---|---|---|---|
| **`\|G_{S->M}\|_ab`** (Hz/pA, **FB**) | `0.19031` | `0.04033` (`-0.1500`) | `0.33242` | `0.05052` (`-0.2819`) |
| **`\|G_{M->S}\|_ab`** (Hz/pA, **FF**) | `0.04572` | `0.04362` (`-0.0021`) | `0.76897` | `0.29988` (`-0.4691`) |
| **`DAI_{S->M,ab}`** (`-DAI_G`) | `+0.85632` | `-0.09941` (`-0.9557`) | `-0.62279` | `-0.93977` (`-0.3170`) |
| **Closed-loop `\|T_{S->M}\|_ab`** (Hz/Hz) | `10.35729` | `1.60129` | `0.93036` | `0.60457` |
| **`\|G_{M->S}\|_gm`** (Hz/pA, **50–100 Hz**) | `0.07363` | `0.06117` | `0.61824` | `0.30481` |
| **`M_E` Firing Rate** (Hz) | `4.24715` | `2.16668` | `3.47520` | `2.30124` |
| **`S_E` Firing Rate** (Hz) | `0.97407` | `0.92365` | `5.18006` | `3.35844` |
| **`M_E` `AMPA_soma` / `AMPA_dend`** (pA/cell) | `84.02 / 355.87` | `0.00 / 290.34` | `196.10 / 311.71` | `0.00 / 355.27` |
| **12-ch `gt200` `r_ab` / `r_gm`** | `-0.5497 / +0.5338` | `-0.6023 / +0.5065` | `-0.5272 / +0.5480` | `-0.5750 / +0.5425` |
| **12-ch `gt200` `P_D / P_S` (`10–30 Hz`)** | `3.1178` | `2.8005` | `3.1974` | `4.0283` |

- **Dipole Phase Contrast (`T_{Iax,M <- r_S}`, `10–30 Hz`):** `A0` `cos(Delta phi) = +0.1928 ± 0.3481` (`circ_mean = +16.10 deg`, `p = 0.1641`); `A1` `cos(Delta phi) = +0.4141 ± 0.2334` (`circ_mean = -4.34 deg`, `p = 0.0078125`). Direct `H_{Iax,M <- u_S}` gives consistent non-inverted signs (`+0.1034` in `A0`, `+0.1746` in `A1`). In `50–100 Hz`, `cos(Delta phi)` is `+0.1158` (`-53.90 deg`) in `A0` and `+0.0640` (`-71.26 deg`) in `A1`.
- **Mechanistic Interpretation (Observed):** Moving `FB` (`S/D -> M`) from soma (`B_soma`) to dendrite (`B_dend`) strongly attenuates alpha–beta feedback gain (`|G_{S->M}|_ab`: `0.1903 -> 0.0403` in `A0`, `0.3324 -> 0.0505` in `A1`) and reduces feedback directional asymmetry (`DAI_{S->M,ab}`: `+0.856 -> -0.099` in `A0`, `-0.623 -> -0.940` in `A1`). However, contrary to the isolated passive single-cell `~142–175 deg` prediction (Falsifier F2), the realized recurrent `M_E` axial dipole `T_{Iax,M <- r_S}` does **not** invert (`cos(Delta phi) = +0.3035 > 0`), and `12-ch` forward LFP `r_ab` remains negative (`-0.550` to `-0.602` in `gt200`), because `M_E` still receives `~290–356 pA/cell` of dendritic `AMPA` (from `M -> M` recurrent and `M -> D` / `FF` pathways) alongside `84–196 pA/cell` somatic `AMPA` in `B_soma`.

---

## 3. Gates, Observed Cost & `H_CL1_T3` Campaign Synthesis

- **Gates (`all_ok = true`):** `32` total runs (`16` new `B_soma`), `max_probe_diff_pA = 0.0`, `m_soma_ampa_ok = true`, `max_cov_identity_rel_err = 6.48e-8 < 1e-4`, `max_decomp_rel_err = 1.16e-15 < 1e-12`, `max_kirchhoff_err = 3.36e-13 < 1e-12`.
- **Observed `B_soma` Resource Cost (`16` runs, `4` workers):** `wall_total_s` mean `366.57 ± 23.56 s` (`min 331.07`, `max 389.38 s`), `vmhwm_mb` mean `11,320.93 ± 35.81 MiB`.
- **`H_CL1_T3` Complete Three-Stage Synthesis (`Stage 1 + Stage 2A + Stage 2B`):**
  1. **Stage 1 (`STAGE1_FF_ENHANCEMENT_SUPPORTED`):** Somatic `FF` routing (`A1`) increases `|G_{M->S}|_gm` `4.98×` (`0.0612 -> 0.3048 Hz/pA`, `p_holm = 0.0156`) and flips `DAI_{M->S}` (`-0.239 -> +0.754`, `p_holm = 0.0156`) without reverse suppression.
  2. **Stage 2A (`STAGE2A_NO_SHIELDING_INTERACTION_NULL`):** Layer-`S` `SST` elevation (`+12.82 nS` in `A0`, `+7.22 nS` in `A1`) fails to degrade dendritic `FF` at `80 Hz` (`106.0%` retention) because `omega C_d = 50.27 nS` already buffers dendritic `AMPA`, yielding no `A × C` shielding interaction (`p_holm = 1.0`).
  3. **Stage 2B (`STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP`):** Dendritic `FB` routing (`B_dend`) attenuates alpha–beta `|G_{S->M}|_ab` (`-0.2159 Hz/pA`, `p_holm = 0.0234`) and `DAI_{S->M,ab}` (`-0.6364`, `p_holm = 0.0234`), but fails to invert the recurrent `M_E` axial dipole (`Cos_Dipole_Flip_ab = +0.3035 > 0`, `r_ab` remains `-0.53` to `-0.60` in `gt200`). Thus compartment-specific `FF/FB` routing governs **inter-laminar directional communication** strongly, while **extracellular LFP `r_ab` recovery** remains unachieved under `D0` without an explicit alpha–beta laminar sink–source inversion mechanism.
