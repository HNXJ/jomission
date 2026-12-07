# Node 0c Evidence Packet: Orthogonal Operator-Factorization Factorial & Passive-Model Closure (`Auth N0c`, 2026-12-06)

> **Authorization & Seal:** `Auth N0c` approved at `8948a18b238d6cdb03889f048da2dc2a86ba6a92`; pre-execution seal at `702fd2df263746fc080c8e6d14c9a3f1e0001585` ([SEAL_NODE0C_FACTORIAL_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_NODE0C_FACTORIAL_2026-12-06.md)); executed at `75c1daefcf5c11a3d2c11ebbe77b4af6388742cf`.
> **Post-Seal Implementation Corrections:** Commits `80da92f` (matching `node0_replay` primary/`O38S` inventory loader keys in `main()`) and `75c1dae` (matching Node 0b's `bin_1ms_post_discard` + `dpss_rfft` pipeline in `_evaluate_one_archive()`) are classified strictly as **implementation corrections**, not scientific protocol changes; all factorial levels, controls, and outcome criteria remained locked at `702fd2d` under `Auth N0c`.
> **Hard Boundaries:** Zero new spiking simulations. Zero operator fitting against motif `r`. Frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), **Auth C**, `PVE-KIN-2` execution, **`EPH-2`**, sealed [node0_replay/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/summary.json), sealed [node0b_source_decomp/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json), and the omission firewall remain unchanged.

---

## 1. Provenance, Controls (`C1–C6`) & Memory Receipts

All outputs in [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/summary.json) (`all_ok = true`, `wall_s = 108.09 s`) passed every pre-registered fail-closed gate:

| Gate / Check | Observed Receipt | Threshold | Status |
|---|---|---|---|
| **Cohort integrity** | `68` primary (`65` distinct SHA-256s) + `45` distinct `O38S` (`o38s_ref_n4000_s1_T8`, `o38s_nc_n4000_s1_T8` excluded) | Exact `K2` match, separate cohorts | **PASS** |
| **Baseline $\tau_{\text{sst}}$ check** | `tau_sst_e_ms == {S: 15.0, M: 15.0, D: 15.0}` across all `113` archives | Exact `15.0 ms` | **PASS** |
| **Kirchhoff conservation** | `max_kirchhoff_err = 7.05e-13` across all `432 + 36` cells | `< 1e-12` | **PASS** |
| **Reference common-mode & `pia0`** | `gt200_cm = 2.18e-16`, `pia0_cm = 2.21e-16`, `pia0_contact0 = 1.29e-21` | `< 1e-12` / `< 1e-15` | **PASS** |
| **Sealed Node 0 baseline parity** | `c5_max_node0_baseline_parity_err = 3.33e-16` (`113` archives) | `< 1e-12` | **PASS** |
| **Streaming process RSS (`VmHWM`)** | `peak_rss_vmhwm_mb = 683.71 MB` (`inherited_ru_maxrss_mb = 7179.12 MB`) | `VmHWM < 1000.0 MB` | **PASS** |

---

## 2. Balanced 5-Way ANOVA Variance Partitioning (`Stage2:Ref` & Separately `O38S:pc_ref`)

Exact orthogonal $\eta^2 = \text{SS} / \text{SS}_{\text{total}}$ across all `432` cells (`5` main effects + `10` two-way interactions + **unnormalized** `higher_order_eta2`, summing identically to `1.0000`; [fig1_node0c_anova_variance_decomposition.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig1_node0c_anova_variance_decomposition.png)):

| Term | `Stage2:Ref` `r_ab` $\eta^2$ | `Stage2:Ref` `r_gm` $\eta^2$ | `O38S:pc_ref` `r_ab` $\eta^2$ | `O38S:pc_ref` `r_gm` $\eta^2$ |
|---|---|---|---|---|
| **`R_reference`** | **`0.6485`** | `0.1335` | **`0.7158`** | `0.1364` |
| **`K_kinetics`** | `0.0990` | `0.0789` | `0.0810` | `0.0770` |
| **`T_targeting`** | `0.0608` | **`0.2346`** | `0.0380` | **`0.2405`** |
| **`G_axial`** | `0.0153` | `0.0026` | `0.0153` | `0.0022` |
| **`M_morphology`** | `0.0061` | `0.1196` | `0.0062` | `0.1167` |
| **`T × R`** | `0.0730` | `0.0093` | `0.0598` | `0.0097` |
| **`T × G`** | `0.0212` | `0.0030` | `0.0175` | `0.0028` |
| **`G × R`** | `0.0178` | `0.0001` | `0.0166` | `0.0001` |
| **`T × M`** | `0.0091` | `0.1300` | `0.0089` | `0.1282` |
| **`T × K`** | `0.0075` | **`0.1568`** | `0.0054` | **`0.1567`** |
| **`K × M`** | `0.0017` | `0.0281` | `0.0016` | `0.0281` |
| **Remaining 4 two-way terms** | `0.0079` | `0.0122` | `0.0060` | `0.0120` |
| **Higher-order remainder (unnorm.)** | `0.0321` | `0.0914` | `0.0280` | `0.0898` |
| **Grand Mean (`SS_total`)** | `-0.1938` (`41.4365`) | `+0.3757` (`13.7663`) | `-0.2188` (`40.4712`) | `+0.3748` (`14.1010`) |

