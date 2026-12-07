# Node 0 Evidence Packet: Converged Hagen 2016 Forward-LFP & Burst-Conditioned Replay (2026-12-06)

> **Authorization & Seal:** `Auth N0` approved at `4aed7e601c099e4de6a9af5c7ce712b3a30aafc9`; sealed pre-execution at `565966c0c20878c8ec2269409c5ecdcefe15f7d2` ([SEAL_NODE0_FORWARD_LFP_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_NODE0_FORWARD_LFP_2026-12-06.md)).
> **Boundary Preservation:** Zero new spiking simulations. Frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), **Auth C**, **`EPH-2`**, existing sealed artifacts, and the omission firewall remain unchanged.

---

## 1. Provenance, Stop-State Receipts & Sampling-Unit Independence

All outputs in [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/summary.json) (`all_ok = true`, `wall_s = 41.49 s`, `peak_rss_mb = 7179.1 MB`) passed every pre-registered fail-closed gate.

> **Memory Reconciliation (`7179.1 MB` vs. `< 500 MB` Protocol Projection):** Observed root cause: on Linux, `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` inherits the parent runtime's `7179.12 MB` high-water mark at Python startup before any imports (verified by standalone startup probe reporting `7179.12109375 MB` at line 3 before imports). Subsequent `Node 0b` analysis records true per-process peak RSS via `/proc/self/status` `VmHWM` (`287.04 MB < 1000 MB`) alongside streaming per-archive array release. **Retrospective qualification:** `287.04 MB` `VmHWM` qualifies Node 0b streaming execution, whereas original Node 0 did not record `VmHWM` retrospectively (original Node 0's true process peak RSS remains `UNKNOWN`, while parent `ru_maxrss` inheritance explains the identical `7179.12109375 MB` readout).

| Gate / Provenance Check | Observed Receipt | Threshold / Requirement | Status |
|---|---|---|---|
| **Primary K2 SHA-256** | **`68/68`** verified (`65` distinct SHA-256s; `t8b_ref_s1..3 == eph1_off_s1..3`, never pooled; `3` `e2x` reported as `n=1` each) | `68/68` exact pinned match | **PASS** |
| **Secondary `O38S` K2 SHA-256** | **`45/45`** distinct trajectories verified (`9` arms x `5` seeds); `o38s_ref_s1` & `o38s_nc_s1` verified `59940c81... == o38s_pc_ref_s1` and excluded | `45/45` distinct + `2` excluded | **PASS** |
| **Kirchhoff conservation** | `max_kirchhoff_err = 4.85e-13` | `< 1e-12` | **PASS** |
| **3-term `P_full` identity** | `max_decomp_err = 1.11e-15` (relative) | `< 1e-12` | **PASS** |
| **OCMA burst Parseval & 3-term power** | `max_burst_parseval_err = 2.12e-15`; `max_burst_power_err = 5.26e-16` | `< 1e-12` | **PASS** |
| **Route A & RWS `L-/L+` parity** | `max_route_a_rws_parity_err = 0.0` across all `65` overlapping runs | `< 1e-12` | **PASS** |
| **Outcome classification** | **`MIXED_OR_UNRESOLVED`** (see §4 & §6) | Deterministic §4 matrix | **RECORDED** |

---

## 2. Absolute Motif Reconstruction (Primary & Secondary `O38S` Cohorts Reported Separately)

Under the prospective **Primary Unipolar Hagen 2016** (`merge = 1`, `TARGET_BOUNDS_HAGEN_1750`, `eph1.py` radii, $V_{\text{ref}} = -65\text{ mV}$) operator, **zero archives (`0/68` primary, `0/45` `O38S`) pass `r_ab >= 0.6` or joint `r >= 0.6`**. Superficial `L23E` and middle `L4E` `10–30 Hz` power dominates deep `L5E` power ([fig1_node0_spectrolaminar_profiles.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig1_node0_spectrolaminar_profiles.png)), inverting `r_ab` from positive under `L- s015` (`+0.860`) to strongly negative (`-0.6661`):

### 2A. Primary Cohort (`68` archives = `65` distinct trajectories)

