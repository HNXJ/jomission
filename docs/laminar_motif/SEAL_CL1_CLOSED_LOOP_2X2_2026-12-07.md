# Pre-Execution Seal: `CL1` Tier 1 Closed-Loop `2 × 2` Factorial (`CL1-AdEx`, 2026-12-07)

> **Authorization:** `Auth CL1` Tier 1 (`CL1-AdEx`) authorized by Hamm (`2026-12-07T00:10`) at exact SHA `c8defa4bebfe075fbff57cbdb35afdd50a42289e` per [PROTOCOL_CL1_CLOSED_LOOP_2X2_2026-12-06.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/PROTOCOL_CL1_CLOSED_LOOP_2X2_2026-12-06.md).
> **Status:** **PRE-EXECUTION SEALED BEFORE ANY SPIKING SIMULATION.**
> **Preserved Holds:** `Auth C` (`GEOM-R2` `12 s`, `PVE-KIN-2` execution), `EPH-2`, frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), sealed `node0_replay/` / `node0b_source_decomp/` / `node0c_factorial/`, and the omission firewall remain **ON HOLD / UNCHANGED**.

---

## 1. Locked Execution Engine & Provenance Contract

- **Repository:** `/mnt/d/repos/_jomission_clone_2` (branch `dev`, `git_dirty == False` required on every run).
- **Python & Engine:** `/home/hamm/.venvs/jomission058/bin/python` with `JAXFNE_SITE=/mnt/d/repos/_work/_temp_jaxfne_351f6048` (`jaxfne 0.5.9`, commit `351f6048`), `JAXFNE_EDGE_DELIVERY=event` (`RuntimeConfig(recurrent_backend="edge_list", edge_delivery="event")`), `JAX_PLATFORMS=cpu`, `float32`, `OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1`.
- **Integration Parameters:** `T = 8.0 s` (`80,000` steps at `dt = 0.1 ms`), post-discard analysis window `2.0–8.0 s` (`60,000` steps, `6 × 1000 ms` DPSS windows with `NW = 4.0`, `1–150 Hz`).
- **Realized Voltage Recording (`C4`):** `jaxfne 0.5.9` `simulate_adex` executes with `record_v=True`. Each worker extracts per-layer mean and SD of excitatory membrane potential `v_e_mean_mV` (`[80000, 3]`) and `v_e_std_mV` (`[80000, 3]`) across `S/M/D` `E` cells, plus per-population post-discard mean/SD `V_m`, then immediately discards the `[80000, 14250]` full array before saving compact `.npz` archives to gitignored `outputs/lansa_cl1_tier1/`.
- **Stage2:Ref Parity Check (Smoke Gate):** Prior to the full `8 s` wave, a `1 s` `D0` run at `seed = 11` must match the first `10,000` steps of `outputs/pve_kin_1b_stage2/pve_kin1b_s2_Ref_s11.npz` (`counts` max diff `== 0`, `g_nS` max abs diff `< 1e-6`).

---

## 2. `2 × 2` Factorial Arms & Locked Observation Operator

- **Factor D (Circuit Drive Balance, `C1`, `C3`):**
  - `D0`: `e2_3unit_n4000_dens_k1_kd1_sst15` (`N = 14,250`, `triple_drive = None`, `tau_sst = 15.0 ms`).
  - `D1`: `e2_3unit_n4000_dens_k1_kd1_sst15_isomSm20_isomD20` (`S:SOM = -20.0 pA`, `D:SOM = +20.0 pA`, zero net current offset, identical neuron counts, connectivity, synaptic weights, and `tau_sst = 15.0 ms`).
- **Factor T (Dendritic `SST` Targeting in Locked $H_\psi$, `C7`):**
  - `T0`: `distal_apical`
  - `T1`: `basal`
  - Evaluated on the locked Hagen 2016 `merge=1` cable operator (`L5E_mean`, `R_a = 150.0 Ohm*cm`, `tau_sst = 15.0 ms`, `PASSIVE_CANON`) under **both** independently supported recording references: `unipolar_inf` and `ref_guide_tube_200um` (zero operator fitting/selection).
  - Primary analysis targets `D_GABA_SST` (`T_deep`); companion sub-design targets all-layer `S/M/D_GABA_SST` (`T_all`).
- **Current Coupling (`C4`):** Both fixed-voltage proxy $I_{\text{ref},c}(t) = g_c(t)(E_{r,c} - (-65.0))$ and closed-loop voltage-coupled current $I_{\text{real},c}(t) = g_c(t)(E_{r,c} - \bar{V}_{E,\text{layer}(c)}(t))$ are evaluated and reported side by side.
- **Disjoint Seed Splits (`C2`, `C8`):**
  - **Discovery:** `DISCOVERY_SEEDS = (1, 2, 3, 4, 5)` (`n = 5` paired seeds).
  - **Confirmation:** `CONFIRMATION_SEEDS = (6, 7, 8, 9, 10)` (`n = 5` paired seeds).
  - Total: `10` paired seeds (`20` `8 s` runs: `10 D0 + 10 D1`). Discovery and Confirmation are analyzed and reported strictly separately; pooled `s1..10` statistics are labeled exploratory only.

