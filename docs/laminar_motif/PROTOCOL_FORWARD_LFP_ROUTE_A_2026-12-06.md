# Population-Kernel Forward-LFP Replay Protocol (`Route A`, 2026-12-06)

> **Status:** `DRAFT — NOT SEALED — NO SIMULATION AUTHORIZED`. Simulation hold remains active. Tests whether existing LANSA spectrolaminar conclusions (`T8B`, `PVE-KIN-1b`, `EPH-1 off`) survive a biophysically grounded forward-LFP observation model (**Hagen et al., 2016**; **Rimehaug et al., 2023**) using saved `0.1 ms` population archives (`zero` new spiking simulations).

---

## 1. Saved Inputs & Physical Unit Conversion

Verified directly on `outputs/pve_kin_1b_stage2/pve_kin1b_s2_Ref_s11.json` and `results/laminar_e2/t8b_ref_n4000_s1_T8.json` (`dt_ms = 0.1` ms = `10 kHz` sampling, `T_s = 8.0` s = `80,000` steps, `2.0` s initial discard $\to$ `6.0` s scored):
- **Primary input (`g_nS.npy`, `[80000, C]`, `float32`, units: `nS`):** Population-summed recurrent synaptic conductances onto each module's `E` cells. The reader **must** parse `rec["g_columns"]`, `rec["g_reversal_mV"]`, and `rec["g_tau_ms"]` dynamically:
  - In `T8B` (`15`), `EPH-1 off` (`10`), `Stage 2 Ref` (`10`), and `Stage 2 W1` (`10`), `C = 9` (`(u, ampa)`, `(u, gaba)`, `(u, gaba_sst)` for `u in {S, M, D}`; `E_r = [0.0, -80.0, -80.0]` mV; `tau = [2.0, 8.0, 15.0]` ms).
  - In all `20` `Stage 2 A1/A2` runs (`outputs/pve_kin_1b_stage2/pve_kin1b_s2_{A1_tau4p5_Q40,A2_tau3p0_rm}_s{11..20}`), `C = 12` (`g_nS.npy` shape `(80000, 12)`), adding `(u, gaba_pve)` at `E_r = -80.0` mV and `tau = 4.5 / 3.0` ms (`caminos_stack.py:365-391`). Grouping `(u, gaba)` and `(u, gaba_pve)` into perisomatic `GABA_PV` yields the unified 9-channel basis `{S, M, D} x {AMPA, GABA_PV, GABA_SST}` across all 65 runs.
  Converted to inward-positive transmembrane synaptic currents in `pA` at fixed `V_ref = -65.0` mV (matching `eph1.py:6-7`, opposite sign to `e2_csd.py:6,64` outward-positive `V_ref - E_r`):
  $$I_i(t) = g_i(t)\,(E_{r(i)} - V_\text{ref}) \quad [\text{pA}], \qquad i \in \{1,\dots,9\} \text{ (after receptor grouping)}.$$
- **Secondary cross-check input (`counts.npy`, `[80000, 9]`, `int32`):** Full population spike counts per `0.1 ms` step for `{S,M,D}_{E,PV,SOM}`, used for rate-kernel cross-check (`H_{YX}` convolved with presynaptic rates) against the direct `g_nS` current-kernel route.

---

## 2. Morphology, Synaptic Placement, Conductivity & Probe Geometry

- **Morphological templates (3-layer macaque pyramidal dipoles; closed-field interneurons excluded per Hagen et al., 2016):**
  - `S` (`z_soma = -0.4` / `+700 um` rel. L4): L2/3 pyramidal template (basal + oblique + short apical arbor).
  - `M` (`z_soma = 0.0` / `0 um`): **two-template sensitivity bracket** — (i) L4 star pyramidal (asymmetric apical dendrite, open field) vs. (ii) quasi-closed-field L4 spiny stellate (near-symmetric arbor, testing whether L4 geometry suppresses mid-depth LFP).
  - `D` (`z_soma = +0.3` / `-525 um`): L5/6 thick-tufted pyramidal template with long apical trunk/tuft extending into superficial layers (`L1/2/3`).
- **Compartment-specific synaptic placement** (explicitly bracketing `eph1.py:31-42` vs. `e2_csd.py:53`):
  - `AMPA` (`E->E`): basal + proximal/oblique apical compartments (`eph1.py:39`: `70%` basal `-20.5 um` / `30%` apical `+108.75 um`, vs. `e2_csd.py` `50%` soma / `50%` `-0.10`).
  - `GABA_PV` (`PV->E`, including `gaba_pve`): perisomatic (`soma` + proximal basal; `eph1.py:40`: `12%` soma / `88%` `-20.625 um`).
  - `GABA_SST` (`SST->E`): **two-placement sensitivity bracket** — (i) `eph1.py:41` (`50%` basal `-20.5 um` / `50%` apical oblique `+108.75 um`, omitting L1 tuft) vs. (ii) `e2_csd.py:53` (`100%` distal apical `-0.15`).
