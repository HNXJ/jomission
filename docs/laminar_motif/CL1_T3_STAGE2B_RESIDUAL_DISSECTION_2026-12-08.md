# `H_CL1_T3` Stage 2B Zero-Simulation Residual Dissection & `H_CL1_T4` Candidate (2026-12-08)

**Status:** `ZERO_SIMULATION_RESIDUAL_DISSECTION_COMPLETE` (reuses `32` existing `8.0 s` trajectories; `zero_new_simulations = true`; all holds preserved).  
**Driver & Receipt:** [lansa_cl1_t3_stage2b_residuals.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_t3_stage2b_residuals.py), [stage2b_residuals_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier3_stage2b_residuals/stage2b_residuals_summary.json) (`gates.all_ok = true`).  
**Diagnostic Figure:** [fig3_stage2b_residual_dissection.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier3_stage2b/fig3_stage2b_residual_dissection.png).

---

## 1. Part A — Why `M_E` `I_ax` Did Not Invert in `B_soma` (`OBSERVED` + `DERIVED`)

Using the exact 2-compartment passive admittance transfer functions $H_{\mathrm{soma}}(\omega) = -g_c y_d(\omega)/\Delta(\omega)$ and $H_{\mathrm{dend}}(\omega) = +g_c y_s(\omega)/\Delta(\omega)$ (verified on a synthetic 2-comp ODE at `max_rel_err < 1e-12`), each `M_E` synaptic channel's `10–30 Hz` causal contribution $C_c(f) = H_{\mathrm{comp}}(f)\,T_{I_c \leftarrow r_S}(f)$ was projected onto the observed `T_{Iax,M <- r_S}(f)` vector (`pA/Hz`):

| Arm | `\|T_obs\|` | `AMPA_soma` | `AMPA_dend` | `GABA_PV_soma` | `GABA_SST_dend` | `Active_residual` |
|---|---|---|---|---|---|---|
| **`A0_Bsoma_C0`** | `389,835` | **`-77,351`** | **`+792,254`** | `+271,271` | `-609,904` | **`+403,400`** |
| **`A0_B0_C0`** (`B_dend`) | `291,480` | `0` | `+116,999` | `+130,161` | `+34,903` | `+300,896` |
| **`A1_Bsoma_C0`** | `34,387` | **`-38,102`** | **`+79,009`** | `+44,588` | `-61,736` | **`+45,016`** |
| **`A1_B0_C0`** (`B_dend`) | `98,712` | `0` | `+105,549` | `+59,802` | `-62,382` | `+94,456` |

- **Finding (`DERIVED`):** Somatic `FB` routing (`B_soma`) **does** inject the predicted negative axial-current projection via `AMPA_soma` (`-77,351 pA/Hz` in `A0`, `p_perm_exact = 0.0078125`; `-38,102 pA/Hz` in `A1`, `8/8` negative, `p_t = 3.39e-4`). However, in `A0_Bsoma_C0` it is overwhelmed by `10.2×` larger positive `AMPA_dend` (`+792,254 pA/Hz`, `+675,256` over `B_dend`, `p = 0.0078125`), `GABA_PV_soma` (`+271,271 pA/Hz`), and the active spike/reset residual (`+403,400 pA/Hz`). In `A1_Bsoma_C0`, `AMPA_dend` (`+79,009`), `GABA_PV_soma` (`+44,588`), and `active_residual` (`+45,016`) likewise cancel `AMPA_soma` (`-38,102`).

---

## 2. Part B — Why `12-ch` Forward LFP `r_ab` Stays Negative (`OBSERVED` + `DESCRIPTIVE / NONCAUSAL`)

Algebraic decomposition `p_full = p_S + p_M + p_D + p_inter` closes to `max_rel_err = 5.45e-16 < 1e-12` across all `32` runs (`10–30 Hz`). In `12-ch ref_guide_tube_200um` (where empirical `PROTO_ab` peaks deep at `z_pk = +0.30 mm`):

| Arm | `r_full` | `r_S` (`z_pk`) | `r_M` (`z_pk`) | `r_D` (`z_pk`) | `S / M / D` Power Share | `max r_ab` (`w >= 0` `DESCRIPTIVE / NONCAUSAL`) |
|---|---|---|---|---|---|---|
| **`A0_Bsoma_C0`** | `-0.5460` | `-0.6426` (`-0.30`) | `-0.3035` (`-0.10`) | `+0.1160` (`+0.10`) | `59.6% / 19.7% / 20.7%` | **`+0.1160`** (`w = [0, 0, 1]`, `< 0.60`) |
| **`A0_B0_C0`** | `-0.4977` | `-0.6767` (`-0.45`) | `-0.0569` (`-0.10`) | `+0.1284` (`+0.10`) | `53.0% / 20.7% / 26.2%` | **`+0.1284`** (`w = [0, 0, 1]`, `< 0.60`) |
| **`A1_Bsoma_C0`** | `-0.5580` | `-0.5911` (`-0.35`) | `-0.5747` (`-0.40`) | `+0.2186` (`+0.10`) | `82.8% / 4.8% / 12.4%` | **`+0.2186`** (`w = [0, 0, 1]`, `< 0.60`) |
| **`A1_B0_C0`** | `-0.5778` | `-0.6091` (`-0.35`) | `-0.1572` (`-0.10`) | `+0.1263` (`+0.10`) | `86.0% / 5.7% / 8.3%` | **`+0.1263`** (`w = [0, 0, 1]`, `< 0.60`) |

- **Finding (`OBSERVED` + `DESCRIPTIVE / NONCAUSAL`):** Two distinct defects block `r_ab >= 0.60`: (1) Layer `S` contributes `53.0%–86.0%` of diagonal `10–30 Hz` power with superficial peak `-0.30 to -0.45 mm` (`r_S = -0.59 to -0.68`); and (2) **even setting `w_S = 0, w_M = 0, w_D = 1.0` (`100%` Layer `D`), `max r_ab` never exceeds `+0.2186`** (`unipolar_inf` stays `<= -0.0694`) because Layer `D`'s own `kernels_12` template peaks at **`+0.10 mm`** rather than the empirical **`+0.30 mm`** deep alpha–beta peak.

---

## 3. Derived Candidate `H_CL1_T4` (`PROSPECTIVE / DO_NOT_EXECUTE`)

- **Core Conclusion:** Neither `S/M/D` rate/power re-weighting nor inter-laminar `FF/FB` routing can recover empirical `r_ab >= 0.60` under the current `D0` `kernels_12` geometry, because Layer `D` itself peaks at `+0.10 mm` instead of `+0.30 mm`.
- **Candidate `H_CL1_T4` Hypothesis:** Extending `D`-layer `L5/L6` dipole span / deep sink–source placement toward `+0.30 mm` (e.g., anatomically grounded `L5/L6` pyramidal basal-vs-apical dipole depth separation in `kernels_12`, rather than tuning `S/M/D` routing or firing rates) is required before any network-level `r_ab` recovery can be achieved. Any `H_CL1_T4` execution requires separate owner authorization and pre-execution seal.
