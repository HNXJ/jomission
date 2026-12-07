# CL1 Tier 2 Consolidation & Next Mechanistic Hypothesis Proposal (2026-12-07)

**Frozen Primary Outcome Preserved:** `CL1_T2_NULL_OR_UNREPLICATED` (`jomission@dev@f446e33556caa5b8314a2cb1e107bf089fa1215a`).  
**Holds Preserved:** `Auth C` (`GEOM-R2` 12 s), `PVE-KIN-2` execution, `EPH-2`, `D8`, omission firewall, `JaxFNE v0.5.13` release-cycle stop, and `G-0` manuscript freeze remain UNCHANGED.  
**Non-Authorizing Status:** The candidate next hypothesis in Section 2 is a **proposal only** requiring explicit owner authorization before any new simulation.

---

## 1. Consolidated Findings (Follow-ups 1–3)

1. **Follow-up 1 — Zero-Sim Dynamics vs Spatial Expression (`CL1_TIER2_DYN_EXPR_DECOMP_2026-12-07.md`):**
   - Under `SECONDARY_DESCRIPTIVE` Shapley decomposition (`gt200`, `drive_avg`), moving `T0_dend -> T1_soma` (`Delta_tot r_ab = +0.5516` Disc / `+0.5525` Conf) splits into positive `H_expr` (`+0.3075` / `+0.3248`) and `I_dyn` (`+0.2441` / `+0.2277`), while `P_D / P_S` shifts mainly via `H_expr` (`+0.2784` / `+0.2629`) and `r_gm` drops via `H_expr` (`-0.1009` / `-0.1034`) with `93.3%`–`93.7%` `D0` path cancellation (`|Delta_path| / |Delta_tot|`).
   - **Physical-validity bound:** `physically_separable_causal_claim = false` because `I_dyn` and `H_expr` are coupled by `-345.77` to `-347.28 pA` driving-force mismatch, `2.25×`–`2.27×` realized `|Z_sd(10 Hz)|` shunting shifts, and `D_E/S_E` rate-ratio shifts (`3.92 -> 2.52` Disc; `3.92 -> 2.50` Conf).
   - **No retuning / no promotion:** `I_burst_duty = 0.0` remains a threshold floor under the sealed `6 SD` `Q00` rule (not equivalence), and `0` arms recover `r_ab >= 0.60` (`gt200 max = -0.0457`).
2. **Follow-up 2 — JaxFNE Phase B Parity (`CL1_TIER2_JAXFNE_PARITY_2026-12-07.md`):**
   - `NO_RERUN_NEEDED`: exact `0.0` bitwise parity (`20` spikes exercised, `float32` & `float64`, `T0_dend` & `T1_soma`) between Tier 2 runtime (`_temp_cl1_adex2comp@c572d5b7`) and canonical Phase A (`_temp_adex2comp_phase_a@db690e40`) at `ext_delay_steps = 20` (`64/64` production runs verified immune to the `ext_delay_steps = 0` bug).
   - Action items recorded for JaxFNE Phase B: `Signals.sources` must use `I_ax_solved`, `gL_exp_nS = gLs + gLd` must be reconciled with `adex2comp_design_spec.md:43`, and `db690e40`'s `edge_compartment` unlocks per-edge `FF` vs `FB` `AMPA` separation.
3. **Follow-up 3 — OCMA Natural Case Transfer (`/mnt/e/repos/ocma/evidence/lansa_node0_tier2_adaptive_case_study_2026-12-07.{md,json}`, `ocma@dev@dc16d603738f404aa0f6b8a2816af2b4e355fa90`):**
   - Complete `Node 0 -> Tier 2` history transferred to `OCMA` as a non-comparative `N = 1` natural adaptive-investigation case (`local-only` rule; excluded from `paper/ocma1/`; token cost `unknown`).

---

## 2. Candidate Next Mechanistic Hypothesis (`CL1-T3` Proposal — NOT AUTHORIZED)

**Why Tier 2 failed to recover the joint motif:**
1. **Unseparated `AMPA` pathways:** In Tier 2, `AMPA` was routed uniformly to the dendrite (`receptor_comp = (1, 0, 1)` or `(1, 0, 0)`), conflating somatic/proximal feedforward (`FF`: `M -> S`, `S -> D`) with distal-apical feedback (`FB`: `D -> S`, `S -> M`) excitation.
2. **Sub-threshold `D1` perturbation:** `D1` (`±20 pA` on `SOM`) barely moved `SOM` or `E` rates (`drive_main` `r_ab = -0.0036` Disc / `-0.0025` Conf), leaving the `D × T` interaction unpowered.
3. **Static passive `H_psi` vs dynamic shunting:** `H_psi` could not reflect the `2.25×`–`2.27×` state-dependent `|Z_sd(10 Hz)|` shift.

**Candidate Hypothesis (`H_CL1_T3`, awaiting owner authorization after JaxFNE Phase B):**
- Using `db690e40`'s per-edge `edge_compartment` routing (with `I_ax_solved` endogenous dipole sources or state-matched `H_psi(g_bar)`), **separating `FF` `AMPA -> soma` from `FB` `AMPA -> dendrite` combined with a supra-threshold `S/D` `SST` drive contrast** will shift `S_E` vs `D_E` alpha–beta/gamma balance and axial dipole polarity beyond the `T0_dend`/`T1_soma` receptor-placement floor.
