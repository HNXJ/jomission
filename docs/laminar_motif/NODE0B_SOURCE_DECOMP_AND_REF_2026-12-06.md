# Node 0b: Source-Resolved Spectral Decomposition & Empirical Reference Verification (2026-12-06)

> **Seal & Provenance:** Pre-execution seal [SEAL_NODE0B_SOURCE_DECOMP_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_NODE0B_SOURCE_DECOMP_2026-12-06.md) amended for per-process `/proc/self/status` `VmHWM` memory measurement at `2e5940baa7bd8ee24528de833037b5a4b53d6076`.
> **Hard Boundaries:** Zero new spiking simulations. Zero observation-operator optimization against motif `r`. Frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), **Auth C**, `PVE-KIN-2` execution, **`EPH-2`**, sealed [node0_replay/summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/summary.json), and the omission firewall remain unchanged.

---

## 1. Provenance, Controls (`C1–C5`) & Memory Receipts

All outputs in [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json) (`all_ok = true`, `wall_s = 54.02 s`) passed every pre-registered fail-closed gate:

| Gate / Check | Observed Receipt | Threshold | Status |
|---|---|---|---|
| **Cohort integrity** | `68` primary (`65` distinct SHA-256s; `t8b_ref == eph1_off` unpooled; `3` `e2x` at `n=1`) + `45` distinct `O38S` (`o38s_ref_s1`, `o38s_nc_s1` excluded) | Exact `K2` match, separate cohorts | **PASS** |
| **`C1` 6-block & within-module partition** | `c1_max_6block_err = 1.38e-15` | `< 1e-12` | **PASS** |
| **`C2` Kirchhoff & $K = K^{\text{syn}} + K^{\text{ret}}$** | `c2_max_kirchhoff_err = 3.92e-13`; `c2_max_syn_ret_split_rel_err = 0.0` | `< 1e-12` | **PASS** |
| **`C3` Common-mode & `pia0` contact 0** | `max(cm_errs) = 1.12e-13` (`csd_1d`); `pia0_contact0 = 8.62e-22` | `< 1e-12` / `< 1e-15` | **PASS** |
| **`C4` Synthetic factor controls** | `test_c4_synthetic_factor_isolation_positive_controls` | Exact recovery | **PASS** |
| **`C5` Sealed Node 0 parity** | `c5_max_node0_parity_err = 0.0` (`113` archives $\times$ `4` shared operators) | `< 1e-12` | **PASS** |
| **Streaming process RSS (`VmHWM`)** | `peak_rss_vmhwm_mb = 287.04 MB` (`inherited_ru_maxrss_mb = 7179.12 MB`) | `VmHWM < 1000.0 MB` | **PASS** |

---

## 2. Source-Resolved Laminar Power Budget (`Stage2:Ref`, `Stage2:A2`, `O38S:pc_ref`)

Under the locked **Primary Unipolar Hagen 2016** (`merge = 1`) operator ([fig1_node0b_source_power_budget.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig1_node0b_source_power_budget.png)):

