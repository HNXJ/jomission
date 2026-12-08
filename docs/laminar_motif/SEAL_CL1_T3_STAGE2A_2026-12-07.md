# `H_CL1_T3` Stage 2A Pre-Execution Seal: `2 × 2` (`Factor A: FF Routing` × `Factor C: Layer-S SST Shunting`) (2026-12-07)

**Status:** `SEALED_PRE_EXECUTION / AUTHORIZED_AUTONOMOUS_CHAIN`  
**Parent Evidence & Runtime:** [CL1_T3_STAGE1_EVIDENCE_PACKET_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/CL1_T3_STAGE1_EVIDENCE_PACKET_2026-12-07.md) (`STAGE1_FF_ENHANCEMENT_SUPPORTED`), canonical JaxFNE code SHA `3153d973b49503f512409839d6431c306ce12f90` (`dev` HEAD `755e999e56f9b5165c16a3a2e3242c928e23f962`).  
**Driver & Qualification Receipt:** [lansa_cl1_t3_stage2a_run.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage2a_run.py), [stage2a_qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage2a_qual/stage2a_qual_summary.json) (`gates.all_ok = true`).  
**Visualization Contract (`V0` & `V1`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/jaxfne_network_hspice.png) (`text_overlaps = 0`)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2a/raster_initial_1000ms.png) (`text_overlaps = 0`)  
- `V2`, `V3`: Generated upon Stage 2A completion.

---

## 1. Frozen `2 × 2` Design & `C1` Dose Calibration (`i_som_s_pA = 700.0 pA`)

- **Design (`32` total runs = `16` reused sealed Stage 1 `C0` + `16` new `8.0 s` `C1`):**
  - Factor A (`FF` routing): `A0` (`M->S, M->D AMPA -> dendrite`) vs `A1` (`M->S, M->D AMPA -> soma`).
  - Factor C (`Layer-S` dendritic `SST`): `C0` (`+0 pA` on `S_SOM`) vs `C1` (`+700.0 pA` somatic current on `S_SOM`).
  - Paired seeds `s1..s8`, `T = 8.0 s` (`2.0 s` discard, `6.0 s = 15 × 0.4 s` periods), `dt = 0.1 ms`, `A_tone = 2.5 pA` orthogonal multisine (`0.0` probe diff across all `4` cells), exact matched nominal synaptic weights (`0.0` `edge_weight_nS` diff).
- **`40 pA/Hz` `SOM` Adaptation Rationale & `1.0 s` Calibration (`seed = 1`):**
  - `ADEX_CELL_TYPE_DEFAULTS["SOM"]` has `b_pA = 80.0 pA` and `tauw_ms = 500.0 ms`, yielding a steady-state adaptation slope `b * tau_w = 40 pA/Hz`. Consequently, `30–90 pA` shifted `S_SOM` by `< 10%` (`< 2.25 Hz`), whereas `300/500/700 pA` was required.
  - At **`i_som_s_pA = 700.0 pA`** (`1.0 s`, `seed = 1`): `A0_B0_C1` maintains `S_E = 0.6145 Hz >= 0.25 Hz` while `S_SOM` rises `+50.2%` (`16.20 -> 24.34 Hz`) and `S_E` `g_SST_dend` rises **`+10.92 nS`** (`+55.6%`, `19.63 -> 30.55 nS`); `A1_B0_C1` maintains `S_E = 3.9434 Hz` while `S_SOM` rises `+10.0%` (`26.92 -> 29.61 Hz`) and `S_E` `g_SST_dend` rises **`+4.73 nS`** (`+14.3%`, `33.04 -> 37.78 nS`).

---

## 2. Primary `2 × 2` Estimands, Disambiguation & Multiplicity Policy

- **Primary Contrasts (`m = 2`, Holm–Bonferroni `alpha = 0.05`, `n = 8` paired seeds, `p_min = 2/2^8 = 0.0078125` — attainable significance does not establish statistical power):**
  1. **`I_log_G_FF = [log(|G_{M->S}|(A1,C1)/|G_{M->S}|(A1,C0))] - [log(|G_{M->S}|(A0,C1)/|G_{M->S}|(A0,C0))]`** (predicted **`> 0`**: somatic `FF` retains a higher fraction of forward gamma gain under dendritic `SST` shunting).
  2. **`I_DAI_MS = [DAI_G(A1,C1) - DAI_G(A1,C0)] - [DAI_G(A0,C1) - DAI_G(A0,C0)]`** (predicted **`> 0`**: dendritic `SST` degrades `DAI_{M->S}` less under somatic `FF`).
- **Mandatory Co-Reported Controls:**
  - **`shunting_sensitivity_per_nS`** (`d log|G_{M->S}| / d g_SST_dend` in `nS^-1` per seed in `A0` vs `A1`, controlling for unequal realized `Delta g_SST_dend`).
  - Simple effects `C1 - C0` within `A0` and within `A1` for `|G_{M->S}|_gm` (and `%` retention), reverse `|G_{S->M}|_gm` separately, `DAI_G_gm`, closed-loop `|T_{M->S}|_gm`, `|T_{S->M}|_gm`, `S_SOM`, `S_E`, `S_E` `g_SST_dend`, `|Z_sd(80 Hz)|`, and 9-ch / 12-ch dual-reference LFP (`ref_guide_tube_200um`, `unipolar_inf`).

---

## 3. Deterministic Outcomes, Scope Boundary & Stop States

- `STAGE2A_SHUNTING_SHIELDING_SUPPORTED`: `I_log_G_FF > 0` (`p_holm <= 0.05`) AND `I_DAI_MS > 0` (`p_holm <= 0.05`) AND `S_E` `g_SST_dend` increases significantly under `C1` in both `A0` and `A1` (`p_perm_exact <= 0.05`).
- `STAGE2A_PARTIAL_INTERACTION`: exactly one of `{I_log_G_FF, I_DAI_MS}` passes Holm (`> 0`, `p_holm <= 0.05`).
- `STAGE2A_NO_SHIELDING_INTERACTION_NULL`: neither primary interaction passes Holm `<= 0.05`.
- `STAGE2A_STOP_STATE_TRIGGERED`: any run fails rate (`[0.1, 100] Hz`), voltage (`[-95, -30] mV`), or finiteness bounds, OR `S_E` `g_SST_dend` fails to increase in both `A0` and `A1`.
- **Explicit Scope:** Stage 2A tests `Factor A × Factor C` only; `Factor B` (dendritic `FB` routing) is NOT tested here.