| Group (`n`) | Node 0 `r_ab` mean ± SD `[95% t-CI]` | Node 0 `r_gm` mean ± SD `[95% t-CI]` | `mid_gamma` | Pass `ab/gm/joint` (`cx`/`hv`) | Route A `r_ab / r_gm` | `L- s015` `r_ab / r_gm` |
|---|---|---|---|---|---|---|
| `Stage2:Ref` (`10`) | `-0.6661 ± 0.0236` `[-0.683, -0.649]` | `+0.3768 ± 0.0111` `[+0.369, +0.385]` | `0.1746` | `0 / 0 / 0` (`0/9`) | `+0.143 / +0.167` | `+0.860 / +0.365` |
| `Stage2:W1_tau8_matchA1` (`10`) | `-0.7881 ± 0.0041` `[-0.791, -0.785]` | `+0.3142 ± 0.0053` `[+0.310, +0.318]` | `0.0694` | `0 / 0 / 0` (`9/10`) | `-0.011 / +0.216` | `-0.241 / +0.427` |
| `Stage2:A1_tau4p5_Q40` (`10`) | `-0.7534 ± 0.0102` `[-0.761, -0.746]` | `+0.3915 ± 0.0039` `[+0.389, +0.394]` | `0.2143` | `0 / 0 / 0` (`0/9`) | `-0.205 / +0.204` | `-0.629 / +0.576` |
| `Stage2:A2_tau3p0_rm` (`10`) | `-0.3811 ± 0.0199` `[-0.395, -0.367]` | `+0.2744 ± 0.0024` `[+0.273, +0.276]` | `0.2180` | `0 / 0 / 0` (`0/10`) | `+0.034 / +0.210` | `+0.036 / +0.361` |
| `T8B:ref` (`3`) | `-0.6863 ± 0.0202` `[-0.736, -0.636]` | `+0.3777 ± 0.0050` `[+0.365, +0.390]` | `0.1655` | `0 / 0 / 0` (`0/2`) | `+0.143 / +0.169` | `+0.850 / +0.348` |
| `T8B:dflat` (`3`) | `-0.4490 ± 0.0045` `[-0.460, -0.438]` | `+0.3325 ± 0.0151` `[+0.295, +0.370]` | `0.1845` | `0 / 0 / 0` (`0/3`) | `+0.315 / -0.063` | `+0.837 / -0.822` |
| `T8B:drev` (`3`) | `-0.3929 ± 0.0122` `[-0.423, -0.363]` | `+0.2950 ± 0.0049` `[+0.283, +0.307]` | `0.1405` | `0 / 0 / 0` (`0/3`) | `+0.378 / -0.146` | `+0.698 / -0.852` |
| `T8B:rflat` (`3`) | `-0.7746 ± 0.0010` `[-0.777, -0.772]` | `+0.2803 ± 0.0028` `[+0.273, +0.287]` | `0.0536` | `0 / 0 / 0` (`1/3`) | `-0.431 / +0.202` | `-0.711 / +0.509` |
| `T8B:rrev` (`3`) | `-0.7682 ± 0.0004` `[-0.769, -0.767]` | `+0.2567 ± 0.0003` `[+0.256, +0.257]` | `0.0330` | `0 / 0 / 0` (`0/3`) | `-0.514 / +0.189` | `-0.739 / +0.494` |
| `EPH1_off` (`10`; `3` shared w/ `T8B:ref`) | `-0.6676 ± 0.0343` `[-0.692, -0.643]` | `+0.3774 ± 0.0084` `[+0.371, +0.383]` | `0.1701` | `0 / 0 / 0` (`0/8`) | `+0.144 / +0.167` | `+0.848 / +0.371` |
| `e2x_wesS0p5_wesM0p5` (`n=1`) | `-0.7885` | `+0.3425` | `0.0600` | `0 / 0 / 0` (`0/1`) | `-0.033 / +0.185` | `+0.553 / +0.643` |
| `e2x_wesS0p5_wpeM1p25` (`n=1`) | `-0.7162` | `+0.4105` | `0.2122` | `0 / 0 / 0` (`0/1`) | `+0.117 / +0.218` | `+0.780 / +0.542` |
| `e2x_wpeM1p5_wepM1p5` (`n=1`) | `-0.3996` | `+0.4121` | `0.2265` | `0 / 0 / 0` (`0/1`) | `+0.211 / +0.165` | `+0.920 / +0.468` |

### 2B. Secondary `O38S` Cohort (`45` distinct trajectories, `n = 5` per arm, strictly separate)

Every `O38S` arm fails `r_ab >= 0.6` and `r_gm >= 0.6` (`0/45` pass; [fig4_node0_o38s_secondary_cohort.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig4_node0_o38s_secondary_cohort.png)):
`pc_ref` (`-0.6862 ± 0.0147` / `+0.3760 ± 0.0053`), `pc_flat` (`-0.7749 ± 0.0012` / `+0.2783 ± 0.0034`), `pc_rev` (`-0.7683 ± 0.0003` / `+0.2569 ± 0.0006`), `v1` (`-0.7705 ± 0.0024` / `+0.2602 ± 0.0017`), `mt` (`-0.7698 ± 0.0010` / `+0.2631 ± 0.0016`), `mst` (`-0.7689 ± 0.0012` / `+0.2640 ± 0.0008`), `teo` (`-0.7702 ± 0.0008` / `+0.2620 ± 0.0015`), `chc` (`-0.7690 ± 0.0010` / `+0.2622 ± 0.0018`), `shape` (`-0.7666 ± 0.0028` / `+0.2692 ± 0.0033`).