1. **Input current amplitude & per-cell scaling (`Stage2:Ref`, `10–30 Hz`):** Total module mean squared current is `S = 9.35e12`, `M = 1.82e13`, `D = 1.60e13` ($\text{nA}^2$, `S < D < M`). Normalized by $N_{E,u}^2$ (`5785 : 3668 : 2547`), per-cell power increases monotonically with depth: `S = 2.79e5`, `M = 1.35e6`, `D = 2.47e6` (`8.8x` higher per cell in `D` than `S`). Across receptors, `SST` dominates `M` (`60.6%` of `M`) and `D` (`57.9%` of `D`), whereas `S` is split between `PV` (`41.4%`) and `SST` (`40.2%`). In `50–150 Hz`, `S` dominates (`1.41e12` vs `M = 6.64e11`, `D = 4.68e11`).
2. **Kernel Frobenius norms ($\|K_u\|_F$):** `S = 3.072e-5`, `M = 1.281e-5`, `D = 2.500e-5` (`S_GABA_SST = 2.980e-5`, `D_GABA_SST = 1.963e-5`, `D_GABA_PV = 1.547e-5`, `M_GABA_PV = 9.864e-6`, `M_GABA_SST = 8.161e-6`, `S_GABA_PV = 7.464e-6`, `AMPA <= 7.66e-7`).
3. **Exact 6-block probe power partition (`10–30 Hz`):**
   - `Stage2:Ref` (`n=10`): `P_S = 0.1731`, `P_M = 0.1116`, **`P_D = 0.4330`**, `P_SxM = 0.1231`, `P_SxD = 0.0431`, `P_MxD = 0.1161` (within-module `D_SST = 0.3441`, `S_SST = 0.1350`, `M_SST = 0.0869`).
   - `O38S:pc_ref` (`n=5`): `P_S = 0.1845`, `P_M = 0.1142`, **`P_D = 0.4260`**, `P_SxM = 0.1351`, `P_SxD = 0.0373`, `P_MxD = 0.1028`.
   - `Stage2:A2` (`n=10`): **`P_M = 0.3695`**, `P_D = 0.2552`, `P_S = 0.1559`, `P_SxM = 0.1115`, `P_SxD = 0.0324`, `P_MxD = 0.0755`.
4. **Why `r_ab = -0.6661` despite `P_D = 43.3%`:** `P_D` (`L5E`) carries the largest single share of `10–30 Hz` probe power, **but `L5E`'s extended apical dendrites project strong `10–30 Hz` return currents into superficial contacts (`z = -0.60` to `-0.50`)**, where they combine with `P_S` and `P_inter` (`28.2%`) to create a superficial peak exceeding deep contacts (`fig1` Panel A).
5. **Exact synaptic vs. return cancellation (`10–30 Hz`):** On `Stage2:Ref`, `P_syn / P_full = +5.641`, `P_ret / P_full = +4.468`, `P_interf / P_full = -9.109` (`O38S:pc_ref`: `+5.678`, `+4.565`, `-9.243`; `Stage2:A2`: `+20.336`, `+19.037`, `-38.373`). Monopolar synaptic and return fields cancel by `~90%` (`~97%` in `A2`), leaving a dipole residual dominated by soma-dendrite separation.

---

## 3. Five-Factor Counterfactual Separation (`F1–F5`)

> **Statistical Definitions:** `p_t` = two-sided paired `t`-test; `p_holm` = Holm-Bonferroni adjusted parametric paired-`t` across the 17 counterfactual/reference contrasts within each arm; `p_perm` = exact two-sided sign-flip permutation `p`-value (floor `0.0020` at $n=10$, `0.0625` at $n=5$). `Stage2:A2` denotes `Stage2:A2_tau3p0_rm` in [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json). Full 13-arm primary and 9-arm `O38S` results are in [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/summary.json) and [fig2_node0b_five_factor_isolation.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig2_node0b_five_factor_isolation.png).

