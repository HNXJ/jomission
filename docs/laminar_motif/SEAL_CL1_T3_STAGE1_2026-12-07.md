# `H_CL1_T3` Stage 1 Pre-Execution Seal Candidate: Factor A (`FF` Routing) Pilot (2026-12-07)

**Status:** `PRE_EXECUTION_SEAL_CANDIDATE / AWAITING_OWNER_AUTHORIZATION / DO_NOT_EXECUTE`  
**Parent Design:** [H_CL1_T3_PROSPECTIVE_DESIGN_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/H_CL1_T3_PROSPECTIVE_DESIGN_2026-12-07.md)  
**Qualification Driver & Receipt:** [lansa_cl1_t3_stage1_qual.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage1_qual.py), [stage1_qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage1_qual/stage1_qual_summary.json) (`gates.all_ok = true`)  
**Visualization Contract (`V0` & `V1`):**  
- `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/jaxfne_network_hspice.png) (`text_overlaps = 0`)  
- `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage1/raster_initial_1000ms.png) (`text_overlaps = 0`)  
- `V2`, `V3`: Reserved for post-authorization Stage 1 completion (`pending_authorized_stage1_execution`).

---

## 1. Canonical JaxFNE Phase B Runtime Pin & Reconciliation

- **Pinned Runtime (`CANONICAL_ON_DEV`):**
  - `jaxfne` executable code SHA: **`3153d973b49503f512409839d6431c306ce12f90`** (`git diff --stat 3153d973..HEAD -- jaxfne/` is empty).
  - `jaxfne` `dev` / `origin/dev` HEAD: **`755e999e56f9b5165c16a3a2e3242c928e23f962`** (doc-only spec reconciliation confirming `gL_exp_nS = g_{L,s,i} + g_{L,d,i}` in `adex2comp_design_spec.md:43` and OCMA cancellation-free `I_ax_solved` in `adex2comp_design_spec.md:68`).
  - Reused Phase B receipt (`/mnt/e/repos/jaxfne/artifacts/programme/design/plans/adex2comp/adex2comp_phase_b_receipt.json`): `9,003 passed / 53 skipped / 0 failed`, `11/11` replication lanes, OCMA stiff-coupling `float32` error cuts (`4,727x` active, `16,104x` refractory, `411x` spike at `g_c = 1e6 nS`), and prior `phase_b_consumer_parity.json` (`gates.all_ok = true`).
- **Delta-Parity Verification (`N = 12` `S/M/D` micro-network, `120` steps):**
  - `model.simulate(Simulation(..., axial_source_mode="i_ax_solved"))` vs direct `simulate_adex2comp`: `0.0` `max_abs_diff` on `spikes`, `V_m`, `V_d`, `I_ax_solved`, and `sources == I_ax_solved`.
  - `edge_compartment` matching `A0_B0_C0` vs `receptor_comp = (1, 0, 1)`: `0.0` `max_abs_diff` on `spikes`, `V_s_mV`, `V_d_mV`, `I_ax_solved_pA`.
  - `3153d973` vs historical Tier 2 `_temp_cl1_adex2comp@c572d5b7`: `0.0` `max_abs_diff` on `spikes`, `V_s_mV`, `V_d_mV`.
  - Flipping `ee_ff` to `soma = 0` preserves nominal `edge_weight_nS` (`0.0` diff) while shifting somatic `AMPA` conductance (`0.0 -> 0.5819 nS`); `g_c = 0.0` yields `max |I_ax_solved_pA| = 0.0`.

---

## 2. Frozen 16-Run Stage 1 Scope & Explicit Non-Claim

- **Scope (`16` production runs):** `2` arms (`A0_B0_C0` vs `A1_B0_C0`) × `8` paired seeds (`s1..s8`), `T = 8.0 s` (`2.0 s` discard, `6.0 s = 15 × 0.4 s` periods analyzed), `dt = 0.1 ms`, `D0_canonical = "e2_3unit_n4000_dens_k1_kd1_sst15"` (`N = 14,251`, `E = 12,000` 2-comp with `g_c = 20.0 nS`, `alpha_soma = 0.5`; `PV/SOM` 1-comp), `ext_comp = 0`, `edge_delivery = "event"`.
- **Factor A Intervention (`A1_B0_C0` vs `A0_B0_C0`):**
  - `A0_B0_C0`: baseline `edge_compartment` (`ampa -> dend`, `gaba -> soma`, `gaba_sst -> dend`; `1,111,790` soma / `11,625,827` dend of `12,737,617` total edges).
  - `A1_B0_C0`: flips `FF` rules `x_M_S_e_{e,pv,som}` and `x_M_D_e_{e,pv,som}` (`1,583,110` total edges, `1,333,281` `E`-targeting edges: `925,008` `x_M_S_e_e` + `408,273` `x_M_D_e_e`) from `dendrite (1)` to **`soma (0)`** at exact matched nominal synaptic weight (`0.0` `edge_weight_nS` diff).
