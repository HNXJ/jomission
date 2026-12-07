# CL1 Tier 2 Architectural Qualification & Prospective Protocol (`CL1-2Comp`, 2026-12-07)

> **Status:** **QUALIFIED FOR ARCHITECTURAL REVIEW (`P0` + `P1`).** Zero Tier 2 network simulations executed and zero modifications made to `/mnt/d/repos/jaxfne`. Runtime implementation and scientific execution require separate owner authorization (`Auth CL1-T2`).
> **Tier 1 Closure:** Accepts `CL1_TIER1_NONZERO_INTERACTION_NO_RECOVERY` within its declared scope; closes Tier 1 without expanding point-neuron drive sweeps.
> **Preserved Holds:** `P2` (`PVE-KIN-2`), `Auth C` (`GEOM-R2` `12 s`), `EPH-2`, frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), and the omission firewall remain **ON HOLD / UNCHANGED**.

---

## 1. `P0-1`: Audit of Existing JaxFNE Multicompartment Capabilities

Read-only inspection of `/mnt/d/repos/jaxfne` (`main` `v0.5.10` `e44462f8` and `origin/dev` `v0.5.13` `4c82d022`):
1. **Point-neuron `AdEx` (`jaxfne/emitters_adex.py:36-49, 57-72, 223-277`):** Strictly single-compartment `(V, w, ref)` explicit Euler; no dendritic compartment, axial coupling, or compartment-resolved receptor routing.
2. **Multicompartment `HH` (`jaxfne/emitters_hh.py:427-466`, `jaxfne/_construct_hh.py:177-197`, `jaxfne/_model_simulate.py:2527-2545` on `main` `e44462f8` / `2779-2795` on `origin/dev` `4c82d022`):** `HHMorphology` supports arbitrary compartment trees for graded-`tanh` Hodgkin–Huxley neurons, but `Model.simulate()` explicitly refuses multicompartment `hh` runs, and it is incompatible with CAMINOS event-driven spiking `AdEx` networks.
3. **Jaxley bridge (`jaxfne/bridges.py:139-155`):** `schema_only_no_compartment_current_export` contract; not wired to CAMINOS `AdEx` event-list simulation.
- **Architectural conclusion:** A minimal 2-compartment somatic–dendritic `AdEx` (`AdEx2Comp`) applied to excitatory (`E`) cells (with `PV` and `SOM` remaining single-compartment) is the smallest sufficient mechanistic extension to test dendritic shunting feedback without building a general multicompartment simulator.

---

## 2. Tier 1 Closure & Realized-Charge Covariance Addendum

Per owner review of Tier 1 (`Auth CL1` at `efc2182`):
- **Statistical boundary:** At `n = 5` paired seeds, the minimum possible two-sided exact sign-flip permutation p-value is `2 / 2^5 = 0.0625`. Thus, the Tier 1 `P_D / P_S` (`10–30 Hz`) interaction (`p_perm = 0.0625` in Discovery and Confirmation) constitutes **directional replication**, not statistical confirmation at `p < 0.05`.
- **Exact realized-charge covariance decomposition (read-only on all 20 `outputs/lansa_cl1_tier1/*.npz` archives, `max_identity_rel_err = 4.530e-16`):**
  With inward-positive current $I_r(t) = g_r(t)(E_r - V_E(t))$, the realized-minus-reference charge discrepancy decomposes exactly as:
  $$Q_{\text{real},r} - Q_{\text{ref},r} = T \left[\bar{g}_r (V_{\text{ref}} - \bar{V}_E) - \operatorname{Cov}_t(g_r, V_E)\right]$$
  In Confirmation `D0` (`s6..10`), $\operatorname{Cov}_t(g_r, V_E)$ cancels **86.0%** of the mean-voltage shift on `D_GABA_SST` (`-1.465e6 pC` Mean-V vs `+1.260e6 pC` Cov; net `-0.205e6 pC`) and **68.3%** on `M_GABA_SST` (`-1.580e6 pC` vs `+1.079e6 pC`), while reinforcing `D_AMPA` (`-0.233e6 pC` Mean-V and `-0.103e6 pC` Cov, `30.7%` of total discrepancy). See [fig2](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier2_qual/fig2_tier1_charge_covariance_and_tier2_comparability.png) Panel A.

---

## 3. `P0-2`: Minimal `AdEx2Comp` Derivation & `Q1–Q8` Qualification Receipts

