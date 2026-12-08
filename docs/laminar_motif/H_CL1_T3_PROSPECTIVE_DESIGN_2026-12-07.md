# `H_CL1_T3` Prospective Mechanistic Design: Compartment-Specific FF/FB Communication (2026-12-07)

**Status:** `PROSPECTIVE_DESIGN_AWAITING_AUTHORIZATION / DO_NOT_EXECUTE`  
**Node 0–Tier 2 Closure:** Formally closes `Node 0 → CL1 Tier 2` (`jomission@dev@b0d02d31`, `ocma@dev@dc16d603`, OCMA adoption `ocma@dev@fe1d4787`). All primary negative outcomes (`CL1_T2_NULL_OR_UNREPLICATED`, `0` recovery cells, `0/4` Holm-replicated interactions, `I_burst_duty = 0.0` at `6 SD` floor) and the **noncausal** qualification of the `(I_dyn, H_expr)` Shapley decomposition (`physically_separable_causal_claim = false`) are preserved verbatim.  
**Active Holds Preserved:** `Auth C`, `PVE-KIN-2`, `EPH-2`, `D8`, omission firewall, `JaxFNE v0.5.13` release stop, `G-0` freeze, and no `Ca²⁺`/bAP expansion.

---

## 1. Analytical Grounding (`scripts/lansa_cl1_t3_analytical.py`)

**Receipt:** `results/lansa_nulls/cl1_tier3_prep/analytical_predictions.json` (`gates.all_ok = true`), **Figure:** `results/viz/lansa_cl1_tier3/fig1_h_cl1_t3_analytical_predictions.png` (`fig1_text_overlaps = 0`).

1. **2-Compartment Admittance & Dipole Polarity (`C_s = C_d = 100 pF`, `g_{L,s} = g_{L,d} = 5 nS`, `g_c = 20 nS`):**
   - Exact reciprocity (`max |Z_sd - Z_ds| = 1.432e-14 MOhm`).
   - Under `Q00` Confirmation conductances (`g_s = 33.07 nS`, `g_d = 49.01 nS`), `f_c = 109.83 Hz`, `rho_sd(15 Hz) = 0.287`, `rho_sd(80 Hz) = 0.234`. Under `Q01` (`g_s = 43.95 nS`, `g_d = 7.80 nS`), `f_c = 44.24 Hz`, `rho_sd(15 Hz) = 0.681`, `rho_sd(80 Hz) = 0.348`.
   - **Dipole polarity flip:** Matched `AMPA` injection at soma (`FF`) vs dendrite (`FB`) flips axial dipole polarity by **`174.98 deg`** at `15 Hz` (`169.07 deg` at `80 Hz`) in `Q00` (`141.71 deg` / `147.66 deg` in `Q01`).
2. **JaxFNE Mazzoni `M3` Cable Modal Reduction (`mazzoni2015_api.py`):**
   - Uniform charging mode `u_0` has residue norm `5.275e-18` (`S-GT1a`) and `1.231e-18` (`S-GT1b`). `K = 3` physical cable modes capture **`97.81%`** (`S-GT1a`) and **`97.44%`** (`S-GT1b`) of exact `H_2` energy.
3. **JaxFNE Mejias 3-Layer Directional Pole–Residue (`mejias2016_api.py`, `8` corners `A × B × C`):**
   - All `8` corners are stable (`max Re(lambda) = -51.67` to `-50.58 s^-1`), with `S` gamma (`~46.0 Hz`), `M` beta (`~18.0 Hz`), and `D` alpha (`~7.3 Hz`) modes.
   - Moving `FF` (`M -> S`) from dendrite (`A0`) to soma (`A1`) increases `DAI_{M->S}` (`50–100 Hz`) from `+0.740` to **`+0.974`** (`A0_B0_C0 -> A1_B0_C0`) and shields `FF` communication from `SST` dendritic shunting (`A0_B0_C1` `+0.565` vs `A1_B0_C1` **`+0.973`**).
   - Moving `FB` (`D -> S/M`) to dendrite (`B1`) reduces `D -> S` alpha–beta dominance (`+0.986 -> +0.859` at `C0`; `+0.946 -> +0.336` with `C1`).
   - **Generation vs expression (`A1_B1_C0`):** On the identical `46.03 Hz` gamma pole, orthogonal readout suppresses residue norm from `0.3191` to `9.722e-15` without altering any pole.

