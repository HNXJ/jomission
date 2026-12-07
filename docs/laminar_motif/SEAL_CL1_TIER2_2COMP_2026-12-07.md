# Pre-Execution Seal: `CL1` Tier 2 Closed-Loop `2 × 2` Factorial (`CL1-2Comp`, 2026-12-07)

> **Authorization:** `Auth CL1-T2` Option 1 authorized by Hamm (`2026-12-07`) from `jomission@53bd88a03d3dfcda7e8a3801c5f69c2fadae4938`.
> **Status:** **PRE-EXECUTION SEALED BEFORE PHASE B NETWORK CAMPAIGN.**
> **Preserved Holds:** No JaxFNE release, no `main` push, no broader `Auth C`, no `PVE-KIN-2` execution, no `EPH-2`, no `D8` modification ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), and omission firewall intact.

---

## 1. Isolated JaxFNE Runtime & Phase A Qualification Receipts

- **Isolated JaxFNE Branch:** `/mnt/d/repos/_work/_temp_jaxfne_adex2comp` on `_temp_cl1_adex2comp` at `c572d5b757e073af628f590f73fae6a4616697fc` (adds only `jaxfne/emitters_adex2comp.py`; `/mnt/d/repos/jaxfne` `main` untouched).
- **Phase A Network Qualification ([netqual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier2_netqual/netqual_summary.json), `all_ok = True`):**
  - `float32` stiffness & `Q1`: `q1_float32_vs_diff = 0.0 mV`, `g_c = 1e6 nS` subthreshold gap `= 9.918e-5 mV`, finite `True`.
  - Isopotential parity (`g_c = 1e6 nS`, `T = 8 s`, `seed 1` vs Tier 1 `D0_s1`): `S_E = 0.388 vs 0.395 Hz` (`1.85%`), `M_E = 0.713 vs 0.742 Hz` (`3.90%`), `D_E = 1.498 vs 1.509 Hz` (`0.72%`).
  - Selected physiological coupling: **`g_c = 20.0 nS`**, `alpha_soma = 0.5`, `ext_comp = 0` (`S/M/D` `E` rates `0.941 / 2.195 / 3.689 Hz`, `S < M < D` preserved, `V_s = -66.23 / -63.59 / -60.67 mV`; `1 s` targeting smoke `T0_dend` vs `T1_soma` `|dV_d| = 7.49 / 10.23 / 10.48 mV`).
  - Aggregate resource benchmark (`1 s` workers): `k = 8` concurrent workers -> `max_agg_pss = 23.25 GB` (`23,249.9 MB`), `MemAvailable` drop `= 25.03 GB` (`25,031.9 MB`) of `170.5 GB`, `max_worker_vmhwm = 3.36 GB` (`3,359.6 MB`). Production wave cap: `workers <= 8`.

---

## 2. Locked `2 × 2` Factorial, Frozen Primary Contrasts & Statistical Criteria

- **Factor D (Circuit Drive Balance):**
  - `D0`: `e2_3unit_n4000_dens_k1_kd1_sst15` (`triple_drive = None`)
  - `D1`: `e2_3unit_n4000_dens_k1_kd1_sst15_isomSm20_isomD20` (`S:SOM -20 pA`, `D:SOM +20 pA`, zero net current offset)
- **Factor T (Endogenous Compartment Routing + Locked Hagen 2016 $H_\psi$):**
  - `T0_dend`: `receptor_comp = (1, 0, 1)` (`AMPA -> dend`, `GABA_PV -> soma`, `GABA_SST -> dend`, `ext_comp = 0`) + Hagen 2016 `merge=1` `distal_apical` all-layer `GABA_SST` (`R_a = 150 Ohm*cm`, `L5E_mean`).
  - `T1_soma`: `receptor_comp = (1, 0, 0)` (`AMPA -> dend`, `GABA_PV -> soma`, `GABA_SST -> soma`, `ext_comp = 0`) + Hagen 2016 `merge=1` `somatic` all-layer `GABA_SST` (companion `basal` reported as secondary).
  - Locked recording references: `ref_guide_tube_200um` (primary) and `unipolar_inf` (secondary bound).
