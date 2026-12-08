# Macaque Cortical Architecture, Discrepancy Audit & Prospective Theory (2026-12-08)

**Status:** `PROSPECTIVE_ANALYTICAL_ONLY / ZERO_NEW_SIMULATIONS / HELD`  
**Modules & Receipts:** [macaque_tensor.py](file:///mnt/d/repos/_jomission_clone_2/jomission/anatomy/macaque_tensor.py), [prospective_analysis.py](file:///mnt/d/repos/_jomission_clone_2/jomission/anatomy/prospective_analysis.py), [macaque_population_tensor.json](file:///mnt/d/repos/_jomission_clone_2/results/anatomy/macaque_population_tensor.json), [discrepancy_and_prospective_analysis.json](file:///mnt/d/repos/_jomission_clone_2/results/anatomy/discrepancy_and_prospective_analysis.json) (`4/4` tests passing in [test_macaque_architecture.py](file:///mnt/d/repos/_jomission_clone_2/tests/test_macaque_architecture.py)).

---

## 1. Area × Layer (`6L` + `S/M/D`) × Cell-Class Tensors & Epistemic Tags

Built across **18 canonical areas** (`V1, V2, V3d, V3v, V4, V4v, MT, MST, TEO, LIPd, LIPv, 8Ad, 8Av, 46d, 46v, F1, F2, F7`) plus **4 quarantined `CONFLICT_7A` candidates** (`PF, PFG, PG, Opt`):
- **`MEASURED_N3_POOLED` (`mmc5.xlsx`, CC BY 4.0):** 3-monkey pooled area neuronal compositions (`E, PV, SST, VIP_total, CHC, LAMP5, RELN`).
- **`MEASURED_N1_PORTAL` (`monkey_f001`, 119 sections):** 6-layer (`L1..L6`) `n_all` proportions, `SST/PVALB/PV_CHC/VIP/VIP_RELN` fractions, and Clopper-Pearson 95% counting-noise CIs (`between_animal_uncertainty = UNKNOWN_OPEN84`).
- **`DERIVED_HYBRID_N3_N1`:** 6-layer normalized neuronal simplex (`sum == 1.0`, area conservation residual `< 1e-12`), projecting `mmc5` `Glu` subclasses across `L2..L6` (`L1 = 0.0`) because direct cytoarchitectonic `Glu` per-layer counts await BSDC login (`OPEN-84`).
- **Missingness & Coverage:** Agranular `F1/F2/F7` keep `L4 = None` and `M = None` (never `0`); `V4` explicitly carries `portal_layer_coverage_ratio = 0.407` (`1.000` in the other 17 areas).

---

## 2. Factorized Architecture Separation

`FactorizedCorticalArchitecture` enforces six orthogonal slots with a runtime `assert_factorized()` guard:
1. `population` (`EMPIRICAL_CONSTRAINT`)
2. `connectivity` (`MODEL_ASSUMPTION`)
3. `synaptic_strength` (`MODEL_ASSUMPTION`)
4. `receptor_kinetics` (`MODEL_ASSUMPTION`)
5. `morphology_dipole` (`BIOPHYSICAL_STRUCTURE`)
6. `compartment_targeting` (`BIOPHYSICAL_STRUCTURE`)

---

## 3. Quantified Discrepancies vs. Existing Scaffolds

| Model Scaffold | Comparison Target | Mean L1 | Mean JS (bits) | Max Layer `E` Error | Key Discrepancy |
|---|---|---:|---:|---:|---|
| **JaxFNE `CANONICAL_6L`** | `V1` 6-layer simplex | 0.5242 | 0.1189 | 0.5000 | `L1` `50% E` vs `0%`; `L6` `0% PV`. |
| **JaxFNE `_SUITE2_V1_6L`** | `V1` 6-layer simplex | 1.0905 | 0.3682 | 0.8290 | `L1` `75% E`; `L4` `25% E`; `L6` `10% E / 50% VIP`. |
| **LANSA `caminos_stack.py`** | `V1` `S/M/D` `SST/PV` | — | — | 0.0369 (`84.21%` vs `87.90%`) | Prescribed `0.25/1.00/2.00` vs U-shaped `1.688/0.558/1.584` (`|\Delta \log_2| = 3.093`). |
| **Fixation Uniform `V1–V4–FEF`** | `V1 -> 8Ad -> 46d` | — | — | — | `8Ad` `CHC` is `3.87×` `V1` (`0.322%` vs `0.083%`); `E/I` drops `7.27 -> 5.20 -> 5.74`. |

---

## 4. Prospective Analytical Consequences (`ZERO_NEW_SIMULATIONS`)

1. **`H_CL1_T4` Spatial Current Organization Theorems (`Theorem T4-A & T4-B`):**
   - **Theorem T4-A (Invariance under population-ratio reweighting):** Sweeping the entire non-negative simplex $(w_S, w_M, w_D) \in \mathbb{R}_{\ge 0}^3$ over Stage 2B `p_S, p_M, p_D` profiles across all 4 arms and both references (`gt200`, `unipolar_inf`) yields a global upper bound of **`max r_ab = 0.2283 < 0.60`**. Therefore, `H_CL1_T4` is **not** a population-ratio sweep.
   - **Theorem T4-B (Spatial-current shift condition):** Across 1D electrostatic apical-basal dipole sweeps (`gt200`), `26` configurations pass ($r_{\alpha\beta} \ge 0.60, z_{\mathrm{pk}} \ge +0.20\text{ mm}$), requiring deep sink extension (`min_deep_sink_depth_mm = 0.20 mm`) and bounding superficial variance share (`max_allowable_gamma_S_to_D = 0.25`).
2. **Frequency-Selective Dendritic SST Admittance (`P-SST-1`):**
   - At baseline $g_{\mathrm{eff},0} = 10\text{ nS}$, Stage 2A's $\Delta g_{\mathrm{SST}} = 12.822\text{ nS}$ produces **`38.36%`** voltage/transfer attenuation at `20 Hz` ($\omega C_d = 12.57\text{ nS}$) versus **`7.16%`** at `80 Hz` ($\omega C_d = 50.27\text{ nS}$), a **`5.36×`** selectivity ratio, amplified in frontal `8Ad/46d` by `G1` L5 SST enrichment.
3. **Fixation Multi-Area Symmetry Corollary:**
   - Equipping `V1 -> V4 -> LIPd -> 8Ad -> 46d` with Chen 2023 empirical compositions preserves exact zero net radial force (`<= 1e-12`, `all_exact_zero = true`) under `Case 1` and `Case 3` for any memoryless policy $\pi(g(p))$.