| Factor / Counterfactual | `Stage2:Ref` (`n=10`) `r_ab` ($\Delta$, `p_perm` / `p_holm`) | `Stage2:Ref` `r_gm` ($\Delta$) | `Stage2:A2` (`n=10`) `r_ab` ($\Delta$) | `O38S:pc_ref` (`n=5`) `r_ab` ($\Delta$, `p_perm` / `p_holm`) | `O38S:pc_ref` `r_gm` ($\Delta$) |
|---|---|---|---|---|---|
| **`primary` (Locked Node 0)** | `-0.6661 ± 0.0236` | `+0.3768 ± 0.0111` | `-0.3811 ± 0.0199` | `-0.6862 ± 0.0147` | `+0.3760 ± 0.0053` |
| **`F1_equal_broadband_amp`** | `-0.6315` (`+0.0346`, `0.0020`/`2.85e-4`) | `+0.3675` (`-0.0093`) | `-0.4570` (`-0.0759`) | `-0.6548` (`+0.0314`, `0.0625`/`7.73e-2`) | `+0.3672` (`-0.0088`) |
| **`F1_per_cell_norm`** | `-0.4836` (`+0.1825`, `0.0020`/`4.91e-11`) | `+0.3364` (`-0.0404`) | `-0.3157` (`+0.0654`) | `-0.5069` (`+0.1793`, `0.0625`/`3.51e-5`) | `+0.3431` (`-0.0329`) |
| **`F2_flat_spectral_shape`** | `-0.7211` (`-0.0550`, `0.0020`/`1.13e-6`) | `+0.3287` (`-0.0481`) | `-0.2572` (`+0.1239`) | `-0.7263` (`-0.0401`, `0.0625`/`4.60e-3`) | `+0.3284` (`-0.0476`) |
| **`F2_equal_band_amp`** | `-0.7110` (`-0.0449`, `0.0020`/`1.98e-4`) | `+0.3682` (`-0.0086`) | `-0.4352` (`-0.0541`) | `-0.7228` (`-0.0365`, `0.0625`/`6.99e-2`) | `+0.3739` (`-0.0021`) |
| **`F3_equal_kernel_norm`** | `-0.6689` (`-0.0028`, `0.2852`/`5.52e-1`) | `+0.3870` (`+0.0102`) | `-0.1586` (`+0.2225`) | `-0.6820` (`+0.0043`, `0.3750`/`4.14e-1`) | `+0.3957` (`+0.0197`) |
| **`F3_equal_radius`** | `-0.7276` (`-0.0615`, `0.0020`/`1.92e-7`) | `+0.3115` (`-0.0653`) | `-0.6349` (`-0.2538`) | `-0.7369` (`-0.0507`, `0.0625`/`2.91e-4`) | `+0.3103` (`-0.0657`) |
| **`F3_uniform_l5e_morph`** | **`-0.1383`** (`+0.5278`, `0.0020`/`2.99e-11`) | `+0.4068` (`+0.0300`) | `-0.0002` (`+0.3809`) | **`-0.1398`** (`+0.5464`, `0.0625`/`6.03e-7`) | `+0.4226` (`+0.0466`) |
| **`F3_uniform_l23e_morph`** | **`+0.0562`** (`+0.7223`, `0.0020`/`5.98e-16`) | `+0.4724` (`+0.0956`) | `+0.0335` (`+0.4146`) | **`+0.0540`** (`+0.7402`, `0.0625`/`2.17e-7`) | `+0.4780` (`+0.1020`) |
| **`F4_dc_return`** | `-0.6622` (`+0.0038`, `0.3535`/`5.52e-1`) | **`+0.0777`** (`-0.2991`) | `-0.4844` (`-0.1033`) | `-0.6801` (`+0.0061`, `0.1250`/`2.00e-1`) | **`+0.0797`** (`-0.2963`) |
| **`F5_diag_only`** | `-0.6918` (`-0.0257`, `0.0020`/`1.68e-5`) | `+0.4102` (`+0.0334`) | `-0.4178` (`-0.0367`) | `-0.7120` (`-0.0257`, `0.0625`/`1.86e-2`) | `+0.4083` (`+0.0323`) |
| **`F5_no_inter`** | `-0.5722` (`+0.0939`, `0.0020`/`5.54e-11`) | `+0.3860` (`+0.0092`) | `-0.2396` (`+0.1415`) | `-0.6043` (`+0.0819`, `0.0625`/`1.05e-3`) | `+0.3831` (`+0.0071`) |
| **`F5_no_within`** | `-0.7472` (`-0.0811`, `0.0020`/`3.61e-8`) | `+0.3968` (`+0.0200`) | `-0.5200` (`-0.1388`) | `-0.7628` (`-0.0766`, `0.0625`/`5.84e-5`) | `+0.3976` (`+0.0216`) |