- **Marginal Means (`Stage2:Ref` `r_ab` / `r_gm`):**
  - `R`: `unipolar_inf = -0.4900 / +0.2859`, `ref_guide_tube_200um = -0.2116 / +0.4022`, `ref_pia_0um = +0.1202 / +0.4389`.
  - `K` ($\tau_{\text{sst}}$): `8 ms = -0.0707 / +0.3058`, `15 ms = -0.2017 / +0.4004`, `30 ms = -0.3090 / +0.4209`.
  - `T`: `distal_apical = -0.1731 / +0.4827`, `proximal_apical = -0.0829 / +0.4356`, `somatic(ctrl) = -0.2283 / +0.2708`, `basal = -0.2909 / +0.3136`.
  - `G` ($R_a$): `75 = -0.1425 / +0.3629`, `150 = -0.2044 / +0.3835`, `300 = -0.2345 / +0.3805`.
  - `M`: `L5E_mean = -0.2089 / +0.4094`, `L5E_j4a = -0.1997 / +0.4056`, `L5E_oi15rpy4 = -0.2138 / +0.4187`, `L6E_51-2a = -0.1528 / +0.2690`.
- **Companion 36-Cell All-Layer `SST` Sub-Grid (`T_all × K_all × R`):** On `Stage2:Ref` `r_ab`, **`T_all_targeting` (`0.5330`)** and **`T_all × R` (`0.2790`)** dominate (`R = 0.1615`, `K_all = 0.0039`, `3-way = 0.0082`; `O38S:pc_ref`: `T_all = 0.5610`, `T_all × R = 0.2597`, `R = 0.1555`). Moving all-layer `SST` to `basal` (`+0.4156`) removes superficial `S`/`M` `SST` power ([fig3_node0c_falsifier_and_companion_summary.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig3_node0c_falsifier_and_companion_summary.png) Panel B).

---

## 3. Prospective Central Falsifier & Anatomical Admissibility Separation

**Outcome Disposition:** **`SENSITIVE_NO_ADMISSIBLE_RECOVERY`** (zero admissible cells pass joint reconstruction + all surviving Node 0 orderings; [fig2_node0c_targeting_axial_morphology_heatmaps.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig2_node0c_targeting_axial_morphology_heatmaps.png), [fig3_node0c_falsifier_and_companion_summary.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig3_node0c_falsifier_and_companion_summary.png) Panel A):

| Subset | `n_cells` | `n_pass_ab_060` | `n_pass_ab_gm030_ord` | `n_pass_ab_gm060_ord` | Max `r_ab` (`unipolar / gt200 / pia0`) | Best Cell (`r_ab` / `r_gm`) |
|---|---|---|---|---|---|---|
| **`admissible_dendritic_324`** (`T != somatic`) | `324` | `4` | **`0`** | **`0`** | `+0.1673 / +0.3584 / +0.6850` | `(distal_apical, 8.0, 75.0, L5E_oi15rpy4, ref_pia_0um)`: `+0.6850 / +0.6053` |
| **`somatic_control_108`** (`T == somatic`) | `108` | `0` | `0` | `0` | `-0.1181 / -0.0286 / +0.1580` | `(somatic, 8.0, 75.0, L6E_51-2a, ref_pia_0um)`: `+0.1580 / +0.0775` |
| **`companion_admissible_27`** (all-layer `SST`) | `27` | `0` | — | — | `max = +0.5406` | `(basal, 15.0, ref_pia_0um)`: `+0.5406 / +0.3911` |
| **`companion_somatic_9`** (all-layer `SST`) | `9` | `0` | — | — | `max = +0.2388` | `(somatic, 8.0, ref_pia_0um)`: `+0.2388 / +0.0880` |

- **Why the 4 `Stage2:Ref r_ab >= 0.60` cells fail full joint falsification:** All 4 lie at the extreme boundary `(distal_apical, K=8.0 ms, Ra=75.0 Ohm*cm, ref_pia_0um)` (`L5E_mean`: `+0.6767 / +0.4291`; `L5E_j4a`: `+0.6825 / +0.3643`; `L5E_oi15rpy4`: `+0.6850 / +0.6053`; `L6E_51-2a`: `+0.6148 / +0.5183`). Even at `L5E_oi15rpy4` (which passes `r_ab >= 0.60`, `r_gm >= 0.60`, `Inv1–Inv3`, and `O38S pc_ref > 8 non-ramp`), **`A2 > Ref mid_gamma` FAILS** (`A2=False`), and `ref_pia_0um` is an idealized boundary reference (`unipolar_inf` max `+0.1673`, `ref_guide_tube_200um` max `+0.3584`). On `O38S:pc_ref`, `max_r_ab_admissible = +0.6525`.

