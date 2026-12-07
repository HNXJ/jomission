# Sealed Pre-Execution Specification: Node 0 Forward-LFP & Burst-Conditioned Replay (2026-12-06)

> **Owner Authorization:** `Auth N0` approved at `4aed7e601c099e4de6a9af5c7ce712b3a30aafc9` (2026-12-06), including the separately reported `O38S` secondary cohort.
> **Zero-Simulation Boundary:** Zero new spiking simulations. `Auth C`, `EPH-2`, `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), existing sealed artifacts, and the omission firewall remain unchanged.

---

## 1. Prospective Observation Operator & Recording Reference (Locked Before Execution)

Evaluated via `jaxfne.fields.hagen2016_cells` and `jaxfne.fields.kernel_lfp` (`HNXJ/jaxfne` `origin/dev` `v0.5.13`) and `lansa_node0_qual.py` (`Q1–Q5 PASS` in [qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_qual/qual_summary.json)):

- **Primary Operator (`primary`):**
  - **Morphologies & Discretization:** Hagen et al. (2016) `L23E` (`50` comp), `L4E` (`89` comp), `L5E` (`130` comp) at **`merge = 1`** (`10 um` native bins).
  - **Layer Boundaries (`T_UM = 1750.0`):** `TARGET_BOUNDS_HAGEN_1750 = (0.0, 95.7, 688.8, 1081.9, 1372.6, 1750.0)` um below pia; `21` contacts `Z_CONTACTS_BELOW_PIA_UM = (mf.CHANNELS + 0.60) * 1750.0`.
  - **Electrical Constants:** $C_m = 1.0\,\mu\text{F/cm}^2$, $R_m = 20{,}000\,\Omega\cdot\text{cm}^2$ ($\tau_m = 20\text{ ms}$), $R_a = 150\,\Omega\cdot\text{cm}$, $\sigma_e = 0.30\text{ S/m}$, $V_{\text{ref}} = -65\text{ mV}$.
  - **Synaptic Placement:** `GABA_PV` soma (`w[0] = 1`); `GABA_SST` upper `25%` apical tuft; `AMPA` area-weighted dendritic compartments (`idx > 0`).
  - **Spatial Distribution:** `eph1.py` column radii (`S: 197.6`, `M: 124.1`, `D: 133.5 um`), `32`-pt equal-area disk (`min_distance = 10 um`), $\sigma_z = 0\text{ um}$, `boundary_mode = "infinite"`.
  - **Recording Reference:** **Unipolar** (infinite homogeneous medium, matched to Mendoza-Halliday et al. 2024 `lansa_lfp_Y.json`).
- **Pre-Registered Sensitivity Brackets (11 Anatomical/Biophysical + 3 Reference Contrasts):**
  - `morph_l4_pyr` (`L4E_53rpy1`), `morph_l4_stellate` (`L4E_j7_L4stellate`), `morph_deep_l5l6` (`50/50` `L5E`/`L6E` kernel power-matched / averaged transfer), `bounds_eph1` (`TARGET_BOUNDS_EPH1_1750`), `rm_shunted_3400` ($R_m = 3{,}400\,\Omega\cdot\text{cm}^2$), `ampa_70_30` (70% basal / 30% apical `idx > 0`), `ampa_30_70` (30% basal / 70% apical `idx > 0`), `disk_r400` (`R = 400 um`), `soma_scatter_75` ($\sigma_z = 75\text{ um}$ 11-pt Gauss-Hermite clamped to `[0, 1750]`), `pia_csf_wm_images` ($\Gamma_\text{pia} = -0.69231$, $\Gamma_\text{WM} = +0.33333$), `vref_-70`, `vref_-55`.
  - **Recording-Reference Contrasts:** `ref_car` (21 ch), `ref_bipolar` (20 midpoint channels compared against `0.5 * (PROTO[:-1] + PROTO[1:])`), `ref_csd_1d` (21 ch).
  - **Anti-Selection Rule:** No bracket or reference contrast may replace `primary` for acceptance scoring.

---

## 2. Burst Decomposition & Cross-Spectral Partition

- **3-Term Cross-Spectral Identity:** Every run computes `P_full = P_diag + P_cross_within + P_cross_inter` from the `9 x 9` cross-spectral matrix $S_{ij}(f)$ (`1–150 Hz`, 1 ms binned post-2 s discard, DPSS multitaper) and asserts `max|P_full - (P_diag + P_cross_within + P_cross_inter)| < 1e-12 * max(1.0, max|P_full|)`.
- **OCMA Burst Stratification (`Stage 2`, `n = 40`):**
  - `sigma = 4.0 ms` Gaussian-smoothed total-E firing rate (`N_E_TOT = 12000`), threshold `mu_ref + k * sd_ref` with `mu_ref, sd_ref` fixed on `Stage2:Ref` (`k = 6` primary; `k = 4, 8` sensitivity), `min_gap = 50 ms`, `pad = 25 ms`, `10 ms` raised-cosine Parseval partition (`full`, `interburst`, `burst-only` evaluated through `primary`).
  - Taper-free `500 ms` non-overlapping window stratification (`df = 2 Hz` DPSS) into `interburst_500ms`, `burst_500ms`, and `all_500ms`.

---

## 3. Sampling-Unit Independence & Provenance

- **Primary Cohort (`68` on-disk archives = `65` distinct SHA-256s):**
  - `T8B` (`5` arms x `3` seeds = `15`), `Stage2` (`4` arms x `10` seeds = `40`), `EPH1_off` (`10` seeds), `e2x` (`3` distinct `n = 1` configurations).
  - `t8b_ref_s1..3` and `eph1_off_s1..3` share identical SHA-256s (`fcad6c7e...`, `7a0440e1...`, `2a158d0f...`) and are never pooled as independent.
- **Secondary `O38S` Cohort (`47` on-disk archives in `/mnt/d/repos/jomission/results/laminar_e2/` = `45` distinct independent trajectories, reported strictly separately):**
  - `9` arms x `5` seeds (`pc_ref`, `pc_flat`, `pc_rev`, `v1`, `mt`, `mst`, `teo`, `chc`, `shape`), verified against [o38s_pc_integrity.json](file:///mnt/d/repos/_jomission_clone_2/results/laminar_e2/o38s_pc_integrity.json) and [o38s_s2_integrity.json](file:///mnt/d/repos/_jomission_clone_2/results/laminar_e2/o38s_s2_integrity.json).
  - `o38s_ref_n4000_s1_T8.npz` and `o38s_nc_n4000_s1_T8.npz` are verified bitwise identical to `o38s_pc_ref_n4000_s1_T8.npz` (`59940c81...`) and excluded from arm/inferential aggregates.

---

## 4. Acceptance Criteria, Decision Matrix & Stop States

- **Acceptance Criteria (unchanged from `e2_scorer.py`):** `r_ab >= 0.6`, `r_gm >= 0.6`, `crossing_2se == true`, `halves_agree == true` on `primary`.
- **Reported Axes (separated):** (1) Absolute motif reconstruction (mean, SD, median, min/max, 95% t-CI & 5000-draw bootstrap 95% CI, pass counts); (2) Relative ordering / mechanism survival (seed-paired $\Delta$, 95% CI, paired `t` `p`, exact two-sided sign-flip permutation `p`, Cohen's $d_z$, Holm-Bonferroni adjusted `p`); (3) Burst-conditioned effects; (4) Reference, boundary, anatomical/biophysical bracket, and 3-term cross-spectral sensitivity; (5) Preserved negative & unresolved results.
- **Decision Matrix:**
  - `CIRCUIT_DYNAMICAL_DEFICIENCY_CONFIRMED`: Under `primary` and across all 11 anatomical/biophysical brackets, `Stage2:Ref` fails `r >= 0.6` (`r_ab < 0.6` or `r_gm < 0.6`) while `Inv1`/`Inv3` survive and burst excision restores `A2` `r_ab` toward `Ref`.
  - `OBSERVATION_MODEL_DEFICIENCY`: `primary` restores `Stage2:Ref` joint `r_ab >= 0.6` AND `r_gm >= 0.6` (or lifts `Ref` `r_ab >= 0.6` and `T8B:drev` `r_gm <= -0.5`).
  - `REFERENCE_CONVENTION_DISCREPANCY`: `unipolar` fails while `CAR`, `bipolar`, or `1D CSD` selectively flips sign/ordering.
  - `MIXED_OR_UNRESOLVED`: None of the above holds cleanly.
- **Stop States (`NO_SCORE` abort):** Any `K2` SHA-256 mismatch, Kirchhoff error `> 1e-12`, `P_full` decomposition residual `> 1e-12`, burst Parseval residual `> 1e-12`, Route A / RWS parity discrepancy `> 1e-12`, or non-finite output.