**Factor Hierarchy & Residual Coupling Qualifications on `Stage2:Ref` & `O38S:pc_ref`:**
1. **Dominant Factor — `F3` Layer-Specific Morphology / Dipole Geometry (`+0.5278` to `+0.7402` on `r_ab`):** Replacing layer-specific morphologies with uniform `L5E` or `L23E` morphology produces the largest `r_ab` shift across both cohorts (`Stage2:Ref`: `+0.5278`, `+0.7223`; `O38S:pc_ref`: `+0.5464`, `+0.7402`), whereas equalizing scalar $\|K_u\|_F$ alone (`F3_equal_kernel_norm`) has virtually zero effect (`-0.0028` / `+0.0043`). **Residual-coupling qualification:** `F3_uniform_l5e_morph` and `F3_uniform_l23e_morph` are *bundled morphological counterfactuals* that simultaneously alter spatial dipole profile, module kernel Frobenius norms $\|K_u\|_F$, and cell-type-specific synapse weights (`_hagen_synapse_weights` for `"L5E"` vs `"L23E"`); additionally, `F3_uniform_l5e_morph` rigidly shifted to `soma_z["S"]` places `L5E` apical dendrites above pia (`z < 0 um`, outside the probe span) under `boundary_mode="infinite"`. Similarly, `F3_equal_radius` (`R = 150.0 um`) alters both radial spread and $\|K_u\|_F$ (explaining why `F3_equal_kernel_norm` shifts `Stage2:A2_tau3p0_rm` by `+0.2225` while `F3_equal_radius` shifts it by `-0.2538`). Thus **dipole spatial profile** (superficial apical projection of `L5E` and `L23E`), not scalar kernel norm, drives negative `r_ab` in `Stage2:Ref` and `O38S:pc_ref`.
2. **Secondary Factors — `F1` Per-Cell Density & `F5` Inter-Module Cross-Spectra (`+0.08` to `+0.18` on `r_ab`):** Removing $N_E$ count asymmetry (`F1_per_cell_norm`: `+0.1825`) or inter-module coherence (`F5_no_inter`: `+0.0939`) shifts `r_ab` positively, while equalizing broadband/band power (`F1_equal_broadband_amp`: `+0.0346`, `F2_equal_band_amp`: `-0.0449`) or flattening spectral shape (`F2_flat_spectral_shape`: `-0.0550`) leaves `r_ab <= -0.48`. Note that on `Stage2:A2` (`P_M = 37.0%`), `F3_equal_kernel_norm` (`+0.2225`) and `F3_equal_radius` (`-0.2538`) are larger because `M` (`R = 124.1 um`) dominates `A2`.
3. **Frequency-Dependent Return Currents (`F4_dc_return`):** Negligible on `10–30 Hz` `r_ab` (`+0.0038`, `p_perm = 0.3535`), but **critical for `50–150 Hz` `r_gm`** (`-0.2991` on `Stage2:Ref`, `-0.2963` on `O38S:pc_ref`) via capacitive low-pass attenuation of dendritic return currents.

---

## 4. Independent Empirical Recording-Reference Verification (Zero Operator Optimization)

1. **Primary-Source Audit (`PMC10917659`, Mendoza-Halliday et al. 2024, *Nature Neuroscience* 27:547–560):**
   - Macaque Studies 1 & 2 (`Par55`, monkeys Se, Lu, Sh, St, Bo): *"For all monkeys, the recording reference was the reinforcement tube, which made metallic contact with the entire length of the probe (total probe length from connector to tip ranged between 70 mm and 120 mm)."*
   - Reference identity & bipolar/CSD contrast (`Extended Data Fig. 9` & `Par43`): *"Relative power maps were computed on a unipolar LFP referenced to an outer guide tube (as in Figs. 1–3)... In contrast to the unipolar spectrolaminar maps, the bipolar and CSD spectrolaminar maps contained less features and peak relative power occurred in the superficial layers across frequencies."* `Par43` explicitly notes *"the unipolar LFP referenced to the top of cortex"* and cites Sanchez-Todo et al. (`[CR47/CR48]`) on deep-layer pyramidal apical dendrites receiving superficial synaptic inputs.
   - Marmoset Neuropixels (`Sec21`): re-referenced to *"LFP contacts outside of cortex"*. Human Neuropixels (`Par66`): *"Needle electrodes located in muscle tissue nearby (scalp) served as ground and recording reference."*
   - **Provenance Boundary:** `spectrolaminar_data.mat` (`Mulvey et al. 2024/2026`, `LANSA_Analysis_Pipeline.m`, imported into `lansa_lfp_Y.json`) is absent from checkout and bioRxiv XML (`2024.03.27.587084.source.xml`) is Cloudflare-gated; any area-specific override outside `PMC10917659` is **`UNKNOWN`**.
