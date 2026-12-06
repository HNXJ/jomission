# `PVE-KIN-2` Design Draft (r3): Layer-Specific `PV->E` Kinetic Gradient in the Coupled 3-Unit Column (2026-12-05)

> **Status:** `DRAFT (r3) — NOT SEALED — NO SIMULATION AUTHORIZED`. Simulation hold remains active. Incorporates all findings from the `2026-12-05` independent design review plus explicit factorial-interaction power, alpha-beta non-inferiority power, physiological justification, and pilot/confirmatory separation. Every `OWNER` parameter below is a proposal to be fixed at sealing; no run starts until sealed and pushed.

---

## 1. Scientific Motivation & Question

`PVE-KIN-1b` Stage 2 (`results/pve_kin_1b/stage2_summary.json`, `GAMMA_RECOVERED_AB_DETERIORATED`) showed that accelerating `PV->E` decay solely in `M` (`8.0 -> 4.5 / 3.0 ms`) boosts local `M_E` `50–80 Hz` modulation (`+12.65 dB` in `A2`; `+5.58 dB` in `A1 vs W1`) and lifts Tier 3 `mid_gamma` (`0.245 -> 0.648` in `A2`) and `r_gm(50–150)` (`0.365 -> 0.576` in `A1`), **but collapses deep alpha-beta `r_ab` (`0.860 -> 0.036 / -0.629`, `0/10` joint passes)**.

The zero-simulation Stage 2 alpha-beta decomposition (`results/pve_kin_1b/stage2_ab_decomp.json`) established that `r_ab` collapse is **not** caused by absolute `D` alpha-beta suppression (`D` `10–30 Hz` `L_-` power rises `1.40e13 -> 1.87e13–7.16e13`), but by disproportionate **`S` and `M` `10–30 Hz` amplification** (`S` `5.06e12 -> 1.66e14–6.29e14`), within-module spectral redistribution, and per-frequency `max_c P(c, f)` spatial normalization (`delta_S = -1.528, -1.556, -1.447` in single-unit counterfactual swaps; `diag_interaction = +1.057, +0.423, +0.359`).

**Prospective Question (`PVE-KIN-2`):** Does a layer-specific `PV->E` kinetic gradient (accelerating `PV->E` in `S` and `M` while preserving slow `8.0 ms` `PV->E` in `D`) recover mid-depth/laminar gamma (`r_gm >= 0.6`, `mid_gamma`) *without* triggering superficial/middle `10–30 Hz` amplification, thereby preserving deep alpha-beta segregation (`r_ab >= 0.6`)?

---

## 2. Candidate Arms (`OWNER` fixes at seal)

Base column: `PVE-KIN-1b` Stage 2 `Ref` (`N = 14,251`, `S=6,870`, `M=4,356`, `D=3,025`, `jaxfne 0.5.9`, `event`, `cpu:0`, `ipv = 0`, `isom = 0`, `triple_drive = None`, `T = 8.0 s`, `discard = 2.0 s`, `dt = 0.1 ms`).

| Arm | `tau_{PV->E}` (`S / M / D`, ms) | `wpe` calibration (`S, M`) | Role |
|---|---|---|---|
| `Ref` | `8.0 / 8.0 / 8.0` | `1.0 / 1.0` (`Q = 40 nS·ms`) | Frozen coupled column reference ($N_0$) & `8.0 ms` rate-matched baseline |
| `G1_grad_MS4p5_D8` | `4.5 / 4.5 / 8.0` | `wpe_S, wpe_M` rate-matched to `Ref` (`S_E, M_E`) on pilot `s901–904` | Primary gradient: fast `S/M` `PV->E`, slow `D` |
| `G2_grad_S4p5_M3p0_D8` | `4.5 / 3.0 / 8.0` | `wpe_S, wpe_M` rate-matched to `Ref` (`S_E, M_E`) on pilot `s901–904` | Graded `M`-fastest arm (tests `A2`-level `M` boost with `S` at `4.5 ms`) |
| `C_M_only_4p5` | `8.0 / 4.5 / 8.0` | `wpe_M` rate-matched to `Ref` (`M_E`) on pilot `s901–904` | `M`-only factorial comparator (isolates `S` kinetic contribution) |
| `G1_Sonly_4p5` | `4.5 / 8.0 / 8.0` | `wpe_S` rate-matched to `Ref` (`S_E`) on pilot `s901–904` | `S`-only factorial comparator (completes `S x M` `2x2` design with `Ref` and `C_M_only_4p5`) |