---

## 4. Preserved Negative Results & Pre-Seal Epistemic Qualifications

1. **Factorial orthogonality $\neq$ physical independence:** `M` simultaneously modifies cable $A^{-1}$ and lead-field $L$; `T × M` (`0.1300`) and `T × R` (`0.0730`) capture this geometric coupling.
2. **DC conservation $\neq$ charge conservation:** $F(0)=1$ preserves integrated conductance $\int g(t)\,dt$, whereas actual synaptic charge depends on $E_r - V(t)$.
3. **Anatomical admissibility:** `somatic` SST targeting (`108` primary, `9` companion) was isolated as a mechanistic control (`max r_ab = +0.1580` / `+0.2388`).
4. **Selection vs. confirmation:** The 4 boundary `ref_pia_0um` cells (`K=8.0, Ra=75.0`) are exploratory observations across 324 candidates on frozen trajectories, not independent confirmation, and fail `A2 > Ref mid_gamma`.
5. **Preserved Negatives:** Under `unipolar_inf` (`max +0.1673`) and `ref_guide_tube_200um` (`max +0.3584`), **zero** passive operator cells reach `r_ab >= 0.60`.

---

## 5. Closure of Passive Forward-Model Investigation & Closed-Loop Priorities (**PROPOSAL ONLY — NOT AUTHORIZED**)

Per `Auth N0c` (§4–§5), **the passive forward-model investigation (`Node 0 -> Node 0b -> KTM -> Node 0c`) is now CLOSED within the tested passive-model space.** No further passive factorial sweeps are warranted, though this closure does not constitute a general impossibility theorem for passive reconstruction outside the tested design.

> **Hold Status:** `Auth C`, `PVE-KIN-2` execution, `EPH-2`, new spiking simulations, frozen `D8`, and the omission firewall remain **ON HOLD / UNCHANGED**.

1. **Priority 1 — Closed-Loop Superficial vs. Deep Alpha-Beta Drive & Dendritic Conductance Balance (`Auth C` / `GEOM-R2`):** Passive redistribution of `D_GABA_SST` alone cannot recover `r_ab >= 0.60` under `unipolar_inf` or `ref_guide_tube_200um` without extreme `pia_0um` + `K=8 ms` + `Ra=75` settings that break `A2 > Ref mid_gamma`. Closed-loop circuit experiments must test whether shifting endogenous `10–30 Hz` drive/E-I balance toward `L5E` (or reducing `S`/`M` superficial `10–30 Hz` current power) recovers deep dominance dynamically.
2. **Priority 2 — Closed-Loop `L5E` vs. `L23E` `SST` Kinetics & Apical-Return Coupling:** Node 0c shows strong `T × K` (`0.1568` on `r_gm`) and `T_all × R` (`0.2790` on companion `r_ab`). Closed-loop tests should evaluate whether `tau_sst` and `L23E`/`L5E` feedback interactions alter both `10–30 Hz` oscillation generation and laminar current distribution simultaneously.
3. **Priority 3 — Empirical Area-Specific Reference & `L4` Morphology Resolution:** Because `R_reference` accounts for `64.9%–71.6%` of `r_ab` variance, resolving `spectrolaminar_data.mat` / Mulvey preprocessing remains a prerequisite before final quantitative motif fitting.

---

## 6. Figures & Independent Scientific Review Receipts

- [fig1_node0c_anova_variance_decomposition.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig1_node0c_anova_variance_decomposition.png)
- [fig2_node0c_targeting_axial_morphology_heatmaps.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig2_node0c_targeting_axial_morphology_heatmaps.png)
- [fig3_node0c_falsifier_and_companion_summary.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0c_factorial/figures/fig3_node0c_falsifier_and_companion_summary.png)
- Independent review receipts:
  - **Node 0c Biophysical & Arithmetic Auditor (`75556cc5`):** `Verdict: ACCEPT` (after §1/§2 transcription update) — verified all §1–§3 numbers against `summary.json`, 3 PNG figures, and zero diff on frozen `D8`, Node 0, and Node 0b.
  - **Node 0c Adversarial Mechanistic & Statistical Critic (`420d787d`):** `Verdict: ACCEPT` (after §1/§2 transcription update) — verified all 4 pre-seal qualifications, unnormalized `higher_order_eta2`, `somatic` SST control isolation, partial vs. full recovery + ordering checks, sampling-unit separation, and §5 closure/proposal/hold boundaries.