2. **Physical Reference Diagnostics (Non-Selected, [fig3_node0b_empirical_reference_verification.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig3_node0b_empirical_reference_verification.png)):**

| Reference Operator | `Stage2:Ref` (`n=10`) `r_ab` / `r_gm` | `Stage2:A2` (`n=10`) `r_ab` / `r_gm` | `O38S:pc_ref` (`n=5`) `r_ab` / `r_gm` | `T8B:drev` (`n=3`) `r_ab` / `r_gm` |
|---|---|---|---|---|
| `primary` (`unipolar_inf`) | `-0.6661 / +0.3768` | `-0.3811 / +0.2744` | `-0.6862 / +0.3760` | `-0.3929 / +0.2950` |
| `ref_pia_0um` ($\phi(z) - \phi(0\,\mu\text{m})$) | **`+0.3261 / +0.4995`** | `+0.2314 / +0.2768` | **`+0.2860 / +0.5002`** | `+0.6953 / +0.5275` |
| `ref_guide_tube_200um` ($\phi(z) - \phi(-200\,\mu\text{m})$) | `-0.2668 / +0.5078` | `-0.1141 / +0.2757` | `-0.3041 / +0.5079` | `+0.2151 / +0.5255` |
| `ref_car` | `-0.6941 / +0.3027` | `-0.4329 / +0.2769` | `-0.7083 / +0.3011` | `-0.4933 / +0.1997` |
| `ref_bipolar` | `-0.3855 / +0.3367` | `-0.0488 / +0.3367` | `-0.4012 / +0.3340` | `-0.1040 / -0.0112` |
| `ref_csd_1d` | `-0.0797 / +0.3695` | `+0.0393 / +0.3439` | `-0.0937 / +0.3712` | `+0.0749 / -0.0538` |

   Subtracting a top-of-cortex/pia reference (`ref_pia_0um`, `ref_guide_tube_200um`) produces the largest positive reference shift on `Stage2:Ref` (`+0.9921` and `+0.3993` on `r_ab`; `+0.1227` and `+0.1310` on `r_gm`) by cancelling superficial apical return power, whereas `ref_car` worsens both metrics. **No physical reference passes `r_ab >= 0.6` and `r_gm >= 0.6` on `Stage2:Ref` or `O38S:pc_ref`**, confirming that the remaining gap is **jointly** biophysical/morphological and circuit-dynamical, not a pure reference artifact.

---

## 5. Minimal Falsifiable Mechanistic Hypotheses (**PROPOSAL ONLY — NOT AUTHORIZED FOR EXECUTION**)

> **Hold Status:** `Auth C`, `PVE-KIN-2` execution, `EPH-2`, new spiking simulations, `D8`, and the omission firewall remain **ON HOLD / UNCHANGED**.

1. **`H1` — Superficial Apical Return Cancellation & Top-of-Cortex Reference Coupling:**
   - *Observed bottleneck:* `L5E` (`P_D = 43.3%`) generates a superficial `10–30 Hz` apical return lobe (`z = -0.60` to `-0.50`) that stacks with `P_S` and `P_inter`, driving `r_ab = -0.6661` under `unipolar_inf`, while `ref_pia_0um` lifts `r_ab` by `+0.9921` (`r_gm = +0.500`).
   - *Falsifiable prediction:* In a 3D macaque-scaled morphology with realistic `L5E` apical-tuft/basal synapse partitioning (`GEOM-R2`) evaluated under a verified top-of-cortex/guide-tube reference, reducing superficial `L5E` apical `SST`/`PV` return projection or shifting `L5E` alpha-beta drive toward somatic/basal compartments will lower superficial `10–30 Hz` relative power without collapsing `r_gm`.
   - *Minimal discriminating test:* Zero-sim kernel sensitivity / `GEOM-R2` compartment-placement check comparing `L5E` basal-only vs. apical-tuft `10–30 Hz` input under `ref_pia_0um` / `ref_guide_tube_200um`.