- **Explicit Non-Claim (`Routing × SST`):** Stage 1 tests **Factor A (`FF` compartmental routing) ONLY** at fixed baseline `SST` (`B0, C0`). Stage 1 does **NOT** test the routing × `SST` interaction or dendritic `FB` routing (`Factor B`); those hypotheses remain reserved for a conditional Stage 2 factorial only if Stage 1 passes `F1`–`F3` and is separately authorized.

---

## 3. Qualified Perturbation Protocol, Controls & Reference Operators

- **Zero-Mean Frequency-Interleaved Orthogonal Multisine (`T_period = 0.4 s`, `df = 2.5 Hz`):**
  - `M_E` soma probe `u_M(t)`: `F_M_ab = (10.0, 17.5, 20.0, 27.5)` Hz (mean `18.75 Hz`), `F_M_gm = (50.0, 57.5, 60.0, 67.5, 70.0, 77.5, 80.0, 87.5, 90.0, 97.5)` Hz (mean `73.75 Hz`).
  - `S_E` soma probe `u_S(t)`: `F_S_ab = (12.5, 15.0, 22.5, 25.0)` Hz (mean `18.75 Hz`), `F_S_gm = (52.5, 55.0, 62.5, 65.0, 72.5, 75.0, 82.5, 85.0, 92.5, 95.0)` Hz (mean `73.75 Hz`).
  - Schroeder phases + deterministic seed-paired cyclic shifts (`rng(10_000 + seed)`), **bitwise identical** across arms (`probe_matched_max_diff_pA = 0.0`).
  - **Qualified Amplitude (`A_tone = 2.5 pA`):** On `1.0 s` `seed = 1` smoke vs `A0_UNPERT`, max relative firing-rate distortion is **`4.75%`** (`< 5%`: `S 4.75%`, `M 1.97%`, `D 0.26%`) and minimum gamma self-SNR is **`3.162`** (`>= 3.0` over `2` epochs; `15` epochs in `8.0 s` production).
- **Bounded `1.0 s` Smoke Control Verification (`seed = 1`):**
  - `CTRL_GC0` (`g_c = 0.0 nS`): `max |I_ax_solved_sum_pA| = 0.0 pA` identically, confirming exact `E`-cell dendrosomatic decoupling, while 1-comp interneuron pathways (`M_E -> S_PV -| S_E`) remain somatic and account for nonzero disynaptic `|G_{M->S}|_gm = 0.2360 Hz/pA` (`|G_{S->M}|_gm = 0.5182 Hz/pA`, `DAI_G = -0.6565`).
  - `CTRL_SWAP` (`FF -> dend`, `FB -> soma`): `|G_{M->S}|_gm = 0.2645 Hz/pA`, `|G_{S->M}|_gm = 0.6129 Hz/pA`, `DAI_G = -0.6860` (reverses asymmetry relative to `A1_B0_C0` `+0.8437`).
  - `A1_B0_C0` vs `A0_B0_C0` (`1.0 s` qualification smoke, non-inferential): `S_E` `AMPA_soma` mean conductance `0.0 -> 1.556 nS`, `cov_identity_max_rel_err <= 6.58e-8` across all arms.
- **Dual Fixed References:** Both `ref_guide_tube_200um` and `unipolar_inf` scored via locked 9-channel Tier 2 `H_psi` and compartment-matched 12-channel `H_psi` (`Kirchhoff < 1e-12`).

---

## 4. Frozen Primary Estimands, Uncertainty & Multiplicity Policy

