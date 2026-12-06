# `PVE-KIN-2` Design Draft: Layer-Specific `PV->E` Kinetic Gradient in the Coupled 3-Unit Column (2026-12-05)

> **Status:** `DRAFT — NOT SEALED — NO SIMULATION AUTHORIZED`. Simulation hold remains active. Every `OWNER` parameter below is a proposal to be fixed at sealing; no run starts until sealed and pushed.

---

## 1. Scientific Motivation & Question

`PVE-KIN-1b` Stage 2 (`results/pve_kin_1b/stage2_summary.json`, `GAMMA_RECOVERED_AB_DETERIORATED`) showed that accelerating `PV->E` decay solely in `M` (`8.0 -> 4.5 / 3.0 ms`) boosts local `M_E` `50–80 Hz` modulation (`+12.65 dB` in `A2`; `+5.58 dB` in `A1 vs W1`) and lifts Tier 3 `mid_gamma` (`0.245 -> 0.648` in `A2`) and `r_gm(50–150)` (`0.365 -> 0.576` in `A1`), **but collapses deep alpha-beta `r_ab` (`0.860 -> 0.036 / -0.629`, `0/10` joint passes)**.

The zero-simulation Stage 2 alpha-beta decomposition (`results/pve_kin_1b/stage2_ab_decomp.json`) established that `r_ab` collapse is **not** caused by absolute `D` alpha-beta suppression (`D` `10–30 Hz` `L_-` power rises `1.40e13 -> 1.87e13–7.16e13`), but by disproportionate **`S` and `M` `10–30 Hz` amplification** (`S` `5.06e12 -> 1.66e14–6.29e14`), within-module spectral redistribution, and per-frequency `max_c P(c, f)` spatial normalization (`delta_S = -1.528, -1.556, -1.447` in single-unit counterfactual swaps; `diag_interaction = +1.057, +0.423, +0.359`).

**Prospective Question (`PVE-KIN-2`):** Does a layer-specific `PV->E` kinetic gradient (accelerating `PV->E` in `S` and `M` while preserving slow `8.0 ms` `PV->E` in `D`) recover mid-depth/laminar gamma (`r_gm >= 0.6`, `mid_gamma`) *without* triggering superficial `10–30 Hz` amplification, thereby preserving deep alpha-beta segregation (`r_ab >= 0.6`)?

---

## 2. Candidate Arms (`OWNER` fixes at seal)

Base column: `PVE-KIN-1b` Stage 2 `Ref` (`N = 14,251`, `S=6,870`, `M=4,356`, `D=3,025`, `jaxfne 0.5.9`, `event`, `cpu:0`, `ipv = 0` everywhere).

| Arm | `tau_{PV->E}` (`S / M / D`, ms) | `wpe` calibration (`S, M`) | Role |
|---|---|---|---|
| `Ref` | `8.0 / 8.0 / 8.0` | `1.0 / 1.0` | Frozen coupled column reference ($N_0$) |
| `G1_grad_MS4p5_D8` | `4.5 / 4.5 / 8.0` | Rate-matched to `Ref` (`S_E, M_E`) on pilot `s901–902` | Primary gradient: fast `S/M` `PV->E`, slow `D` |
| `G2_grad_S4p5_M3p0_D8` | `4.5 / 3.0 / 8.0` | Rate-matched to `Ref` (`S_E, M_E`) on pilot `s901–902` | Graded `M`-fastest arm (tests `A2`-level `M` boost with `S` stabilized) |
| `C_M_only_4p5` | `8.0 / 4.5 / 8.0` | Rate-matched to `Ref` (`M_E` only) | Mechanistic comparator: isolates `S` fast kinetics vs `M`-only Stage 2 spillover |
| `W_rate_ctrl` | `8.0 / 8.0 / 8.0` | `wpe` matched to `G1` `wpe` (or `Q`-matched) | Conductance/rate control separating `tau_{PV->E}` from `wpe` weight shift |

