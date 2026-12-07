# Sealed Pre-Execution Specification: Node 0b Source-Resolved Spectral Decomposition & Empirical Reference Verification (2026-12-06)

> **Owner Authorization:** Authorized 2026-12-06 following acceptance of Node 0 (`MIXED_OR_UNRESOLVED` at `adef358`).
> **Zero-Simulation & Anti-Optimization Boundary:** Zero new spiking simulations. `Auth C`, `PVE-KIN-2` execution, `EPH-2`, `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), sealed `results/lansa_nulls/node0_replay/summary.json`, and the omission firewall remain unchanged. No observation operator or recording reference may be optimized against motif `r`.

---

## 1. Scope, Archives & Streaming Memory Budget

- **Primary Cohort (`68` archives = `65` distinct SHA-256s):** `15 T8B + 40 Stage2 + 10 EPH1_off + 3 e2x` (`t8b_ref_s1..3 == eph1_off_s1..3`, never pooled; `e2x` reported as `n=1` each).
- **Secondary `O38S` Cohort (`45` distinct trajectories, reported strictly separately):** `9` arms $\times$ `5` seeds in `/mnt/d/repos/jomission/results/laminar_e2/` (`o38s_ref_s1` and `o38s_nc_s1` verified bitwise equal to `o38s_pc_ref_s1` and excluded).
- **Streaming Budget:** Process one archive at a time, freeing raw `counts`/`g_nS` arrays per iteration (`peak_rss_vmhwm_mb < 1000 MB` measured via `/proc/self/status` `VmHWM`, recording inherited `ru_maxrss` separately for auditability).

---

## 2. Prospective Five-Factor Decomposition (Locked `primary` Hagen 2016 `merge=1` Unipolar Operator)

1. **Source Amplitude:** Per-population (`S, M, D`) and per-receptor (`AMPA, PV, SST`) mean input current power ($10–30$ Hz, $50–150$ Hz, total and per-cell normalized by $N_{E,u}^2$ with `5785 : 3668 : 2547`). Counterfactuals:
   - `F1_equal_broadband_amp`: scale each module's 3-receptor current block by $c_u$ so broadband (`1–150 Hz`) diagonal trace $\sum_f \text{tr}(S_{uu}(f))$ is equal across `S, M, D` (preserving spectral shape, within-unit ratios, coherence, geometry, return currents).
   - `F1_per_cell_norm`: scale each module's current by $1/N_{E,u}$.
2. **Spectral Composition:** Per-population $10–30\text{ Hz} / 50–150\text{ Hz}$ input power ratios. Counterfactuals:
   - `F2_flat_spectral_shape`: replace each channel's diagonal spectral density $S_{ii}(f)$ by its broadband mean $\bar{S}_i$ while preserving exact broadband amplitude and frequency-resolved coherence $C_{ij}(f) = S_{ij}(f)/\sqrt{S_{ii}(f)S_{jj}(f)}$.
   - `F2_equal_band_amp`: equalize module power separately inside `10–30 Hz` and `50–150 Hz` (preserving within-band spectral shape and coherence).
3. **Geometry:** Kernel norms $\|K_{u,r}(f)\|_F$ and peak contact depths. Counterfactuals:
   - `F3_equal_kernel_norm`: equalize $\|K_u\|_F$ across `S, M, D` while preserving each module's spatial dipole profile.
   - `F3_equal_radius`: uniform column radius `R = 150.0 um` (removing `197.6 : 124.1 : 133.5 um` radius asymmetry).
   - `F3_uniform_l5e_morph`: place `L5E` morphology rigidly shifted to each layer's soma depth (`S, M, D`), and `F3_uniform_l23e_morph` (`L23E` rigidly shifted to each layer's soma depth).
4. **Return Currents:** Exact linear split $K_{ci}(f) = K^{\text{syn}}_{ci} + K^{\text{ret}}_{ci}(f)$ where $I_{\text{syn}} = -w_{\text{syn}}$ and $I_{\text{ret}} = y_m V = w_{\text{syn}} - \text{lap}\,V$ (`max|K - (K_syn + K_ret)| < 1e-12`), plus Kirchhoff-conserving DC-return counterfactual `F4_dc_return` ($I_{\text{trans}}(f=0)$ applied at all `1–150 Hz`).
5. **Cross-Spectral Contributions:** Exact 6-block additive probe-power partition $P_{\text{full}} = P_S + P_M + P_D + P_{S\times M} + P_{S\times D} + P_{M\times D}$ and within-module 6-term partition ($P_{u,\text{AMPA}}, P_{u,\text{PV}}, P_{u,\text{SST}}$ + 3 within-module cross-terms). Counterfactuals: `F5_diag_only`, `F5_no_inter`, `F5_no_within`.

---

## 3. Independent Empirical Recording-Reference Verification

- **Primary Source Audit (`PMC10917659`, Mendoza-Halliday et al. 2024, *Nature Neuroscience* 27:547–560):**
  - Macaque Studies 1 & 2 (`Par55`): unipolar LFP referenced to the **reinforcement / outer guide tube** (`Par43`: "referenced to the top of cortex"; `Extended Data Fig. 9`: "unipolar LFP referenced to an outer guide tube").
  - Marmoset Neuropixels (`Sec21`): re-referenced to **LFP contacts outside of cortex**. Human Neuropixels (`Par66`): referenced to **scalp muscle needle electrodes**.
  - Empirical `bipolar` and `CSD` (`Extended Data Fig. 9`): "peak relative power occurred in the superficial layers across frequencies."
  - **Provenance Boundary:** `spectrolaminar_data.mat` (`Mulvey et al. 2024/2026`, `LANSA_Analysis_Pipeline.m`) is absent from checkout and bioRxiv JATS XML is Cloudflare-gated; any area-specific preprocessing override outside `PMC10917659` is `UNKNOWN`.
- **Prospective Physical Reference Diagnostics (Non-Selected):** `unipolar_inf` (locked `primary`), `ref_pia_0um` ($\phi(z) - \phi(0\,\mu\text{m})$), `ref_guide_tube_200um` ($\phi(z) - \phi(-200\,\mu\text{m})$), `ref_car`, `ref_bipolar`, `ref_csd_1d`.

---

## 4. Prospective Diagnostic Controls (`C1–C5`) & Closing Criteria

- **`C1`:** 6-block and within-module 6-term additive partitions exact (`< 1e-12 * scale`).
- **`C2`:** $K = K^{\text{syn}} + K^{\text{ret}}$ linearity `< 1e-12` and `F4_dc_return` Kirchhoff `< 1e-12`.
- **`C3`:** Common-mode annihilation `< 1e-12` for all referenced operators (`ref_pia_0um`, `ref_guide_tube_200um`, `ref_car`, `ref_bipolar`, `ref_csd_1d`) and exact zero at $z=0$ for `ref_pia_0um` (`< 1e-15`).
- **`C4`:** Synthetic factor-isolation positive controls (`F1_equal_broadband_amp`, `F2_flat_spectral_shape`, `F5_no_inter`).
- **`C5`:** Exact parity (`< 1e-12`) vs. sealed `results/lansa_nulls/node0_replay/summary.json` on `primary`, `ref_car`, `ref_bipolar`, `ref_csd_1d` across all `68` primary + `45` distinct `O38S` runs, `K2` SHA-256 `68/68` + `45/45` + `2` excluded duplicates, and streaming `peak_rss_vmhwm_mb < 1000 MB` (`/proc/self/status` `VmHWM`; inherited `ru_maxrss` recorded separately).
