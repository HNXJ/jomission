# Forward-LFP (`Route A`) Evidence Packet & Mechanistic Survival Audit (2026-12-06)

> **Status & Scope:** Zero new spiking simulations. Replays `65/65` SHA-256-verified `.npz`/`.json` archives (`max_abs_diff = 0.0` vs sealed [summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/forward_lfp_route_a/summary.json); `max_abs_diff = 9.99e-16` on `t8b_ref_n4000_s1_T8` between `L- s015` and canonical `e2_motif_figure.rws`). **Outcome:** **`OBSERVATION_MODEL_SENSITIVE`** (`verdict_or_sign_flip=True`, `max_abs_delta_vs_rws_015=0.7704`). **Auth C**, **`EPH-2`**, frozen **`D8`** manuscript ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), and repository manifest architecture remain untouched.

---

## 1. Route A Spectrolaminar Profiles vs. Empirical `PROTO`, `L-` (RWS), and `L+`

- **Figure:** [fig1_route_a_spectrolaminar_profiles.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/forward_lfp_route_a/figures/fig1_route_a_spectrolaminar_profiles.png)
- **Empirical `PROTO` (`11` macaque areas, unipolar LFP):** Smooth monotonic `10–30 Hz` rise (`0.541` at `-0.60` to `0.915` at `+0.30`) and broad `50–150 Hz` superficial-to-middle peak (`0.897` at `-0.20`, `0.863` at `-0.10`, staying `0.582–0.739` deeply below L4 `+0.05..+0.40`; `0` sharp notches).
- **Canonical RWS (`L-`, $\sigma = 0.15$) & True-sign `L+` (`Stage2:Ref`, `n=10`):** Gaussian monopole smearing (`sigma = 0.15 = 262.5 um`) merges `M` (`0.00`) and `D` (`+0.30`) into a smooth deep `10–30 Hz` plateau (`r_ab = 0.860 ± 0.042` for `L-`, `0.891 ± 0.029` for `L+`) despite `M > D` in `10–30 Hz` conductance power, while `50–150 Hz` peaks sharply at `S` (`-0.40`, `r_gm = 0.365 ± 0.055` for `L-`, `0.261 ± 0.073` for `L+`).
- **Canonical Route A (`3`-comp Kirchhoff dipole, `r_lat = 50 um`, `Stage2:Ref`, `n=10`):** Collapses `r_ab` to **`0.1434 ± 0.0214`** (`diag`: `0.2251`) and `r_gm` to **`0.1672 ± 0.0138`** (`diag`: `0.1577`), while `mid_gamma` rises (`0.245 -> 0.3166 ± 0.0172`):
  1. **`D` apical projection (`+150 um`, depth `-0.086`):** Projects **`22.3%`** (`D_PV`) to **`28.7%`** (`D_SST`) of `D`'s total `|K|^2` onto contact `-0.10` (`25 um` away; **`38.0% / 49.2%`** across all superficial contacts `< 0.0`), creating a spurious `10–30 Hz` and `50–150 Hz` peak above L4.
  2. **Zero-crossing canyons:** Dipole polarity reversals produce near-zero power notches at `-0.45` (`S`), `-0.05` (`M`), and `+0.10` (`D`, `1.6e-5` of peak), breaking `PROTO`'s smooth `+0.05..+0.20` plateau.

---

## 2. Quantitative Gamma and Alpha-Beta Agreement Across Conditions

- **Figure:** [fig2_route_a_condition_agreement.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/forward_lfp_route_a/figures/fig2_route_a_condition_agreement.png) | **Source:** [evidence_packet_data.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/forward_lfp_route_a/evidence_packet_data.json)