---

## 3. Relative Ordering & Mechanism Survival (Seed-Paired + Holm-Bonferroni)

### 3A. Primary Cohort Mechanism Family (`7` Parametric Holm-Bonferroni Adjusted Contrasts)

> **Statistical Test Definitions:** `p_t` is the two-sided paired `t`-test `p`-value; `p_holm` is the **Holm-Bonferroni adjusted parametric paired-`t` `p`-value** across the 7 contrasts; `p_perm` is the **exact discrete two-sided sign-flip permutation `p`-value**, whose minimum achievable floor is $2/2^n$ (`0.2500` at $n=3$, `0.0625` at $n=5$, `0.001953` at $n=10$). For `A1 <= W1`, the signed contrast is `mean(W1) - mean(A1) = -0.0347` (i.e., `W1 < A1`, so `A1 <= W1` fails).

| Contrast | Mean Diff (`95% t-CI`) | Cohen's $d_z$ | `p_t` | Exact `p_perm` | `p_holm` (parametric) | Survival Status |
|---|---|---|---|---|---|---|
| `Inv1: Ref > A1 (r_ab)` (`n=10`) | `+0.0873` `[+0.0682, +0.1065]` | `+3.26` | `2.74e-6` | `0.0020` | `1.64e-5` | **SURVIVES (relative only; both < 0)** |
| `Inv2: ref vs dflat (r_gm)` (`n=3`) | `+0.0452` `[+0.0175, +0.0728]` | `+4.06` | `0.0196` | `0.2500` | `0.0499` | **PARTIAL (`p_perm=0.25` at `n=3`)** |
| `Inv2: ref vs drev (r_gm)` (`n=3`) | `+0.0826` `[+0.0611, +0.1042]` | `+9.52` | `0.0037` | `0.2500` | `0.0146` | **QUALIFIED (no `r_gm < 0` inversion; `+0.295`)** |
| `Inv3: ref > rflat (r_ab)` (`n=3`) | `+0.0883` `[+0.0387, +0.1378]` | `+4.42` | `0.0166` | `0.2500` | `0.0499` | **PARTIAL (`p_perm=0.25` at `n=3`; both < 0)** |
| `Inv3: ref > rrev (r_ab)` (`n=3`) | `+0.0819` `[+0.0311, +0.1327]` | `+4.00` | `0.0202` | `0.2500` | `0.0499` | **PARTIAL (`p_perm=0.25` at `n=3`; both < 0)** |
| `A1 <= W1 (W1 - A1 r_ab)` (`n=10`) | `-0.0347` `[-0.0443, -0.0251]` | `-2.59` | `1.83e-5` | `0.0020` | `9.13e-5` | **FAILS (`W1 < A1` under Node 0)** |
| `A2 > Ref (mid_gamma)` (`n=10`) | `+0.0435` `[+0.0349, +0.0521]` | `+3.61` | `1.17e-6` | `0.0020` | `8.16e-6` | **SURVIVES** |

### 3B. Secondary `O38S` Relative Ordering (`pc_ref` minus `8` non-ramp arms, `n=5`, Parametric Holm-Adjusted)

`pc_ref` retains a statistically significant relative advantage over all `8` non-ramp arms on both `r_ab` (`+0.0804` to `+0.0887`, parametric `p_holm = 1.28e-3` across all `8`; exact discrete sign-flip `p_perm = 0.0625` at $n=5$) and `r_gm` (`+0.0977` to `+0.1191`, parametric `p_holm = 2.94e-6` to `8.33e-6`; exact `p_perm = 0.0625`), even though all `9` arms remain negative in `r_ab`.

---

## 4. Burst-Conditioned & `500 ms` Window Stratification (`Stage 2`, `n = 40`)

`Stage2:Ref` smoothed total-E rate: `mean = 0.7223 Hz`, `sd = 0.5108 Hz`. Primary `k = 6 SD` threshold = `3.7873 Hz` (`k=4`: `2.7657 Hz`; `k=8`: `4.8090 Hz`; [fig3_node0_burst_and_reference.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig3_node0_burst_and_reference.png) Panel A). `Paired IB - Full` reports **unadjusted** per-arm paired-`t` `p_t` and exact `p_perm`:

| Arm (`k=6 SD`) | `n_with_bursts` / Duty | Burst Share `AB / GM` | Full `r_ab` | Interburst `r_ab` | Burst-Only `r_ab` | `500 ms` IB `r_ab` | Paired `IB - Full` (`p_t` / `p_perm`) |
|---|---|---|---|---|---|---|---|
| `Ref` | `2/10` / `0.0026` | `0.007 / 0.005` | `-0.6661` | `-0.6660` | `-0.6926` | `-0.6717` (`n_ib=10`) | `+0.0001` (`0.800` / `1.000`) |
| `A2_tau3p0_rm` | `10/10` / `0.1002` | `0.584 / 0.459` | `-0.3811` | `-0.3451` | `-0.4726` | `-0.3698` (`n_ib=10`) | `+0.0360` (`4.05e-6` / `0.0020`) |
| `A1_tau4p5_Q40` | `10/10` / `0.3173` | `0.858 / 0.787` | `-0.7534` | `-0.7301` | `-0.7637` | `-0.7535` (`n_ib=4`) | `+0.0233` (`3.99e-3` / `0.0059`) |
| `W1_tau8_matchA1` | `10/10` / `0.5406` | `0.854 / 0.927` | `-0.7881` | `-0.7727` | `-0.7869` | `-0.7837` (`n_ib=1`) | `+0.0154` (`7.27e-4` / `0.0039`) |

- **Robustness across `k in {4, 6, 8} SD`:** `A2` interburst excision produces a small positive lift (`+0.0389`, `+0.0360`, `+0.0387`; `p_perm <= 0.0039`) confirmed in taper-free `500 ms` windows (`-0.3510`, `-0.3698`, `-0.3619`). However, `A2_ib` remains `-0.3451` (failing `r >= 0.6`), and `A2_ib - Ref_full = +0.3210` (`95% CI [+0.3042, +0.3378]`, `p_t = 9.28e-12`) moves *away* from `Ref` (`-0.6661`) rather than restoring toward `Ref`.

---

## 5. Reference, Boundary, Anatomical Bracket & Cross-Spectral Sensitivity

- **12 Anatomical/Biophysical Brackets on `Stage2:Ref` (`fig2` Panel B + `V_ref`):** `r_ab` remains negative across every bracket (`-0.8250` in `morph_deep_l5l6` to `-0.2920` in `morph_l4_stellate`; `morph_l4_pyr = -0.6830`; `bounds_eph1 = -0.6855`; `pia_csf_wm_images = -0.3935`; `rm_shunted_3400 = -0.7324`; `ampa_70_30 = -0.6820`; `ampa_30_70 = -0.6562`; `disk_r400 = -0.7597`; `soma_scatter_75 = -0.7560`; `vref_-70 = -0.6593`; `vref_-55 = -0.6715`). Only `morph_l4_stellate` exceeds `0.60` on `r_gm` (`+0.6348`), while failing `r_ab` (`-0.2920`).
- **Recording-Reference Sensitivity (`fig3` Panel B):** Relative to `primary` Unipolar (`-0.6661 / +0.3768` on `Stage2:Ref`), **`CAR` worsens both metrics** (`-0.6941 / +0.3027`, $\Delta r_{\text{ab}} = -0.0280$, $\Delta r_{\text{gm}} = -0.0741$; and on `Stage2:A2`, `-0.3811 -> -0.4329`, $\Delta r_{\text{ab}} = -0.0518$). Only local spatial-derivative montages attenuate negative `r_ab` (`bipolar` `-0.3855 / +0.3367`, `1D CSD` `-0.0797 / +0.3695` on `Stage2:Ref`; `A2` `+0.0393 / +0.3439` under `1D CSD`), **without achieving `r_ab >= 0.6` or `r_gm >= 0.6` in any mode**.
- **3-Term Cross-Spectral Contributions:** Off-diagonal terms carry **`37.7%`** of `Stage2:Ref` `10–30 Hz` power (`diag 0.623`, `cross_within 0.095`, `cross_inter 0.282`) and **`49.9%`** of `W1` `10–30 Hz` power (`cross_inter 0.498`); removing cross-spectra (`r_ab_diag = -0.692` on `Stage2:Ref`) leaves the negative `r_ab` intact.

---

## 6. Preserved Negative & Unresolved Results + Epistemic Qualifications

