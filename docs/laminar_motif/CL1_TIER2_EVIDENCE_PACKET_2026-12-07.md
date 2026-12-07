# LANSA CL1 Tier 2 Evidence Packet (2026-12-07)

**Outcome:** `CL1_T2_NULL_OR_UNREPLICATED` (`0` recovery cells; `0` of `m = 4` frozen primary `D × T` interaction contrasts Holm-significant in both splits).  
**Secondary / Descriptive Finding:** Moving `SST` targeting from dendritic (`T0_dend`, `Q00/Q10`) to somatic (`T1_soma`, `Q01/Q11`) at finite axial coupling (`g_c = 20.0 nS`, `ext_comp = 0`) produces a large, sign-consistent, split-replicated main effect across endogenous `D_E` rate, `D_E` 10–30 Hz spike power, realized transfer impedance `|Z_sd(omega)|`, compartment-resolved `Cov(g, V)`, and forward LFP `r_ab`, without recovering the joint spectrolaminar motif (`r_ab <= -0.0457 < 0.60`, `r_gm <= 0.5079 < 0.60`).

---

## 1. Provenance, Authorization & Visualization Contract

- **Authorization:** `Auth CL1-T2 Option 1` at `jomission@53bd88a03d3dfcda7e8a3801c5f69c2fadae4938` (Hamm, 2026-12-07).
- **Pre-execution Seal:** `docs/laminar_motif/SEAL_CL1_TIER2_2COMP_2026-12-07.md` committed and pushed at `jomission@dev@73feba2`.
- **Runtime & Engine:** `jaxfne` isolated branch `_temp_cl1_adex2comp` at `c572d5b757e073af628f590f73fae6a4616697fc` (`AdEx2Comp`: `g_c = 20.0 nS`, `alpha_soma_e = 0.5`, `ext_comp = 0`; `PV`/`SOM` 1-comp).
- **Phase A NetQual (`results/lansa_nulls/cl1_tier2_netqual/netqual_summary.json`):** `all_ok = true` (`q1_float32_vs_diff = 0.0`, `stiff_gc1e6_gap_mV = 9.918e-5`, isopotential `g_c = 1e6 nS` vs Tier 1 `D0_s1` rate diff `S: 1.85%`, `M: 3.90%`, `D: 0.72%`, `k = 8` `1 s` max aggregate `PSS = 23249.9 MB`).
- **Execution Scale:** `64` runs (`4` arms `Q00, Q10, Q01, Q11` × `16` seeds; `T = 8.0 s`, `discard = 2.0 s`, `dt = 0.1 ms`):
  - **Discovery:** `s1..8` (`n = 8` paired seeds)
  - **Confirmation:** `s9..16` (`n = 8` paired seeds)
- **Visualization Contract (`V0–V3`):**
  - `V0`: `results/viz/lansa_cl1_tier2/jaxfne_network_hspice.png`
  - `V1`: `results/viz/lansa_cl1_tier2/raster_initial_1000ms.png`
  - `V2`: `results/viz/lansa_cl1_tier2/raster_final.png`
  - `V3`: `results/viz/lansa_cl1_tier2/atlas/index.html`
  - Companion figures: `fig1_tier2_endogenous_dynamics_and_zsd.png`, `fig2_tier2_2x2_field_and_spike_reset.png`, `fig3_tier2_compartment_cov_and_replication.png` (`text_overlaps = 0` across `V2` and `fig1..fig3`).

---

## 2. Integrity Gates (`results/lansa_nulls/cl1_tier2_2comp/summary.json`)

| Gate | Discovery (`s1..8`) | Confirmation (`s9..16`) | Combined / Status |
|---|---|---|---|
| `max_kirchhoff_err` (pA) | — | — | `3.360e-13` (PASS) |
| `max_decomp_rel_err` | `2.117e-15` | `1.781e-15` | `2.117e-15` (PASS) |
| `max_block6_rel_err` | `1.100e-15` | `1.025e-15` | `1.100e-15` (PASS) |
| `max_cov_identity_rel_err` | `5.910e-8` | `5.636e-8` | `5.910e-8` (PASS) |
| Wave `VmHWM` range (MB, `n=64`) | — | — | `3237.14 – 3439.28` |
| Analyze `VmHWM` (MB) | — | — | `1620.12` |
| `gates.all_ok` | — | — | `true` |

---

## 3. Frozen `m = 4` Primary Interaction Contrasts (`I = (Q11 - Q01) - (Q10 - Q00)`)