2. **`H2` — Superficial vs. Deep Alpha-Beta Drive Balance (Conditional):**
   - *Observed bottleneck:* Even with `P_D = 43.3%`, `S` (`P_S = 17.3%`) + `M` (`11.2%`) + `P_inter` (`28.2%`) provide `56.7%` of `10–30 Hz` power (`F5_no_inter` lifts `r_ab` by `+0.0939`; `F1_per_cell_norm` by `+0.1825`).
   - *Falsifiable prediction:* Deep/superficial gain balance is conditional and insufficient as an isolated gain change: raising deep `L5E` `10–30 Hz` drive relative to `L23E` (e.g., to a candidate intervention level such as `P_D / P_S > 4`, which is not an independently derived physiological boundary) lifts `r_ab` only if `L5E` superficial apical return does not grow proportionally.
   - *Minimal discriminating test:* Compare `P_D / P_S` and `z`-profile slope (`r_ab`) across existing `GEOM-R2` / `Auth C` parameterizations before any new spiking campaign.
3. **`H3` — `L4` & `L23E` Morphological Dipole Orientation (`r_gm` Sensitivity):**
   - *Observed bottleneck:* `F4_dc_return` drops `r_gm` by `-0.2991` (`+0.3768 -> +0.0777`), while `F3_uniform_l23e_morph` (`+0.4724`) and Node 0's `morph_l4_stellate` (`+0.6348`) lift `r_gm`. **Qualification:** `F4_dc_return` demonstrates forward-model sensitivity to the return-current approximation, not that capacitive return currents dominate biological gamma organization.
   - *Falsifiable prediction:* Within the forward model, `50–150 Hz` `r_gm` depends on frequency-dependent capacitive return attenuation and `L4E` stellate vs. pyramidal dipole asymmetry rather than `10–30 Hz` inter-areal feedback.
   - *Minimal discriminating test:* Separate `L4E` stellate/pyramidal mixture under `ref_guide_tube_200um` (zero spiking simulations).

> **Epistemic & Test-Coverage Qualifications:**
> - *Mechanistic causality:* Frozen-trajectory replay establishes forward-model sensitivity, not closed-loop dynamical dependence (`oscillation generation != spatial current organization != extracellular spectral expression`).
> - *Herrera test independence:* [test_lansa_herrera_spike_compare.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_lansa_herrera_spike_compare.py) passes (`2 passed in 0.29s`) under `python -m pytest` (which adds the repository root to `sys.path`); its earlier collection error occurred only under standalone `pytest` without repo root on `PYTHONPATH` because `scripts/` has no `__init__.py` — completely independent of Node 0b.

---

## 6. Figures & Independent Scientific Review Receipts

- [fig1_node0b_source_power_budget.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig1_node0b_source_power_budget.png)
- [fig2_node0b_five_factor_isolation.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig2_node0b_five_factor_isolation.png)
- [fig3_node0b_empirical_reference_verification.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0b_source_decomp/figures/fig3_node0b_empirical_reference_verification.png)
- Independent review receipts:
  - **Node 0b Biophysical & Arithmetic Auditor (`3a32f1e4`):** `Verdict: ACCEPT` — verified all §1–§4 arithmetic against `summary.json`, Node 0 `NODE0_EVIDENCE_PACKET_2026-12-06.md` reconciliations (`VmHWM`, stat labels, `CAR` wording), verbatim `PMC10917659` quotes, 3 PNG figures, and zero diff on `paper/jomission_lansa/` and `results/lansa_nulls/node0_replay/`.
  - **Node 0b Adversarial Mechanistic & Statistical Critic (`fdb38918`):** `Verdict: ACCEPT` (after §3 `F3` residual-coupling qualification) — verified sampling-unit separation, statistical definitions, non-selected reference verification, `UNKNOWN` provenance boundary, and falsifiability/hold compliance of `H1–H3`.