- **Primary Contrasts (`m = 2`, Holm–Bonferroni `alpha = 0.05`):**
  1. `Delta_G_FF_gm = |G_{M->S}|_gm(A1) - |G_{M->S}|_gm(A0)` (predicted **`> 0`**).
  2. `Delta_DAI_MS_gm = DAI_G_gm(A1) - DAI_G_gm(A0)` (predicted **`> 0`**), where `DAI_G = (|G_{M->S}|^2 - |G_{S->M}|^2) / (|G_{M->S}|^2 + |G_{S->M}|^2)`.
- **Mandatory Co-Reported Disambiguation:** Absolute `|G_{M->S}|_gm` and `|G_{S->M}|_gm` separately (to distinguish enhanced `FF` transmission from suppressed reverse transmission), closed-loop instrumental transfer `|T_{M->S}|` and `|T_{S->M}|`, self-gains `|G_{M->M}|` and `|G_{S->S}|`, alpha–beta (`10–30 Hz`) band, realized `I_syn` & `-Cov(g, V)` (`AMPA_soma` vs `AMPA_dend`), `V_s/V_d`, `I_ax_solved`, and dual-reference LFP (`ref_guide_tube_200um`, `unipolar_inf`).
- **Seed-Paired Uncertainty (`n = 8` paired seeds):** Report paired mean, SD, `95%` t-CI (`df = 7`), two-sided `p_t`, and exact two-sided paired sign-flip `p_perm_exact`. Minimum attainable exact p-value at `n = 8` is **`p_min = 2 / 2^8 = 0.0078125`**; **attainable significance does not establish adequate statistical power**.

---

## 5. Falsification Criteria (`F1`–`F3`), Deterministic Outcomes & Stop States

- **F1 (`FF` communication gain):** Fails if `Delta_G_FF_gm` does not increase (`<= 0` or `p_holm > 0.05`).
- **F2 (Reverse-suppression disambiguation):** If `Delta_DAI_MS_gm > 0` (`p_holm <= 0.05`) occurs without `Delta_G_FF_gm` gain (`<= 0` or `p_holm > 0.05`) alongside significant reverse suppression (`Delta_G_SM_gm < 0`, `p_perm_exact <= 0.05`), classify as `STAGE1_DAI_VIA_REVERSE_SUPPRESSION_NOT_FF_ENHANCEMENT` (do not claim `FF` enhancement).
- **F3 (Realized biophysical mechanism):** Any `Delta_G_FF_gm` / `Delta_DAI_MS_gm` shift must co-occur with nonzero somatic `AMPA` realized charge (`I_syn` / `-Cov(g, V)`) and `V_s/V_d` shifts under exact matched nominal conductance.
- **Outcomes:** `STAGE1_FF_ENHANCEMENT_SUPPORTED`, `STAGE1_DAI_VIA_REVERSE_SUPPRESSION_NOT_FF_ENHANCEMENT`, `STAGE1_NULL_NO_FF_GAIN`, `STAGE1_STOP_STATE_TRIGGERED`.
- **Stop States:** Any `E` firing rate outside `[0.1, 100.0] Hz`, mean `V_s/V_d` outside `[-95.0, -30.0] mV`, non-finite array values, or probe rate distortion `>= 5%` across `s1..8`.

---

## 6. Measured Resource Cost (`1.0 s` Smoke) & `16 × 8 s` Projection

- Observed `1.0 s` smoke (`CPU`, `edge_delivery="event"`): `mean construct = 4.638 s`, `mean simulate = 31.339 s`, `max VmHWM = 3,753.21 MiB`.
- Projected `16 × 8.0 s` Stage 1 campaign (`I_ext_s_pA` `(80,000, 14,251)` `float32` = `4.25 GiB`/run, `4` parallel workers on `184 GB` RAM): **`~255.4 s/run` (`~17.0 min` wall time total)**.

---

## 7. Preserved Negative Outcomes & Holds

All Node 0 (`SENSITIVE_NO_ADMISSIBLE_RECOVERY`), CL1 Tier 1 (`CL1_TIER1_NONZERO_INTERACTION_NO_RECOVERY`), CL1 Tier 2 (`CL1_T2_NULL_OR_UNREPLICATED`, `I_burst_duty = 0.0`), noncausal Shapley qualification (`physically_separable_causal_claim = false`), `paper/jomission_lansa/main.pdf`, and holds (`Auth C`, `PVE-KIN-2`, `EPH-2`, `D8`, omission firewall, `JaxFNE v0.5.13` release stop, `G-0` freeze, no `Ca²⁺`/bAP expansion) remain unchanged.