Holm–Bonferroni adjusted at `alpha = 0.05` across `m = 4` contrasts using two-sided exact paired sign-flip permutation (`n = 8`, `p_min = 2 / 2^8 = 0.0078125`).

| Contrast | Discovery Mean ± SD (`p_perm`, `p_holm`) | Confirmation Mean ± SD (`p_perm`, `p_holm`) | Replicated (`p_holm < 0.05` both)? |
|---|---|---|---|
| `I_spike_ab_D_E` | `-69.36 ± 141.65` (`0.2266`, `0.9063`) | `+38.34 ± 143.06` (`0.4844`, `1.0000`) | No (opposite sign, NS) |
| `I_burst_duty` | `0.00 ± 0.00` (`1.0000`, `1.0000`) | `0.00 ± 0.00` (`1.0000`, `1.0000`) | No (threshold floor `0.0`) |
| `I_r_ab_gt200` | `-0.0171 ± 0.0439` (`0.3125`, `0.9375`) | `-0.0139 ± 0.0222` (`0.1250`, `0.5000`) | No (NS) |
| `I_P_D_over_P_S_gt200` | `-0.0471 ± 0.1669` (`0.4375`, `0.9375`) | `+0.0180 ± 0.1935` (`0.8047`, `1.0000`) | No (opposite sign, NS) |

**Burst-duty floor accounting:** Under the pre-sealed `Q00` `6 SD` threshold (`12.713 Hz` in Discovery, `12.654 Hz` in Confirmation), `burst_duty = 0.0` across all 4 arms in all 64 runs. Per the pre-execution seal, the `6 SD` criterion was preserved untouched and not retuned post-hoc.

---

## 4. Arm-Level Physiology, Endogenous Spectra & Forward LFP (`I_real`)

### 4.1 Discovery (`s1..8`, `n = 8`)

| Metric | `Q00 (D0, T0_dend)` | `Q10 (D1, T0_dend)` | `Q01 (D0, T1_soma)` | `Q11 (D1, T1_soma)` |
|---|---|---|---|---|
| `S_E / M_E / D_E` rate (Hz) | `0.937 / 2.160 / 3.676` | `0.945 / 2.176 / 3.684` | `0.628 / 0.925 / 1.584` | `0.637 / 0.928 / 1.549` |
| `D_E` `V_s / V_d` mean (mV) | `-60.685 / -63.785` | `-60.768 / -64.314` | `-60.327 / -55.733` | `-60.339 / -55.807` |
| `D_E` 10–30 Hz spike power | `1688.69` | `1742.66` | `321.57` | `306.18` |
| `gt200` `r_ab` / `r_gm` | `-0.6099 / +0.5070` | `-0.6049 / +0.5079` | `-0.0497 / +0.3808` | `-0.0618 / +0.3844` |
| `gt200` `r_proto` / `mid_gamma` | `+0.2286 / +0.1841` | `+0.2265 / +0.1832` | `+0.2622 / +0.1794` | `+0.2607 / +0.1766` |
| `gt200` `P_D / P_S` (10–30 Hz) | `0.4679` | `0.4658` | `0.8225` | `0.7734` |
| `unipolar_inf` `r_ab` / `r_gm` | `-0.8266 / +0.3252` | `-0.8204 / +0.3236` | `-0.1305 / +0.3624` | `-0.1495 / +0.3654` |

### 4.2 Confirmation (`s9..16`, `n = 8`)

| Metric | `Q00 (D0, T0_dend)` | `Q10 (D1, T0_dend)` | `Q01 (D0, T1_soma)` | `Q11 (D1, T1_soma)` |
|---|---|---|---|---|
| `S_E / M_E / D_E` rate (Hz) | `0.932 / 2.156 / 3.657` | `0.926 / 2.159 / 3.658` | `0.621 / 0.920 / 1.549` | `0.623 / 0.922 / 1.524` |
| `D_E` `V_s / V_d` mean (mV) | `-60.680 / -63.827` | `-60.693 / -63.930` | `-60.266 / -55.761` | `-60.326 / -55.869` |
| `D_E` 10–30 Hz spike power | `1791.59` | `1745.26` | `297.75` | `289.76` |
| `gt200` `r_ab` / `r_gm` | `-0.6051 / +0.5066` | `-0.6006 / +0.5052` | `-0.0457 / +0.3829` | `-0.0551 / +0.3827` |
| `gt200` `r_proto` / `mid_gamma` | `+0.2276 / +0.1823` | `+0.2303 / +0.1825` | `+0.2637 / +0.1779` | `+0.2607 / +0.1755` |
| `gt200` `P_D / P_S` (10–30 Hz) | `0.5171` | `0.5241` | `0.7847` | `0.8098` |
| `unipolar_inf` `r_ab` / `r_gm` | `-0.8209 / +0.3238` | `-0.8192 / +0.3242` | `-0.1277 / +0.3640` | `-0.1435 / +0.3637` |