---

## 3. Five Observables, Eight Controls, Stop States & Outcome Criteria

- **Observables (`I_Q = Q_11 - Q_10 - Q_01 + Q_00`):**
  1. **Alpha–beta spike generation (`10–30 Hz`, `C5`):** population spike spectra per `(S, M, D) × (E, PV, SOM)`.
  2. **Gamma spike generation (`50–150 Hz`, `C5`):** population spike spectra per `(S, M, D) × (E, PV, SOM)`.
  3. **Compartmental current distribution (`C6`):** 6-block (`P_S, P_M, P_D, P_inter`, `P_D / P_S`) and synaptic/return (`K_syn`, `K_ret`) shares (`10–30 Hz`, `50–150 Hz`).
  4. **Burst occupancy (`OCMA k = 6 SD`):** burst duty cycle and burst LFP power share (`10–30 Hz`, `50–150 Hz`), with `k = 6 SD` threshold calibrated strictly within each split's `D0` arm.
  5. **Laminar field organization (`C7`):** `r_ab`, `r_gm`, `r_proto`, `mid_gamma`, `crossing_2se`, `halves_agree`.
- **Tier 1 Algebraic Negative Controls:** Under point `AdEx`, $H_\psi$ does not feed back onto spikes, so $\mathcal{I}_{\text{spike}} \equiv 0$ and $\mathcal{I}_{\text{burst}} \equiv 0$ identically; both must verify `< 1e-12` as exact internal consistency receipts.
- **Per-Run Fail-Closed Stop States:**
  - Any non-finite value in `counts`, `g_nS`, `lfp_pA`, `v_e_mean_mV`, or `v_e_std_mV`.
  - Any post-discard `E` population rate (`S_E, M_E, D_E`) outside `[0.1, 100.0] Hz`.
  - Any post-discard `v_e_mean_mV` outside `[-90.0, -35.0] mV`.
  - Any `max_kirchhoff_err >= 1e-12`, `6-block` / `K_syn+K_ret` / `burst Parseval` residual `>= 1e-12`, or `git_dirty != False`.
- **Deterministic Outcome Classification (evaluated on primary `D_GABA_SST` under `I_real` and `I_ref` across both locked references, requiring replication in both Discovery and Confirmation):**
  - `CL1_STOP_STATE_TRIGGERED`: any run fails a stop state.
  - `CL1_TIER1_RECOVERY_AND_INTERACTION`: at least one `(reference, current_mode)` primary cell achieves mean `r_ab >= 0.60` and `r_gm >= 0.60` in both Discovery and Confirmation, **and** shows replicated same-sign `p_perm_exact <= 0.0625` interaction $\mathcal{I}_{r_{\text{ab}}}$ or $\mathcal{I}_{r_{\text{gm}}}$.
  - `CL1_TIER1_NONZERO_INTERACTION_NO_RECOVERY`: no primary cell achieves joint `r_ab >= 0.60` & `r_gm >= 0.60` in both splits, **but** at least one primary observable (`r_ab`, `r_gm`, `mid_gamma`, or `P_D / P_S`) shows replicated same-sign `p_perm_exact <= 0.0625` interaction $\mathcal{I}_Q$ across Discovery and Confirmation (note: at `n = 5` paired seeds, the smallest possible two-sided exact sign-flip `p_perm_exact` is `2 / 2^5 = 1 / 16 = 0.0625`).
  - `CL1_TIER1_NULL_OR_UNREPLICATED`: neither joint recovery nor replicated interaction across Discovery and Confirmation.

---

## 4. Visualization Contract (`V0–V3`)

All four required paths resolve under `results/viz/lansa_cl1_tier1/`:
- `V0`: `results/viz/lansa_cl1_tier1/jaxfne_network_hspice.png` (constructed and inspected before simulation)
- `V1`: `results/viz/lansa_cl1_tier1/raster_initial_1000ms.png` (initial `1 s` smoke raster, inspected before full `8 s` wave)
- `V2`: `results/viz/lansa_cl1_tier1/raster_final.png` (`2000–3000 ms` post-discard raster, verbatim `V1` conventions)
- `V3`: `results/viz/lansa_cl1_tier1/atlas/index.html` (plus `fig1_cl1_dynamics_and_realized_charge.png`, `fig2_cl1_2x2_interactions_and_profiles.png`, `fig3_cl1_currents_bursts_and_split_replication.png`)