---

## 2. Factor Separation, Anatomical Constraints & Four-Mechanism Readouts

Do **not** bundle `FF/FB` routing with `SST` drive. Separate three factors with matched synaptic conductances:

| Factor | Baseline (`0`) | Intervention (`1`) | Anatomical vs Computational Qualification |
|---|---|---|---|
| **A: `FF` routing** | Existing `dend` (`AMPA` `1`) | **Somatic** (`M->S`, `M->D` `AMPA` `-> soma`) | Anatomically grounded (`L4 -> L2/3` perisomatic/proximal `FF` via `caminos_stack` `S<->M<->D`). |
| **B: `FB` routing** | Existing `soma` control (`AMPA` `0`) | **Dendritic** (`D->M`, `S->M` `AMPA` `-> dendrite`) | **Computational intervention** in `caminos_stack` (`M` acts as intermediate hub; direct `D->S` is absent unless explicitly added). |
| **C: `SST` balance** | Existing `D0` `SST` balance | Qualified `S/D` `SST` contrast (`> ±20 pA`) | Perturbation of `S/D` `SOM` drive; must be calibrated so `SOM` rates shift without runaway `E` rate collapse. |

**Four Required Mechanisms & Readouts (never collapse into one scalar):**
1. **Oscillation generation:** Population spike spectra (`10–30 Hz` & `50–150 Hz` DPSS power per module `S/M/D`), firing rates, and realized synaptic charge `I_syn`.
2. **Directional communication:** Perturbation-response transfer functions & directional asymmetry (`DAI_{M->S}(50–150 Hz)` vs `DAI_{D->S/M}(10–30 Hz)`).
3. **Compartmental integration:** Somatic/dendritic voltages (`V_s`, `V_d`), compartment-resolved `-Cov(g, V)`, realized `|Z_sd(omega)|`, and `I_ax_solved` vs `I_ax_raw`.
4. **Extracellular expression:** Reference-matched forward LFP (`gt200` & `unipolar_inf`) via both locked `Hagen 2016` `H_psi` and endogenous `I_ax_solved` dipole projection (`r_ab`, `r_gm`, `P_D/P_S`).

---

## 3. Explicit Falsifiers & Smallest Informative Staged Design

- **Falsifier F1 (`FF` communication):** Under `A1` vs `A0` (holding `B0, C0` fixed), if `DAI_{M->S}(50–150 Hz)` fails to increase across independent Discovery/Confirmation splits, somatic `FF` compartmental routing does not enhance ascending gamma communication.
- **Falsifier F2 (`FB` dipole expression):** Under `B1` vs `B0`, if `I_ax_solved` phase/polarity and `P_D/P_S` fail to shift in the predicted direction (`~140–175 deg` dipole contrast), dendritic `FB` routing does not alter extracellular expression independently of `FF`.
- **Falsifier F3 (Non-artifactual dynamics):** Any `r_ab` / `DAI` shift must be accompanied by realized `I_syn` and `V_s/V_d` shifts and survive matched-conductance controls.

**Smallest Informative Design & Matched Controls (Staged, Awaiting Authorization):**
- **Matched controls & negative controls:** Preserve matched total synaptic conductance across routing arms, include a `g_c = 0` decoupling control and swapped `FF/FB` routing negative control, and verify `phase_b_consumer_parity.json` (`JaxFNE` `gL_exp_nS` prose reconciliation + OCMA stiff-coupling `I_ax_solved` fix) before final Phase B migration.
- **Stage 1 (Minimal Single-Factor `FF` Pilot, `16` runs = `2` arms `A0_B0_C0` vs `A1_B0_C0` × `8` paired seeds):** Tests Factor A (`FF -> soma`) cleanly before committing to a `2×2×2` factorial. Only if Stage 1 passes pre-registered `F1`–`F3` criteria and `JaxFNE` Phase B finishes `gL_exp_nS` / stiff-coupling reconciliation would a Stage 2 `A × B × C` factorial be proposed.
