# Pre-Execution Seal: Forward-LFP Population-Kernel Replay (`Route A`, 2026-12-06)

> **Status:** `SEALED PRE-EXECUTION SPECIFICATION (Auth B, Zero Spiking Simulations)`. Promoted from `PROTOCOL_FORWARD_LFP_ROUTE_A_2026-12-06.md` and committed/pushed to `origin/dev` **before** executing `scripts/lansa_forward_lfp_route_a.py`. Simulation hold on new spiking runs remains active.

---

## 1. Saved Inputs, Dynamic `9`/`12`-Column Grouping & Unit Conversion

Reads `65/65` SHA-256-verified `.npz`/`.json` archives (`62` distinct trajectories since `eph1_off_n4000_s{1..3}_T8` equal `t8b_ref_n4000_s{1..3}_T8`; `dt_ms = 0.1` ms = `10 kHz`, `T_s = 8.0` s = `80,000` steps, `2.0` s initial discard $\to$ `6.0` s scored):
- `T8B` (`15` runs): `results/laminar_e2/t8b_{ref,dflat,drev,rflat,rrev}_n4000_s{1..3}_T8.{npz,json}` (`9` `g_columns`; SHA-256s pinned in `docs/laminar_motif/SEAL_NULL_POISSON.md`).
- `PVE-KIN-1b` Stage 2 (`40` runs): `outputs/pve_kin_1b_stage2/pve_kin1b_s2_{Ref,A2_tau3p0_rm,A1_tau4p5_Q40,W1_tau8_matchA1}_s{11..20}.{npz,json}` (`9` columns in `Ref`/`W1`; `12` columns in all `20` `A1`/`A2` runs adding `(u, gaba_pve)` at `-80.0 mV`, `tau = 4.5 / 3.0 ms`; SHA-256s pinned in `results/pve_kin_1b/stage2_summary.json`).
- `EPH-1 off` (`10` runs): `results/laminar_e2/eph1_off_n4000_s{1..10}_T8.{npz,json}` (`9` `g_columns`; SHA-256s pinned in `results/lansa_nulls/herrera_spikes/summary.json`).

The reader parses `rec["g_columns"]` and `rec["g_reversal_mV"]` dynamically, groups `(u, gaba)` and `(u, gaba_pve)` into perisomatic `GABA_PV` (`9`-channel unified basis `{S,M,D} x {AMPA, GABA_PV, GABA_SST}`), and converts `g_nS` to inward-positive currents in `pA` at fixed `V_ref`:
$$I_i(t) = g_i(t)\,(E_{r(i)} - V_\text{ref}) \quad [\text{pA}], \qquad i \in \{1,\dots,9\}.$$

---

## 2. Three-Compartment Passive RC Cable Transfer Kernel & Volume Conduction

Each module $u \in \{\text{S}, \text{M}, \text{D}\}$ is represented by a 3-compartment (`basal`, `soma`, `apical`) passive RC pyramidal cable (`C_tot = 200 pF`, relative area `(0.35, 0.25, 0.40)`, axial coupling `g_ax = 50 nS`, `tau_m = 20.0 ms` canonical; `3.4 ms` shunted sensitivity):
- **Coordinates (`um`, pia-positive relative to L4 = `0`):**
  - `S`: `z_soma = +700`, `z_basal = +660`, `z_apical = +860`.
  - `M`: `M_star_pyramidal` (`z_soma = 0`, `z_basal = -40`, `z_apical = +180`) vs. `M_stellate` sensitivity (`z_basal = -20`, `z_apical = +27`).
  - `D`: `z_soma = -525`, `z_basal = -575`, `z_apical = +150` (thick-tufted apical arbor reaching superficial layers).
- **Kirchhoff-conserving transfer impedance:** At each frequency $f \in [1..150]$ Hz, $\mathbf{V}(\omega) = Y(\omega)^{-1}\mathbf{w}_r$ and $I_{\text{trans}, c}(\omega) = (g_c + i\omega C_c) V_c(\omega) - w_{r,c}$, satisfying $\sum_c I_{\text{trans},c}(\omega) \equiv 0$ to `< 1e-15`.
- **Volume conduction:** $K_i(z_k, f) = \sum_{c=0}^2 \frac{I_{\text{trans}, i, c}(2\pi f)}{4\pi\sigma_e \sqrt{(z_k - z_{u,c})^2 + r_{\text{lat}}^2}}$ across `21` probe contacts `CHANNELS = np.linspace(-0.6, 0.4, 21)` (`z_k = -DEPTH * 1750 um`).
- **Synaptic placement brackets:**
  - Canonical `distal_apical_tuft`: `AMPA` `(0.50, 0.0, 0.50)`, `GABA_PV` `(0.0, 1.0, 0.0)`, `GABA_SST` `(0.0, 0.0, 1.0)`.
  - Sensitivity `eph1_planes`: `AMPA` `(0.70, 0.0, 0.30)`, `GABA_PV` `(0.88, 0.12, 0.0)`, `GABA_SST` `(0.50, 0.0, 0.50)` (`eph1.py:39-41`).

---

## 3. Full `9x9` Cross-Spectral Preservation & Four-Axis Sensitivity Matrix

Multitaper DPSS (`1 ms` binning, `1 s` windows, `NW = 2`, `K = 3`) preserves the full `9 x 9` cross-spectral matrix $S_{ij}(f)$:
$$P_\Phi(z, f) = \sum_{i,j=1}^9 K_i(z, f)\,K_j^*(z, f)\,S_{ij}(f) = P_\text{diag}(z, f) + P_{\text{cross, within}}(z, f) + P_{\text{cross, inter}}(z, f).$$
Evaluated on:
1. **Canonical Route A:** `V_ref = -65 mV`, `M_star_pyramidal`, `distal_apical_tuft`, `sigma_e = 0.3 S/m`, `r_lat = 50 um`, `tau_m = 20 ms`.
2. **Axis 1 (`V_ref` driving force):** `V_ref in {-70.0, -65.0, -60.0, -55.0}` mV.
3. **Axis 2 (Morphology):** `M_stellate` vs. `M_star_pyramidal`.
4. **Axis 3 (Synaptic placement):** `eph1_planes` vs. `distal_apical_tuft`.
5. **Axis 4 (Spatial projection & cable filtering):** `r_lat = 100 um`, `sigma_e in {0.2, 0.5}` S/m, `tau_eff = 3.4 ms`, plus direct comparison vs. `L_-` (`sigma = 0.15, 0.20`) and `L_+` (`sigma = 0.15, 0.20`).

---

## 4. Controls (`K1a–K1d`, `K2`) & Acceptance Criteria

- **K1a–K1d:** (a) apical sink / somatic source polarity & zero-crossing; (b) zero-offset monopole null (`< 1e-12`); (c) phase-shuffled cross-spectrum null (`P_cross -> 0`); (d) `P_Phi == P_diag + P_cross_within + P_cross_inter` (`< 1e-12`) + `12`-col `gaba_pve` grouping + `-55 mV` `+66.7%` GABA / `-15.4%` AMPA ratio.
- **K2:** SHA-256 verification of all `65/65` `.npz` files.
- **Decision rule:** `OBSERVATION_MODEL_SENSITIVE` (flips sealed `T8B`/`PVE-KIN-1b` sign or moves `Ref`/`A1`/`A2` `r_gm` or `r_ab` across `0.6` vs. `L_-`/`L_+`), `PARTIAL_READOUT_SHIFT` (`|Delta r| >= 0.10` without verdict flip), or `ROBUST_ACROSS_FORWARD_MODEL`.