1. **Preserved Negatives:** `0/68` primary and `0/45` `O38S` archives pass `r_ab >= 0.6` or joint `r >= 0.6` under converged Hagen 2016 `merge=1` unipolar projection; `Stage2:Ref` (`-0.6661`), `T8B:drev` (`r_gm = +0.2950`, losing `L- s015` `-0.852` gamma inversion), and `A1 <= W1` (`-0.7534` vs `-0.7881`) fail.
2. **Why `MIXED_OR_UNRESOLVED`:** Neither `RWS` (`L-`/`L+`) nor `Route A` (`3`-comp `50 um`) reproduces the converged Hagen 2016 `merge=1` profile (`L23E`+`L4E` superficial/middle `10–30 Hz` sink/source dominance drives `r_ab < 0`). Simultaneously, `morph_l4_stellate` (`r_gm = +0.635`) and `1D CSD` (`r_ab = -0.080` vs `-0.666`) show substantial forward-operator and reference sensitivity.
3. **Epistemic Qualifications:** (a) Independent units = `65` distinct primary + `45` distinct `O38S` (`e2x` is `n=1` per config); (b) Parseval linearity does not establish biological burst identity; (c) Hagen 2016 cat V1 reduced profiles (`merge=1`) are not macaque 3D morphologies; (d) `LFPy`/`NEURON` remain absent on `vlix`.

---

## 7. Prioritized Subsequent Mechanistic Investigations (**PROPOSAL ONLY — NOT AUTHORIZED**)

> **Note:** `Auth C`, `EPH-2`, new spiking simulations, `D8`, and the omission firewall remain **ON HOLD / UNCHANGED**. The priorities below are derived strictly from Node 0 evidence and are **not authorized for execution**:

1. **Priority 1 — Superficial vs. Deep E/I Conductance Balance (`L23E`/`L4E` vs. `L5E` `10–30 Hz` dominance):** Node 0 `fig1` shows that `Stage2:Ref`'s negative `r_ab` (`-0.6661`) arises from excess superficial `L23E`/`L4E` `10–30 Hz` transmembrane current relative to `L5E`. Quantifying per-population current-source density contributions (`S`, `M`, `D`) in saved `Stage 2` / `O38S` archives (zero new simulations) or testing deep-dominant drive / dendritic-targeting regimes (`Auth C` / `GEOM-R2`) directly targets the primary physical bottleneck.
2. **Priority 2 — `L4E` Morphological Composition & Recording Reference Matching:** `morph_l4_stellate` was the sole bracket lifting `r_gm` above `0.60` (`+0.6348`), and `1D CSD` shifted `r_ab` by `+0.586` (`-0.666` $\to$ `-0.080`). Before any new `PVE-KIN-2` campaign, verify whether empirical `PROTO` (`lansa_lfp_Y.json`) contains unipolar vs. local-referenced components and whether `L4` stellate/pyramidal weighting + `L5E`/`L6E` deep return currents alter `Inv2` (`drev`) gamma sensitivity.
3. **Priority 3 — `A2`/`PVE-KIN-2` Burst-Gated vs. Tonic Regimes (Deferred pending Priority 1–2):** Because `A2` interburst excision only shifts `r_ab` by `+0.036` (`-0.381` $\to$ `-0.345`), burst dynamics alone do not explain the `Stage2:Ref` negative `r_ab` under Hagen 2016 projection.

---

## 8. Figures & Independent Scientific Review Receipts

- [fig1_node0_spectrolaminar_profiles.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig1_node0_spectrolaminar_profiles.png)
- [fig2_node0_mechanism_ordering_and_brackets.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig2_node0_mechanism_ordering_and_brackets.png)
- [fig3_node0_burst_and_reference.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig3_node0_burst_and_reference.png)
- [fig4_node0_o38s_secondary_cohort.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/node0_replay/figures/fig4_node0_o38s_secondary_cohort.png)
- **Non-Writer Pre-Seal Reviewer (`42c16cb5`):** **`Verdict: ACCEPT`** (`6/6` unit tests pass; prospective operator, brackets, burst/cross-spectral partitions, sampling-unit independence, and fail-closed stop states verified).
- **Non-Writer Biophysical & Arithmetic Auditor (`742ce522`):** **`Verdict: ACCEPT`** (every receipt and table verified against `summary.json`; `D8` PDF SHA-256 `abb150e5...` and frozen/sealed paths unchanged; `0` `text_overlaps` across all 4 figures).
- **Non-Writer Adversarial Statistical & Mechanistic Critic (`118e92c8`):** **`Verdict: ACCEPT`** (paired tests, `n=3` `p_perm = 0.2500` honesty, Holm corrections, `n=1` `e2x`, `O38S` separation, burst confounders, and `PROPOSAL ONLY` §7 boundary verified).