Implemented and qualified in [lansa_cl1_tier2_qual.py](file:///mnt/d/repos/_jomission_clone_2/scripts/lansa_cl1_tier2_qual.py) (`qual_summary.json`, `all_ok = True`, `VmHWM = 299.35 MB`):
- **State & Parameters:** State `(V_s, V_d, w, ref)` per `E` cell. Total CAMINOS `E` load (`C_tot = 200.0 pF`, `gL_tot = 10.0 nS`, `EL = -65.0 mV`, `VT = -50.0 mV`, `Delta = 2.0 mV`, `Vreset = -65.0 mV`, `tauw = 500.0 ms`, `a = 4.0 nS`, `b = 50.0 pA`, `Tref = 5.0 ms`) is partitioned by $\alpha \in (0, 1]$ (`alpha_soma = 0.5` -> `C_s = C_d = 100.0 pF`, `gL_s = gL_d = 5.0 nS`, conserving $\tau_m = 20.0\text{ ms}$ in both compartments), coupled by axial conductance $g_c \ge 0$ (`nS`) with $I_{\text{ax}} = g_c (V_d - V_s)$. Exponential spike initiation $I_{\text{exp}}(V_s) = g_{L,\text{tot}} \Delta_T \exp((V_s - V_T)/\Delta_T)$ preserves exact 1-compartment rheobase in the $g_c \to \infty$ limit.
- **Closed-form $2 \times 2$ semi-implicit solver:** Leak, synaptic conductances ($G_s, G_d$), and axial coupling $g_c$ are solved implicitly via the $2 \times 2$ determinant $\det = a_{11}a_{22} - a_{12}^2 > 0$ (with an exact uncoupled branch at `g_c == 0.0` so `V_s` is bitwise independent of dendritic conductances). During `ref > 0`, `V_s` is clamped to `V_reset` while `V_d` evolves coupled to `V_s = V_reset`. Extracellular dipole source is $p(t) = L_{\text{ax}} I_{\text{ax}}(t)$ with Kirchhoff-balanced transmembrane currents ($I_{m,s} + I_{m,d} = 0$).

| Control | Criterion | Observed Receipt ([qual_summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_tier2_qual/qual_summary.json)) | Status |
|---|---|---|---|
| `Q1`: $g_c = 0$ decoupling | Bitwise `0.0` somatic change under dendritic drive/synapses | `max |dV_s| = 0.0 mV`, `spike_diff = 0`, `max |I_ax| = 0.0 pA` (`max |dV_d| = 62.17 mV`) | **PASS** |
| `Q2`: $g_c \to \infty$ isopotential | Monotone $O(1/g_c)$ convergence to 1-comp (`< 5e-4 mV` at `1e6 nS`) | `max |V_s - V_d| = 8.437 -> 3.871 -> 0.763 -> 0.101 -> 0.0108 -> 1.103e-4 mV`; `max |V_s - V_1c| = 5.641e-5 mV`; `spikes: 1 == 1` | **PASS** |
| `Q3`: Passive impedance | Agreement with $Z(\omega) = [G + i\omega C]^{-1}$ across `5–120 Hz` | Monotone $O(\Delta t)$ halving: `0.1428 -> 0.0721 -> 0.0362 -> 0.0182` (`dt = 0.025 ms`) | **PASS** |
| `Q4`: Current conservation | Equal/opposite axial & Kirchhoff `< 1e-9 pA` while spiking | `max |I_m,s + I_m,d| = 7.560e-11 pA` across `7` spikes | **PASS** |
| `Q5`: $\Delta t$ convergence & covariance | Monotone `dt` convergence + `Cov` identity `< 1e-13` | `RMSE(V_d): 0.259 -> 0.121 -> 0.052 -> 0.020 mV`; `max_cov_err = 5.296e-16` | **PASS** |
| `Q6`: `JaxFNE` 1-comp reduction | Match `jaxfne.emitters_adex.adex_step` subthreshold & f–I | `sub_rmse = 9.396e-4 mV` (`100 pA`); `max f-I diff (0..400 pA) = 0.0 Hz` | **PASS** |
| `Q7`: Targeting positive control | Dendritic vs somatic `SST` alters somatic rate & `I_ax` (`g_c = 5, 10 nS`) | `g_c=5`: `|dr| = 1.5 Hz`, `I_ax RMS = 45.26 vs 19.18 pA`; `g_c=10`: `|dr| = 1.0 Hz`, `67.29 vs 28.23 pA` | **PASS** |
| `Q8`: Targeting negative control | Dendritic `SST` has `0.0` somatic effect at `g_c = 0` | `max |dV_s| = 0.0 mV`, `spike_diff = 0` (`mean |dV_d| = 9.83 mV`) | **PASS** |

See [fig1_adex2comp_q1_q8_qualification.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier2_qual/fig1_adex2comp_q1_q8_qualification.png) and [fig2_tier1_charge_covariance_and_tier2_comparability.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier2_qual/fig2_tier1_charge_covariance_and_tier2_comparability.png).

---

## 4. `P1-1`: Point-Neuron Reduction & Baseline Comparability

1. **Exact Isopotential Network Parity Gate (Pre-Execution):** Before running finite-$g_c$ Tier 2 networks, `D0` at `g_c = 1e6 nS` (`alpha = 0.5`, all synapses summed equivalently) must match Tier 1 `D0` (`1-comp` `Stage2:Ref`) on post-discard firing rates and `10–30 / 50–150 Hz` spike spectra.
2. **Finite-$g_c$ Somatic Load & Attenuation:** At `alpha = 0.5` (`gL_s = gL_d = 5.0 nS`):
   - `g_c = 5.0 nS`: $R_{\text{in},s} = 133.3\text{ M}\Omega$, dendritic-to-somatic steady-state attenuation $A_{d\to s} = g_c / (g_c + g_{L,d}) = 0.500$.
   - `g_c = 10.0 nS`: $R_{\text{in},s} = 120.0\text{ M}\Omega$, $A_{d\to s} = 0.667$.
   - Matched f–I curves (`0–400 pA`, `Q6`) shift smoothly from `13.0 Hz` (`g_c = 1e6 nS`, `I = 400 pA`) to `15.0 Hz` (`g_c = 10 nS`) and `16.0 Hz` (`g_c = 5 nS`) due to higher somatic $R_{\text{in},s}$. Baseline `D0_2comp` at `g_c in {5.0, 10.0} nS` will be calibrated/verified to satisfy Tier 2 stop states (`E` rate in `[0.1, 100.0] Hz`) before `D1` or `T0/T1` contrasts.

---

## 5. `P1-2`: Prospective Tier 2 `2 × 2` Factorial, Power & Aggregate Resource Gate

- **Design:** `D0 / D1` (`isomSm20_isomD20`) × endogenous `T0` (`SST -> D_E` dendrite) vs `T1` (`SST -> D_E` soma), with `AMPA` and `GABA_PV` routed to `D_E` dendrite/soma per `Q7`, plus locked Hagen 2016 `H_psi` (`unipolar_inf`, `ref_guide_tube_200um`). Tests whether endogenous dendritic shunting generates non-zero $\mathcal{I}_{\text{spike}}$, $\mathcal{I}_{\text{burst}}$, and laminar recovery (`r_ab, r_gm >= 0.60`).
- **Statistical Power Fix (eliminating Tier 1's $p_{\min} = 0.0625$ floor):** Disjoint **Discovery (`s1..6`, `n = 6`)** and **Confirmation (`s7..12`, `n = 6`)** paired seeds, giving exact two-sided sign-flip $p_{\min} = 2 / 2^6 = 0.03125 < 0.05$ independently in each split (`24` runs for `D0/D1` × `T0/T1` paired across `12` seeds = `48` runs total, or `n = 8` per split if `p_min = 0.0078` is desired).
- **Mandatory Aggregate Memory & Concurrency Gate:** Tier 1 workers consumed `8.66–8.71 GB` `VmHWM` each (`~87 GB` aggregate across `10` workers), largely from materializing `[80000, 14250]` `V_m`. Tier 2 **must**:
  1. Compute per-layer `V_s` and `V_d` mean/SD via online streaming inside the simulation scan or chunked host reduction (never holding `[80000, 2*N]` in memory), AND
  2. Run a pre-wave concurrency benchmark (`k = 2, 4, 6` concurrent workers) recording per-process `PSS` (`/proc/<pid>/smaps_rollup`), `VmHWM`, and host `/proc/meminfo` `MemAvailable` drop before launching any production wave.
- **Visualization (`V0–V3`) & Authorization:** All 4 `V0–V3` stages (`manifests/visualization_contract.json`) and `C1–C8` controls apply. **Implementation of `AdEx2Comp` in `jaxfne` and Tier 2 network runs await explicit `Auth CL1-T2` from Hamm.**