*Note on `wpe` vs. `Q` vs. rate:* In `caminos_stack.py:385-390`, `wpe` scales `Q = 40 * wpe` (`w_peak = Q / tau`). Because `Ref` already holds `tau = 8.0/8.0/8.0 ms` at `Ref` firing rates, replacing the earlier `W_rate_ctrl` proposal with `G1_Sonly_4p5` avoids over-inhibiting `S/M` at `tau = 8.0 ms` while completing a clean `2x2` (`S in {8.0, 4.5} x M in {8.0, 4.5}`) factorial design.

**Pilot calibration rule (2-D coordinate/secant) & physiological justification:**
- *Pilot/confirmatory separation:* `n_pilot = 4` dedicated calibration seeds (`s901–904`) fix `(wpe_S, wpe_M)` before any confirmatory test seed (`s21+`) runs; zero post-pilot retuning is permitted.
- *Bounds:* `wpe in [0.25, 3.0]`, `Q <= 90.0 nS·ms`, `w_peak <= 35.0 nS` (`<= 3.5x` AdEx `g_L = 10.0 nS`, accommodating Stage 2 `A2_tau3p0_rm`'s realized `w_peak = 29.93 nS` at `tau = 3.0 ms`), matching `S_E` and `M_E` within `±10%` of `Ref` (`s901–904` mean).
- *Biological anchor & extrapolation boundaries:* `M = 4.5 ms` is anchored to **Herrera et al. (2026)** mouse V1 L4 `Pvalb->E` `tau_slow = 4.54 ms` vs. L6 `6.16 ms` (`D = 8.0 ms` CAMINOS baseline). `S = 4.5 ms` (extrapolating L4 kinetics to superficial L2/3, where Herrera's isolated mouse L2/3 oscillated mainly at `15–50 Hz`) and `G2 M = 3.0 ms` (faster than `4.54 ms`) are explicitly flagged as model extrapolations.

---

## 3. Three Mandatory Observable Tiers (Generation / Segregation / Stability)

Every run reports all three tiers explicitly without conflating absolute power and normalized/rate-invariant metrics:
1. **Generation (absolute power & intrinsic modulation):**
   - *Absolute:* `10–30 Hz`, `50–80 Hz`, and `50–150 Hz` Welch spiking power (`p_e_raw`, `p_all_raw`) and RWS `L_-` / `L_+` power per module (`S, M, D`), plus `AMPA / GABA / AG_cross` decomposition in both `10–30 Hz` and `50–80` / `50–150 Hz`.
   - *Rate-normalized oscillatory excess (for all 3 modules `S, M, D`):* `M_mod`, `P_excess`, `poisson_ratio`, `over_1f_max_db`, and `dom_freq_hz` in `10–30 Hz`, `50–80 Hz`, and `50–150 Hz`.
2. **Segregation (depth-dependent spectral composition & cross-module coupling):**
   - Within-module `4–150 Hz` band fractions (`4–8`, `10–30`, `30–50`, `50–80`, `80–150`, `50–150 Hz`).
   - Raw (`r_ab_raw`, `r_gm_raw`) vs. normalized (`r_ab_full`, `r_gm_full`, `r_proto`), `P_diag` vs. `P_cross` (`delta_cross`, `delta_norm`) for both `10–30` and `50–150 Hz`, `mid_gamma`, `argmax_c P(c, f)` peak depths in both bands, Tier 1a/1b/2 `S/M/D` power orderings, `T8B` gain-null (`Delta B_u, a_u, phi`), `(S,M)/(M,D)/(S,D)` coherence (spiking & `L_-`, `10–30` & `50–80`/`50–150 Hz`), `L_+` & `sigma=0.20` sensitivity, and joint `e2_scorer` pass (`r_ab >= 0.6`, `r_gm >= 0.6`, `crossing_2se`, rank 1, halves, `r_proto > max(p95, ctrl)`).
3. **Stability (perturbation sensitivity, stationarity & physiological bounds):**
   - All 9 population firing rates (`{S,M,D}_{E,PV,SOM}`), superficial and middle `10–30 Hz` amplification ratios (`ln(P_{S,10-30}(arm)/P_{S,10-30}(Ref))`, `ln(P_{M,10-30}(arm)/P_{M,10-30}(Ref))` on `rws_ab.Lminus`), counterfactual waterfall for both `r_ab` and `r_gm` (`delta_S, delta_M, delta_D, diag_interaction, cross_term`), realized `wpe/Q/w_peak`, within-run `halves` stationarity on rates & `r_ab/r_gm`, and `CV_ISI`.

---

## 4. Tight Pre-Registered Inferential Family, Factorial Power & Non-Inferiority Qualification

Primary confirmatory inference uses **`m = 4` Holm-Bonferroni tests** (FWER `0.05`) on paired fresh test seeds (`s21+`):

1. `G1_grad_MS4p5_D8` vs `Ref`: `r_gm_150` (`L_-, sigma=0.15`; Stage 2 `sd_diff ≈ 0.054–0.103`).
2. `G1_grad_MS4p5_D8` vs `C_M_only_4p5`: `r_ab_150` (`L_-, sigma=0.15`; tests whether fast `S` prevents `M`-only `r_ab` collapse).
3. `G1_grad_MS4p5_D8` vs `Ref`: `r_ab_150` one-sided non-inferiority (`r_ab(G1) - r_ab(Ref) > -Delta_NI`, `Delta_NI = 0.15` fixed at sealing; alongside joint `r_ab >= 0.6, r_gm >= 0.6` criterion).
4. `G1_grad_MS4p5_D8` vs `C_M_only_4p5`: `ln(P_{S,10-30})` (`L_-` `rws_ab.Lminus.S`; Stage 2 `sd_diff ≈ 0.179–0.641`).

### 4a. Seed-Budget Power Table (`n = 12` vs `16` vs `20`, Holm-1 `alpha_1 = 0.0125`, Holm-4 `alpha_4 = 0.05`)

| Seed budget `n` | `p_min = 2/2^n` | Pairwise `d_MDE80` (Holm-1 / Holm-4) | `2x2` Factorial interaction `I_SM` MDE (`~sqrt(2)*d_MDE80*sd`) | Non-inferiority `Delta_NI=0.15` power (`sd=0.089`, `Delta=0` / `-0.05`) |
|---|---|---|---|---|
| `n = 12` (`s21..s32`) | `0.000488` | `1.132 / 0.889` | `1.60 * sd` (`0.086–0.165` on `r_gm_150`) | `> 98%` / `~87%` (drops to `< 15%` if bimodal `sd=0.411`) |
| `n = 16` (`s21..s36`, **recommended if `I_SM` primary**) | `0.000031` | `0.946 / 0.752` | `1.34 * sd` (`0.072–0.138` on `r_gm_150`) | `> 99%` / `~96%` (still `< 20%` if bimodal `sd=0.411`) |
| `n = 20` (`s21..s40`) | `0.000002` | `0.831 / 0.663` | `1.18 * sd` (`0.064–0.122` on `r_gm_150`) | `> 99%` / `> 99%` |

- **Factorial interaction `I_SM = (G1_grad_MS4p5_D8 - C_M_only_4p5) - (G1_Sonly_4p5 - Ref)`:** Explicitly computed and reported with 95% bootstrap CIs (exploratory at `n = 12`, or promoted to primary if `OWNER` selects `n = 16`).
- **Non-overclaim rule for nonsignificant outcomes:** With `n = 12`, the design is powered primarily for large standardized effects (`d >= 1.132` at Holm-1). Any nonsignificant primary contrast or failed non-inferiority test (especially under `W1`-like bimodal variance `sd ~ 0.41`) **must be reported as `INCONCLUSIVE / UNDERPOWERED`**, never as evidence of mechanistic absence.

All `G2`, `G1_Sonly_4p5`, and remaining decomposition metrics (`L_+`, `sigma=0.20`, `50–80 Hz`, `p_e_raw`, coherence) are explicitly **exploratory** with paired effect sizes and 95% bootstrap CIs.

---

## 5. Controls, Visualization Contract & Stop States

- **Controls:** K1 non-vacuous synthetic checks; K2 SHA-256 & provenance checks (`jaxfne 0.5.9`, `event`, `cpu:0`, `git_dirty=false`, `ipv=0`, `isom=0`); `L_-` & `L_+` and `sigma in {0.15, 0.20}` sensitivity.
- **Visualization (`manifests/visualization_contract.json`):** `V0` schematic + `V1` initial 1 s raster before scoring; `V2` final raster + `V3` atlas before closure.
- **Stop states:** (a) pilot `s901–904` `S_E` or `M_E` rate match fails `±10%` of `Ref` within `[0.25, 3.0]` `wpe` / `Q <= 90 nS·ms` / `w_peak <= 35 nS`; (b) any module `E` rate falls outside **`[0.15, 30.0]` Hz** or any `PV`/`SOM` rate falls outside **`[0.5, 80.0]` Hz**; (c) provenance mismatch. *(If `C_M_only_4p5` preserves `r_ab`, this is recorded as a valid falsification of intrinsic `4.5 ms` `M->S` spillover, not a stop state.)*