### 4.3 Factorial Decomposition (`field_all_SST.I_real`)

Across both splits, `target_main` (`T1_soma - T0_dend`) is large and consistent (`p_perm_exact = 0.0078125` in both splits), whereas `drive_main` (`D1 - D0`) and `interaction_I` are near zero:
- **`gt200` `r_ab`:** `target_main = +0.5516` (Disc) / `+0.5525` (Conf); `drive_main = -0.0036` / `-0.0025`; `interaction_I = -0.0171` / `-0.0139`.
- **`gt200` `r_gm`:** `target_main = -0.1249` (Disc) / `-0.1231` (Conf); `drive_main = +0.0022` / `-0.0008`; `interaction_I = +0.0027` / `+0.0013`.
- **`unipolar_inf` `r_ab`:** `target_main = +0.6835` (Disc) / `+0.6845` (Conf).

---

## 5. Compartment-Resolved Mechanistic Diagnostics (`D_E`)

1. **Realized Transfer Impedance `|Z_sd(omega)|`:** Moving `SST` off the dendrite (`T0_dend -> T1_soma`) cuts dendritic `g_SST` by more than half (`37.31 -> 17.00 nS` in `Q00 -> Q01` Disc; `37.41 -> 16.62 nS` Conf), more than doubling low-frequency electrotonic transfer `|Z_sd(10 Hz)|` from `6.04 MOhm` (`Q00`) to `13.59 MOhm` (`Q01` Disc) / `13.73 MOhm` (`Q01` Conf), while `|Z_sd(80 Hz)|` increases modestly (`3.24 -> 4.19 MOhm` Disc; `3.24 -> 4.21 MOhm` Conf).
2. **Compartment-Resolved `Mean-V` vs `-Cov(g_{r,c}, V_c)` (`I_syn = -g_mean * (V_mean - E_rev) - Cov(g, V)`):**
   - `Q00` (`D_AMPA`, `D_GABA_PV`, `D_GABA_SST`, Confirmation): `mean_v = +421.12 / -542.34 / -604.73 pA`; `-cov = -102.97 / +73.55 / +229.28 pA`; `i_syn = +318.14 / -468.78 / -375.45 pA`.
   - `Q01` (`D_AMPA`, `D_GABA_PV`, `D_GABA_SST`, Confirmation): `mean_v = +156.05 / -440.49 / -327.98 pA`; `-cov = -19.87 / +20.34 / +76.82 pA`; `i_syn = +136.18 / -420.15 / -251.16 pA`.
   - Thus dynamic conductance-voltage covariance opposes `37.9%` of the mean-voltage `D_GABA_SST` drive in `Q00` (`+229.28` vs `-604.73 pA`) and `23.4%` in `Q01` (`+76.82` vs `-327.98 pA`).
3. **Spike-Reset Accounting (`D_E` summed `I_ax` RMS):**
   - Confirmation `Q00`: `i_ax_raw = 640.96 nA`, `i_ax_active = 623.66 nA` (`2.70%` reset fraction).
   - Confirmation `Q01`: `i_ax_raw = 393.40 nA`, `i_ax_active = 384.93 nA` (`2.15%` reset fraction).

---

## 6. Preserved Negatives & Unchanged Holds

- **Preserved negatives:** `0` of `4` arms in either split achieve `r_ab >= 0.60` or `r_gm >= 0.60` (`max r_ab = -0.0457` at `gt200`, `max r_gm = +0.5079` at `gt200`). The frozen `D × T` interaction hypothesis (`CL1_T2_NULL_OR_UNREPLICATED`) is rejected under `Auth CL1-T2` because `D1` (`±20 pA` on `SOM`) is sub-threshold relative to the `T0_dend -> T1_soma` receptor-placement effect.
- **Unchanged holds:** `Auth C` (`GEOM-R2` 12 s), `PVE-KIN-2` execution, `EPH-2`, `D8`, and the omission firewall remain ON HOLD / UNCHANGED.