| Group (`n`) | Route A `r_ab` (diag) | Route A `r_gm` (diag) | Route A `mid_gamma` | `cross / halves` | `L- s015` (`r_ab / r_gm / mid`) | `L+ s015` (`r_ab / r_gm / mid`) |
|---|---|---|---|---|---|---|
| `T8B:ref` (`3`) | `0.143 ± 0.014` (`0.216`) | `0.169 ± 0.010` (`0.160`) | `0.318 ± 0.014` | `0/3 / 3/3` | `0.850 / 0.348 / 0.260` | `0.887 / 0.218 / 0.429` |
| `T8B:dflat` (`3`) | `0.315 ± 0.007` (`0.379`) | `-0.063 ± 0.013` (`-0.090`) | `0.352 ± 0.002` | `0/3 / 2/3` | `0.837 / -0.822 / 0.206` | `0.847 / -0.833 / 0.224` |
| `T8B:drev` (`3`) | `0.378 ± 0.010` (`0.385`) | `-0.146 ± 0.001` (`-0.152`) | `0.327 ± 0.003` | `1/3 / 2/3` | `0.698 / -0.852 / 0.048` | `0.716 / -0.854 / 0.057` |
| `T8B:rflat` (`3`) | `-0.431 ± 0.013` (`-0.464`) | `0.202 ± 0.004` (`0.201`) | `0.124 ± 0.014` | `0/3 / 3/3` | `-0.711 / 0.509 / 0.215` | `-0.675 / 0.531 / 0.206` |
| `T8B:rrev` (`3`) | `-0.514 ± 0.002` (`-0.521`) | `0.189 ± 0.005` (`0.195`) | `0.050 ± 0.006` | `0/3 / 3/3` | `-0.739 / 0.494 / 0.105` | `-0.735 / 0.505 / 0.110` |
| `Stage2:Ref` (`10`) | `0.143 ± 0.021` (`0.225`) | `0.167 ± 0.014` (`0.158`) | `0.317 ± 0.017` | `3/10 / 7/10` | `0.860 / 0.365 / 0.245` | `0.891 / 0.261 / 0.391` |
| `Stage2:A2_tau3p0_rm` (`10`) | `0.034 ± 0.063` (`-0.001`) | `0.210 ± 0.009` (`0.205`) | `0.347 ± 0.002` | `0/10 / 9/10` | `0.036 / 0.361 / 0.648` | `-0.007 / 0.345 / 0.629` |
| `Stage2:A1_tau4p5_Q40` (`10`) | `-0.205 ± 0.086` (`-0.228`) | `0.204 ± 0.008` (`0.183`) | `0.244 ± 0.053` | `0/10 / 9/10` | `-0.629 / 0.576 / 0.373` | `-0.390 / 0.267 / 0.352` |
| `Stage2:W1_tau8_matchA1` (`10`) | `-0.011 ± 0.022` (`-0.023`) | `0.216 ± 0.009` (`0.220`) | `0.278 ± 0.032` | `3/10 / 7/10` | `-0.241 / 0.427 / 0.627` | `0.420 / 0.394 / 0.555` |
| `EPH1_off:off` (`10`) | `0.144 ± 0.020` (`0.224`) | `0.167 ± 0.022` (`0.157`) | `0.316 ± 0.014` | `3/10 / 9/10` | `0.848 / 0.371 / 0.244` | `0.884 / 0.244 / 0.396` |

- **Key quantitative shifts:** (i) `T8B:dflat/drev` flips Route A `r_gm` negative (`-0.063 / -0.146`) while *raising* `r_ab` (`0.143 -> 0.315 -> 0.378`) and holding `mid_gamma` falsely at `0.352 / 0.327` via `D`'s apical tuft; (ii) `Stage2:A1` already collapses under true-sign `L+` (`r_gm = 0.267 ± 0.298 < W1 0.394`) and drops below `Ref` in Route A `mid_gamma` (`0.244 < 0.317`); (iii) `Stage2:A2` hits Route A's pure-`M` geometric `mid_gamma` ceiling (`0.347 ± 0.002` vs `M_PV` kernel ceiling `0.335`) while preserving `r_ab` collapse (`0.034`).

---

## 3. Five-Axis Sensitivity & Cross-Spectral Contributions (`Stage2:Ref`, `n=10`)