- **Disjoint Seed Splits (`64` `8 s` runs = `16` seeds × `4` arms, `discard = 2.0 s`, `dt = 0.1 ms`):**
  - **Discovery:** `s1..8` (`n = 8` paired seeds)
  - **Confirmation:** `s9..16` (`n = 8` paired seeds; minimum two-sided exact sign-flip `p_min = 2 / 2^8 = 0.0078125`)
- **Frozen `m = 4` Primary Contrasts ($\mathcal{I}_Q = Q_{11} - Q_{10} - Q_{01} + Q_{00}$, Holm–Bonferroni across `m = 4` at $\alpha = 0.05$, requiring same-sign replication in both Discovery and Confirmation):**
  1. `I_{spike_ab}`: `D_E` `10–30 Hz` DPSS spike power interaction
  2. `I_{burst_duty}`: OCMA `k = 6 SD` burst duty cycle interaction (threshold calibrated within each split's `Q00` baseline)
  3. `I_{r_ab}`: `ref_guide_tube_200um`, `I_real` laminar alpha–beta correlation interaction
  4. `I_{P_D/P_S}`: `ref_guide_tube_200um`, `I_real` `10–30 Hz` deep-to-superficial compartmental LFP power ratio interaction
- **Secondary Mechanistic Diagnostics:**
  - `r_gm`, `mid_gamma`, `unipolar_inf`
  - **Spike-reset current accounting:** compare `I_syn` (`i_syn_sum_pA` into $H_\psi$) vs `i_ax_raw_sum_pA` vs `i_ax_active_sum_pA` (dipole $I_{\text{ax}}$ excluding refractory/reset clamp steps)
  - **Compartment-resolved covariance:** exact $\operatorname{Cov}_t(g_{r,s}, V_s)$ and $\operatorname{Cov}_t(g_{r,d}, V_d)$ via streamed `g_mean`, `gv_mean`, `v_s_mean`, `v_d_mean`
  - **Realized passive transfer impedance:** $Z_{sd}(\omega) = g_c / (Y_s(\omega) Y_d(\omega) - g_c^2)$ evaluated at each arm's realized post-discard $(\bar{g}_s, \bar{g}_d)$ across `10–30 Hz` and `50–150 Hz`
- **Stop States & Outcome Classes:**
  - Stop state: any non-finite array, any `E` rate outside `[0.1, 100.0] Hz`, any `V_s` or `V_d` outside `[-95.0, -30.0] mV`, or `git_dirty != False`.
  - `CL1_T2_RECOVERY_AND_DENDRITIC_FEEDBACK`: joint `r_ab >= 0.60` & `r_gm >= 0.60` in both splits + Holm-replicated endogenous (`I_{spike_ab}` or `I_{burst_duty}`) and field interaction.
  - `CL1_T2_ENDOGENOUS_DENDRITIC_INTERACTION_NO_RECOVERY`: no joint recovery, but Holm-replicated same-sign `I_{spike_ab}` or `I_{burst_duty}` interaction (`p_holm <= 0.05` in both splits).
  - `CL1_T2_FIELD_ONLY_INTERACTION_NO_RECOVERY`: no joint recovery and no Holm-replicated endogenous spike/burst interaction, but Holm-replicated same-sign `I_{r_ab}` or `I_{P_D/P_S}` interaction.
  - `CL1_T2_NULL_OR_UNREPLICATED`: none of the above.

---

## 3. Visualization Contract (`V0–V3`)

- `V0`: `results/viz/lansa_cl1_tier2/jaxfne_network_hspice.png`
- `V1`: `results/viz/lansa_cl1_tier2/raster_initial_1000ms.png`
- `V2`: `results/viz/lansa_cl1_tier2/raster_final.png`
- `V3`: `results/viz/lansa_cl1_tier2/atlas/index.html` (+ 3 summary PNGs)