---

## 3. Three Mandatory Observable Tiers (Generation / Segregation / Stability)

Every run reports all three tiers explicitly (never collapsing them into a single scalar score):
1. **Generation (absolute band power):** `10–30 Hz` and `50–80` / `50–150 Hz` spiking power (`Welch` `p_e_raw`, `p_all_raw`) and RWS `L_-` / `L_+` power per module (`S, M, D`), plus AMPA / GABA / `AG_cross` decomposition and `M_mod(50–80)`.
2. **Segregation (depth-dependent spectral composition):** within-module `4–150 Hz` band fractions (`alpha_beta_10_30`, `gamma_50_80`, `broad_gamma_50_150`), raw (`r_ab_raw`, `r_gm_raw`) vs. normalized (`r_ab_full`, `r_gm_full`) depth correlations, `P_diag` vs. `P_cross`, `mid_gamma`, `argmax_c P(c, f)` peak depths, and joint `e2_scorer` pass (`r_ab >= 0.6`, `r_gm >= 0.6`, crossing, rank 1, halves, `r_proto > max(p95, ctrl)`).
3. **Stability (perturbation sensitivity & regime bounds):** all 9 population firing rates (`{S,M,D}_{E,PV,SOM}`), superficial `10–30 Hz` amplification ratio `P_{S,10-30}(arm) / P_{S,10-30}(Ref)`, `(S,M)/(M,D)` coherence, and counterfactual waterfall attribution (`diag_interaction` reported alongside single-unit swaps, never as additive percentages).

---

## 4. Tight Pre-Registered Inferential Family & Power (`n = 12` seeds)

To avoid Stage 2's exploratory multiplicity (`39` unadjusted endpoints), **primary confirmatory inference is restricted to `m = 4` Holm-Bonferroni tests** (FWER `0.05`) on `n = 12` fresh paired test seeds (`s21..s32`, two-sided exact sign-flip `p_min = 2 / 2^12 = 0.00048828`, so `4 * p_min = 0.00195 << 0.05`):

1. `G1_grad_MS4p5_D8` vs `Ref`: `r_gm_150` (`L_-, sigma=0.15`)
2. `G1_grad_MS4p5_D8` vs `C_M_only_4p5`: `r_ab_150` (`L_-, sigma=0.15`, tests `S` stabilization benefit)
3. `G1_grad_MS4p5_D8` vs `W_rate_ctrl`: `r_gm_150` (`L_-, sigma=0.15`, tests kinetic specificity over `wpe`)
4. `G1_grad_MS4p5_D8` vs `C_M_only_4p5`: `log(P_{S,10-30})` (tests suppression of superficial `10–30 Hz` surge)

All `G2` contrasts and remaining decomposition metrics (`L_+`, `sigma=0.20`, `50–80 Hz`, `p_e_raw`, coherence) are explicitly labeled **exploratory** with paired effect sizes and 95% bootstrap CIs.

---

## 5. Controls, Visualization Contract & Stop States

- **Controls:** K1 non-vacuous synthetic checks (including `L_-` vs `L_+` and `P_full = P_diag + P_cross`); K2 SHA-256 & provenance checks (`jaxfne 0.5.9`, `event`, `cpu:0`, `git_dirty=false`, `ipv=0`); `L_-` & `L_+` and `sigma in {0.15, 0.20}` sensitivity.
- **Visualization (`manifests/visualization_contract.json`):** `V0` schematic + `V1` initial 1 s raster before scoring; `V2` final raster + `V3` atlas before closure.
- **Stop states:** (a) pilot `s901–902` `S_E` or `M_E` rate match fails `±15%` of `Ref` without `ipv`; (b) any module `E` rate falls outside `[0.1, 100]` Hz; (c) provenance mismatch; (d) `C_M_only_4p5` fails to reproduce Stage 2's directional `r_ab` drop.