- **Figure:** [fig3_route_a_sensitivity_and_cross_decomp.png](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/forward_lfp_route_a/figures/fig3_route_a_sensitivity_and_cross_decomp.png)
- **Morphology (`M_stellate` vs `M_star_pyramidal`):** Collapses `Ref` `r_gm` (`0.167 -> 0.059`, `mid_gamma 0.317 -> 0.148`) and drops `A2` `mid_gamma` `0.347 -> 0.065` (`-81%`), confirming `M` pyramidal dipole necessity in Route A.
- **Synaptic placement:** Sealed `eph1_planes` crashes `Ref` `r_ab` (`0.143 -> -0.008`, `10/10` crossings) and `mid_gamma` (`0.317 -> 0.196`). Post-seal diagnostic asymmetric `AMPA` (`[0.8, 0, 0.2]` / `[0.2, 0, 0.8]`) shifts `Ref` by only `<= 0.017` (`r_ab = 0.157 / 0.137`, `r_gm = 0.151 / 0.184`) because `Ref` is already `99.3%` (`20 Hz`) and `97.0%` (`80 Hz`) GABA-driven in Route A.
- **Driving force (`V_ref in {-70, -65, -60, -55} mV`) & membrane shunting (`tau_eff = 3.4 ms`):** Shifts `Ref` `r_ab/r_gm` by `<= 0.0065` (`<= 0.010` including `mid_gamma`; `V_ref`: `r_ab = 0.147 -> 0.141`, `r_gm = 0.162 -> 0.171`; `tau_eff`: `0.137 / 0.169`) due to `99.3%` GABA dominance and `G_AX_NS = 50 nS` electrotonic compactness.
- **Conductivity & lateral projection:**
  - *Sealed uniform `sigma_e` (`0.2, 0.3, 0.5 S/m`):* Exact normalization invariance (`r_ab/r_gm` delta `< 1e-12`), while absolute power scales identically as $1/\sigma_e^2$ (`2.25x` at `0.2`, `0.36x` at `0.5`).
  - *Sealed `r_lat = 100 um`:* Doubles `Ref` `r_ab` (`0.143 -> 0.288`, `mid_gamma -> 0.495`) and lifts `A2` `r_gm` (`0.210 -> 0.312`) by softening `50 um` monopole spikes.
  - *Post-seal diagnostics (`pia-CSF/WM images` & `aniso sigma_z/sigma_r = 2`):* `pia-CSF/WM` shifts `Ref` (`r_ab = 0.169`, `r_gm = 0.147`); `aniso = 2` widens axial footprint (`r_ab = 0.206`, `mid_gamma = 0.399`).
- **Cross-spectral 3-term decomposition (`P_full = P_diag + P_cross_within + P_cross_inter`):**
  - `Stage2:Ref`: `diag (r_ab=0.2251, r_gm=0.1577, mid=0.2924)` $\to$ `+within (0.1834, 0.1503, 0.3201)` $\to$ `full (0.1434, 0.1672, 0.3166)`. Inter-module `(M, D)` apical coherence at `-0.10` pulls `r_ab` down by `-0.040`, while within-module `AMPA+PV` vs `SST` interference pulls `r_ab` down by `-0.042`.
  - `Stage2:A1`: cross terms supply `58%` (`57.8%`) of `A1`'s `r_gm` gain over `Ref` (`0.1828 -> 0.2040`).

---

## 4. Mechanistic Survival Audit & OCMA Independent Criticism

| Prior Claim | Survival Status | Evidence & OCMA Qualification |
|---|---|---|
| `T8B` density (`dflat/drev`) vs ratio (`rflat/rrev`) dissociation | **Requires qualification** | Directional signs survive, but orthogonality breaks under Route A (`dflat/drev` raises `r_ab` to `0.315/0.378` and keeps `mid_gamma ~0.33–0.35` via `D` apical leak). |
| `O38S` empirical U-shaped generalization (`0/30` pass) | **Requires qualification** | Tested only under RWS (`L-`, `s=0.15`); lacks `Route A` / unipolar physical-kernel replay and `1/N_pre` drive separation. |
| `P0` spiking-to-readout inversion (`D > M > S` spikes vs `S > M, D` RWS) | **Requires qualification** | Negative spiking deficit (`D > M > S`, `mid_gamma` below Poisson floor) **survives**; positive `S > M, D` `r_ab` readout depends on RWS monopole weighting. |
| Sole positive `e2x` run (`0.643 -> 0.411` under `L+`) | **Collapsed** | Fails `crossing_2se`, sits below Poisson `mid_gamma` null (`z = -22.80`), collapses under `L+` (`0.411`), and relies on `G/A = 0.188` AMPA excess. |
| `PVE-KIN-1b` Stage 1 (isolated `M` `+8.31 / +12.74 dB` gamma) | **Survives** (local) | Robust paired-seed (`n=10`, `p_Holm=0.0078`) local `M` modulation gain; broadband/beta-shifted (`dom_freq [5, 51 Hz]`) rather than pure narrowband `65 Hz`. |
| `PVE-KIN-1b` Stage 2 (`A1` vs `A2` coupled) | **`A1` Collapsed; `A2` Requires qualification** | `A1` loses to `W1` under both `L+` (`0.267 < 0.394`) and Route A (`0.204 < 0.216`). `A2` `M` gamma gain (`M_stellate -81%`) & `r_ab` collapse survive, but hits Route A's `~0.335` notch ceiling. |
| `EPH-1` attenuation chain (`0.204–0.940 mV/mm`, `K_eph,I=0`, twin decorr.) | **Unresolved / Collapsed** | `D2`/`D7` internal measurements hold, but `H06` causal generalization is untested and `eph1_planes` placement itself crashes `r_ab` (`-0.013` in `EPH1_off:off`, `-0.008` in `Stage2:Ref`). |

