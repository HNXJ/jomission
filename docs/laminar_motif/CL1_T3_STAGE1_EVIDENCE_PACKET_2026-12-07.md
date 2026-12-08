# `H_CL1_T3` Stage 1 Evidence Packet: Factor A (`FF` Routing) Pilot (2026-12-07)

**Outcome:** **`STAGE1_FF_ENHANCEMENT_SUPPORTED`**  
**Authorization & Provenance:** Owner authorized autonomous chain; sealed protocol at [SEAL_CL1_T3_STAGE1_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_CL1_T3_STAGE1_2026-12-07.md) (`jomission@dev@9603e501`), canonical JaxFNE code SHA `3153d973b49503f512409839d6431c306ce12f90` (`dev` HEAD `755e999e56f9b5165c16a3a2e3242c928e23f962`).  
**Driver & Receipt:** [lansa_cl1_t3_stage1_run.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage1_run.py), [stage1_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage1/stage1_summary.json) (`gates.all_ok = true`).  
**Visualization Contract (`V0`–`V3`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/jaxfne_network_hspice.png)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/raster_initial_1000ms.png)  
- `V2`: [raster_final.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/raster_final.png)  
- `V3`: [atlas/index.html](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/atlas/index.html) (`fig1`: [fig1_stage1_directional_transfer.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/fig1_stage1_directional_transfer.png), `fig2`: [fig2_stage1_compartment_and_lfp.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/fig2_stage1_compartment_and_lfp.png))

---

## 1. Primary Contrasts & Reverse-Transfer Disambiguation (`n = 8` Paired Seeds `s1..s8`, `8.0 s`)

| Contrast (`A1_B0_C0 - A0_B0_C0`, `50–100 Hz`) | `A0_B0_C0` Mean | `A1_B0_C0` Mean | Paired Diff `Mean ± SD` | `95% t-CI` (`df = 7`) | `p_perm_exact` | `p_holm` (`m = 2`) |
|---|---|---|---|---|---|---|
| **`Delta_G_FF_gm`** (`\|G_{M->S}\|`, Hz/pA, **Primary #1**) | `0.06117` | `0.30481` | **`+0.24363 ± 0.06394`** | `[0.19018, 0.29709]` | `0.0078125` | **`0.015625`** |
| **`Delta_DAI_MS_gm`** (`DAI_G`, **Primary #2**) | `-0.23862` | `+0.75369` | **`+0.99232 ± 0.30304`** | `[0.73897, 1.24567]` | `0.0078125` | **`0.015625`** |
| **`Delta_G_SM_gm`** (`\|G_{S->M}\|`, Hz/pA, **Reverse**) | `0.07915` | `0.10824` | `+0.02909 ± 0.02867` | `[0.00512, 0.05306]` | `0.0390625` | — |
| **Closed-loop `\|T_{M->S}\|_gm`** (Hz/Hz) | `0.83917` | `3.43897` | `+2.59980` | — | — | — |
| **Closed-loop `\|T_{S->M}\|_gm`** (Hz/Hz) | `2.81584` | `0.66822` | `-2.14762` | — | — | — |
| **Closed-loop `DAI_T_gm`** | `-0.77866` | `+0.92224` | `+1.70090` | — | — | — |

**Disambiguation:** `|G_{M->S}|_gm` increases **`4.98×`** (`0.06117 -> 0.30481 Hz/pA`) across all `8/8` paired seeds while reverse `|G_{S->M}|_gm` slightly increases (`0.07915 -> 0.10824 Hz/pA`), ruling out reverse suppression as the cause of `DAI` elevation (`-0.2386 -> +0.7537`). Alpha–beta (`10–30 Hz`) `|G_{M->S}|` likewise increases (`0.04362 -> 0.29988 Hz/pA`) while `|G_{S->M}|` moves `0.04033 -> 0.05052 Hz/pA`.

---

## 2. Falsifier Dispositions (`F1`–`F3`) & Probe Non-Distortion Audit

- **F1 (`FF` communication gain): PASS (`F1_ff_gain_supported = true`)** — `Delta_G_FF_gm = +0.24363 Hz/pA > 0`, `p_holm = 0.015625 <= 0.05`.
- **F2 (Reverse-suppression disambiguation): PASS (`F2_dai_via_reverse_suppression_only = false`)** — `Delta_G_SM_gm = +0.02909 > 0` (not suppressed).
- **F3 (Realized biophysical shift under matched weights): PASS (`F3_realized_soma_ampa_biophysical_shift = true`)** — Under exact matched nominal `edge_weight_nS`, `S_E` somatic `AMPA` realized current rises from `0.0 -> +87.32 pA/cell` (`p_perm_exact = 0.0078125`), and dendritic `AMPA` rises `212.42 -> 359.11 pA/cell`.
- **`n = 8` `8.0 s` Probe Non-Distortion Audit (`A0_B0_C0` vs unperturbed Tier 2 `Q00`):** Max relative firing-rate shift across `(S_E, M_E, D_E)` is **`1.43%`** (`0.01426 < 0.05`, `probe_q00_non_distortion_lt_5pct = true`); probe waveforms are bitwise identical across arms (`max_probe_diff_pA = 0.0`).

---

## 3. Biophysical State, Dual-Reference LFP & Resource Cost

- **Mean `E` Firing Rates (`A0 -> A1`, Hz):** `S_E` `0.924 -> 3.358`, `M_E` `2.167 -> 2.301`, `D_E` `3.687 -> 4.848`.
- **12-Channel Compartment-Matched Forward LFP (`A0 -> A1`):**
  - `ref_guide_tube_200um`: `r_ab = -0.6023 -> -0.5750`, `r_gm = +0.5065 -> +0.5425`.
  - `unipolar_inf`: `r_ab = -0.8218 -> -0.8011`, `r_gm = +0.3246 -> +0.2795`.
  - *(No motif recovery threshold `>= 0.60` is crossed in Stage 1; `r_ab` remains negative without `B`/`C` manipulation.)*
- **Numerical Gates:** `max_cov_identity_rel_err = 6.48e-8 < 1e-4`, `max_decomp_rel_err = 1.16e-15 < 1e-12`, `max_kirchhoff_err = 3.36e-13 < 1e-12`.
- **Observed Resource Cost (`16` runs, `4` workers):** `wall_total_s` mean `348.37 ± 65.80 s` (`min 284.76`, `max 449.75 s`), `vmhwm_mb` mean `11,378.67 ± 79.62 MiB`.

---

## 4. Explicit Scope Boundary & Preserved Holds

Stage 1 tests **Factor A (`FF` compartmental routing) ONLY** at fixed baseline `SST` (`B0, C0`). It does **NOT** test the routing × `SST` interaction or dendritic `FB` routing (`Factor B`); those hypotheses require a separate sealed Stage 2 protocol. All prior negative outcomes (`CL1_T2_NULL_OR_UNREPLICATED`, Node 0–Tier 1 nulls), `paper/jomission_lansa/main.pdf`, and active holds remain preserved verbatim.