- **Volume conductor & virtual probe:** Homogeneous isotropic extracellular medium `sigma_e = 0.3 S/m` (sensitivity bracket `0.2–0.5 S/m`), cortical thickness `T = 1750 um`, 21 virtual contacts at `CHANNELS = np.linspace(-0.6, 0.4, 21)` mapped to `z = -DEPTH * 1750 um`, lateral column-to-probe offset `r_lat in {50, 100} um` (with disc-averaged lateral integration across `R_m = 198, 124, 134 um` as sensitivity check).

---

## 3. Kernel Calibration & Full Cross-Spectral Preservation

Because off-diagonal receptor and inter-module cross-spectra materially alter the spectrolaminar motif (`results/pve_kin_1b/stage2_ab_decomp.json`), `Route A` **never** sums independent population powers. Using passive/quasi-active cable Green's functions (`LFPykernels` / analytical multi-compartmental transfer impedances $K_i(z, f)$ in `mV / pA`, calibrated against a unit `1 pA` sink/source dipole):
$$\widehat{\Phi}(z, f) = \sum_{i=1}^{9} K_i(z, f)\,\widehat{I}_i(f), \qquad P_\Phi(z, f) = \sum_{i,j=1}^{9} K_i(z, f)\,K_j^*(z, f)\,S_{ij}(f) = P_\text{diag}(z, f) + P_\text{cross}(z, f),$$
where $S_{ij}(f)$ is the full `9 x 9` multitaper cross-spectral matrix (`1 s` windows, `NW = 2`, `K = 3` DPSS tapers, matching `e2_motif_figure.py`), and $P_\text{cross}(z, f)$ is explicitly decomposed into:
1. **Within-unit receptor interference:** `(AMPA, PV)`, `(AMPA, SST)`, `(PV, SST)` per module `S, M, D`.
2. **Inter-unit cross-module coherence:** `(S, M)`, `(M, D)`, `(S, D)` across receptors.

---

## 4. Direct Readout Comparisons, Controls & Acceptance Criteria

- **Target datasets (zero new spiking simulations):** `T8B` (`15` runs), `PVE-KIN-1b` Stage 2 (`40` runs), and `EPH-1 off` (`10` runs), scored identically with `e2_scorer` (`r_ab`, `r_gm`, `r_proto`, `mid_gamma`, `crossing_2se`, `rank`, `halves`) plus `r_ab_raw`/`r_gm_raw` and `P_diag`/`P_cross` decomposition, compared side-by-side against:
  - `L_-` (`sigma = 0.15, 0.20`), `L_+` (`sigma = 0.15, 0.20`), and `e2_csd` (`results.tex:534`).
- **Mandatory K1 synthetic controls (must pass before any run is scored):**
  - `K1a` (dipole polarity & depth inversion): apical `1 pA` sink / somatic source produces negative superficial `Phi` and positive deep `Phi` with exact zero-crossing.
  - `K1b` (current-conserving monopole null): zero somatic-to-dendritic offset (`z_syn == z_soma`) yields `max(|Phi|) == 0` (`< 1e-12`).
  - `K1c` (phase-shuffled cross-spectrum null): randomizing phases across the `9` channels drives `P_cross -> 0` while preserving `P_diag`.
  - `K1d` (exact algebraic identity): `max(|P_Phi - (P_diag + P_cross)|) < 1e-12` on complex Hermitian `S_{9x9}`.
- **Classification rule (acceptance):**
  - `OBSERVATION_MODEL_SENSITIVE`: `Route A` flips a sealed `T8B` / `PVE-KIN-1b` sign or moves `Ref` / `A1` / `A2` `r_gm` or `r_ab` across `0.6` relative to `L_-`/`L_+` (`sigma = 0.15`).
  - `PARTIAL_READOUT_SHIFT`: quantitative shift (`|Delta r| >= 0.10`) without changing qualitative motif ordering or `>= 0.6` pass/fail verdicts.
  - `ROBUST_ACROSS_FORWARD_MODEL`: all qualitative orderings and `e2_scorer` verdicts hold across `Route A`, `L_-`, and `L_+`.

---

## 5. Explicit Quantification of Limitations (Population Aggregation & Incomplete Rasters)

1. **Incomplete single-cell rasters (`6.3%` saved):** `.npz` archives save only `RASTER_N = {"E": 200, "PV": 50, "SOM": 50}` (`900 / 14,251` cells), precluding exact single-cell `hybridLFPy` (`Route B`) without re-running simulations.
2. **Loss of within-population spatial scatter & pairwise spike correlations:** Aggregating into 9 population `g_nS` traces collapses within-module radial/depth dispersion (`R_m = 124–198 um`) and cell-to-cell pairwise input correlations that **Hagen et al. (2016)** showed boost compound LFP power.
3. **Fixed driving force (`V_ref = -65 mV`):** Ignores dynamic `V(t)` fluctuations and conductance shunting in the current reconstruction.
4. **Conditional observation-model scope:** `Route A` tests observation-model robustness conditionally on fixed population dynamics and assumed morphologies/placements; it cannot validate active dendritic circuit mechanisms.