**OCMA Dual-Critic Alternative Explanations (for why both RWS and Route A mis-specify unipolar `PROTO`):**
1. **RWS (`L-`) artifacts:** Non-conservative monopoles (`\sum I_k != 0`), artificial `6 ms` delay (`180 deg` at `83 Hz` inflating `A1`/`e2x`), and unphysical `N_u^2` gain amplification.
2. **Route A (`3`-comp, `r_lat = 50 um`) artifacts:** (a) **`G_AX_NS = 50 nS` compactness + `3`-comp teleportation** (physical `D` trunk `g_ax ~ 4.85 nS`, `10x` smaller; `3` nodes force `39%` of injected `D_PV` synaptic current, or `53%` of net somatic transmembrane current, to jump `675 um` to `+150 um`); (b) **`50 um` point-line singularity** vs `R_m = 124–198 um` column discs + soma scatter (creating `46–61,400x` zero-crossing notches vs smooth unipolar `PROTO`); (c) **`11.7x` (`20 Hz`) / `11.0x` (`80 Hz`) symmetric-AMPA quadrupole self-cancellation** (`[0.5, 0, 0.5]` vs `COMP_FRAC = [0.35, 0.25, 0.40]`); (d) **Unipolar vs bipolar/CSD referencing** (`PROTO` is distant-referenced unipolar LFP; `r_lat=100` already doubles `Ref` `r_ab` `0.143 -> 0.288`).

---

## 5. Minimum Necessary Next Investigation (`Node 0` $\to$ Conditional `Node 1`)

1. **`Node 0` (Zero new spiking simulations — replay existing `65` + `e2x` + `O38S` `.npz` archives):**
   - Replace `r_lat = 50 um` point-lines and `3`-comp `50 nS` cables with a **distributed-column (`G_disc(dz; R_col)`, `R_col in {50, 150, 250, 400} um` + Gaussian soma scatter `sigma_z in {0, 75, 125} um`)**, **`N >= 15`-compartment physical `g_ax(L)` cable**, **asymmetric AMPA**, and **`pia-CSF/WM` boundaries**, scoring **unipolar `V`**, **bipolar `dV/dz`**, and **1D CSD** (both `max_z` and `mean_z` normalization).
   - **Pre-registered discrimination:**
     - *If `Ref` recovers `r_ab >= 0.60`, `r_gm >= 0.25`, `crossing >= 7/10` AND `T8B:drev` returns `r_gm <= -0.50` (`mid_gamma <= 0.20`) under physiological unipolar `(R_col, sigma_z)`*: then Route A's `r_ab` crash was a **`50 um` / `3`-comp artifact** (test `A2` under that winning unipolar kernel to separate dynamical `10–30 Hz` spillover).
     - *If `Ref` still fails across all physiological unipolar kernels*: permanently retire `RWS`, confirm **genuine circuit failure** to generate physical spectrolaminar LFP, and proceed ONLY to conditional `Node 1`.
2. **Conditional `Node 1` (Minimal simulation ONLY if `Node 0` leaves ambiguity, Auth C required):**
   - `1` paired seed saving exact `I_syn = sum g(E - V_j(t))` to resolve dynamic shunting vs `V_ref`, or a `2x2` `A2` decoupling probe (`<= 20` runs) if `Node 0` confirms genuine circuit failure.
