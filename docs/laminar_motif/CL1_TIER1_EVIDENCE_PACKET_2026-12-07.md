# Evidence Packet: `CL1` Tier 1 Closed-Loop `2 × 2` Factorial (`CL1-AdEx`, 2026-12-07)

> **Authorization:** `Auth CL1` Tier 1 (`CL1-AdEx`) authorized by Hamm (`2026-12-07T00:10`) at `c8defa4bebfe075fbff57cbdb35afdd50a42289e`.
> **Pre-Execution Seal:** [SEAL_CL1_CLOSED_LOOP_2X2_2026-12-07.md](file:///mnt/d/repos/_jomission_clone_2/docs/laminar_motif/SEAL_CL1_CLOSED_LOOP_2X2_2026-12-07.md) committed and pushed at `5f31cbd` before any spiking simulation.
> **Outcome:** **`CL1_TIER1_NONZERO_INTERACTION_NO_RECOVERY`** (`0` joint recovery cells; `P_D / P_S` (`10–30 Hz`) under `I_real` shows replicated negative `2 × 2` interaction across Discovery and Confirmation in both locked references, while Discovery field-correlation interactions do not replicate in Confirmation).
> **Preserved Holds:** `Auth C` (`GEOM-R2` `12 s`, `PVE-KIN-2` execution), `EPH-2`, frozen `D8` ([main.pdf](file:///mnt/d/repos/_jomission_clone_2/paper/jomission_lansa/main.pdf)), sealed `node0_replay/` / `node0b_source_decomp/` / `node0c_factorial/`, and the omission firewall remain **ON HOLD / UNCHANGED**.

---

## 1. Provenance, Parity & Visualization Contract (`V0–V3`)

- **Engine & Runtime:** `jaxfne 0.5.9` (`/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `edge_delivery = event`, `device = cpu:0`, `float32`, `T = 8.0 s` (`discard = 2.0 s`, `dt = 0.1 ms`), `record_v = True`.
- **Stage2:Ref Parity Smoke (`1 s`, `D0 s11` vs. frozen `pve_kin1b_s2_Ref_s11.npz[:10000]`):** `counts_max_diff = 0`, `g_nS_max_abs_diff = 0.0` (bitwise exact).
- **Resource & Numerical Receipts ([summary.json](file:///mnt/d/repos/_jomission_clone_2/results/lansa_nulls/cl1_closed_loop_2x2/summary.json)):**
  - `20` `8 s` runs (`D0`, `D1` × seeds `1..10`), `0` stop-state triggers, worker `VmHWM` `8659.13–8707.70 MB`, wall time `382.52–429.48 s`, `analyze_vmhwm_mb = 465.02 MB`.
  - `max_kirchhoff_err = 3.360e-13`, `max_decomp_rel_err = 8.809e-16`, `max_block6_rel_err = 1.306e-15`, `max_burst_parseval_err = 1.604e-15`, `max_abs_I_spike = 0.0`, `max_abs_I_burst = 0.0`, `all_ok = True`.
- **Visualization Contract (`V0–V3`, `0` text overlaps verified on `V2` and `V3` PNGs):**
  - `V0`: [jaxfne_network_hspice.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/jaxfne_network_hspice.png)
  - `V1`: [raster_initial_1000ms.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/raster_initial_1000ms.png)
  - `V2`: [raster_final.png](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/raster_final.png)
  - `V3`: [atlas/index.html](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/atlas/index.html) ([fig1](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/fig1_cl1_dynamics_and_realized_charge.png), [fig2](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/fig2_cl1_2x2_interactions_and_profiles.png), [fig3](file:///mnt/d/repos/_jomission_clone_2/results/viz/lansa_cl1_tier1/fig3_cl1_currents_bursts_and_split_replication.png))

---

## 2. Laminar Field Outcomes (`2 × 2`, Discovery `s1..5` vs. Confirmation `s6..10`)

### 2.1 Primary `D_GABA_SST` Targeting under Closed-Loop Realized Current (`I_real`)

| Split | Reference | Metric | `Q00 (D0,T0)` | `Q10 (D1,T0)` | `Q01 (D0,T1)` | `Q11 (D1,T1)` | $\mathcal{I}_Q$ | `p_perm` |
|---|---|---|---|---|---|---|---|---|
| Discovery (`n=5`) | `unipolar_inf` | `r_ab` | `-0.5308` | `-0.5091` | `-0.5293` | `-0.5085` | `-0.0008` | `0.8125` |
| Discovery (`n=5`) | `unipolar_inf` | `r_gm` | `+0.3534` | `+0.3454` | `+0.2720` | `+0.2436` | `-0.0205` | `0.0625` |
| Discovery (`n=5`) | `unipolar_inf` | `mid_gamma` | `+0.1967` | `+0.2015` | `+0.2386` | `+0.2482` | `+0.0048` | `0.1250` |
| Discovery (`n=5`) | `ref_guide_tube_200um` | `r_ab` | `-0.1847` | `-0.1568` | `-0.2683` | `-0.2613` | `-0.0209` | `0.1250` |
| Discovery (`n=5`) | `ref_guide_tube_200um` | `r_gm` | `+0.4498` | `+0.4365` | `+0.3688` | `+0.3321` | `-0.0234` | `0.0625` |
| Discovery (`n=5`) | `ref_guide_tube_200um` | `mid_gamma` | `+0.2326` | `+0.2388` | `+0.2554` | `+0.2644` | `+0.0029` | `0.0625` |
| **Confirmation (`n=5`)** | `unipolar_inf` | `r_ab` | `-0.4893` | `-0.4850` | `-0.4904` | `-0.4867` | `-0.0005` | `1.0000` |
| **Confirmation (`n=5`)** | `unipolar_inf` | `r_gm` | `+0.3521` | `+0.3524` | `+0.2719` | `+0.2725` | `+0.0003` | `1.0000` |
| **Confirmation (`n=5`)** | `unipolar_inf` | `mid_gamma` | `+0.1991` | `+0.2012` | `+0.2393` | `+0.2393` | `-0.0022` | `0.7500` |
| **Confirmation (`n=5`)** | `ref_guide_tube_200um` | `r_ab` | `-0.1465` | `-0.1309` | `-0.2448` | `-0.2321` | `-0.0029` | `0.8750` |
| **Confirmation (`n=5`)** | `ref_guide_tube_200um` | `r_gm` | `+0.4478` | `+0.4399` | `+0.3661` | `+0.3566` | `-0.0016` | `0.8750` |
| **Confirmation (`n=5`)** | `ref_guide_tube_200um` | `mid_gamma` | `+0.2364` | `+0.2361` | `+0.2570` | `+0.2527` | `-0.0040` | `0.6250` |

### 2.2 Fixed-$V_{\text{ref}}$ Proxy (`I_ref`) & Companion All-Layer `S/M/D_GABA_SST` (`I_real`)

- **Fixed-$V_{\text{ref}} = -65\text{ mV}$ (`I_ref`, primary `D_GABA_SST`):**
  - Discovery `unipolar_inf`: `r_ab` (`-0.6862, -0.6675, -0.5818, -0.5571`, $\mathcal{I} = +0.0059$, `p_perm = 0.1875`); `r_gm` (`+0.3760, +0.3798, +0.2959, +0.2761`, $\mathcal{I} = -0.0237$, `p_perm = 0.0625`).
  - Confirmation `unipolar_inf`: `r_ab` (`-0.6489, -0.6404, -0.5350, -0.5276`, $\mathcal{I} = -0.0011$, `p_perm = 0.9375`); `r_gm` (`+0.3787, +0.3774, +0.2971, +0.2971`, $\mathcal{I} = +0.0014$, `p_perm = 0.7500`).
  - Discovery `ref_guide_tube_200um`: `r_ab` (`-0.3041, -0.2633, -0.3373, -0.3209`, $\mathcal{I} = -0.0243$, `p_perm = 0.1250`); `r_gm` (`+0.5079, +0.5094, +0.4184, +0.3873`, $\mathcal{I} = -0.0326$, `p_perm = 0.0625`).
  - Confirmation `ref_guide_tube_200um`: `r_ab` (`-0.2490, -0.2316, -0.2985, -0.2840`, $\mathcal{I} = -0.0030$, `p_perm = 0.8750`); `r_gm` (`+0.5120, +0.5016, +0.4156, +0.4028`, $\mathcal{I} = -0.0024$, `p_perm = 0.6875`).
- **Companion all-layer `S/M/D_GABA_SST` (`I_real`):** Switching all-layer `SST` to `basal` (`T1`) flips `r_ab` positive in both splits (`+0.2817 / +0.2937` Disc and `+0.2923 / +0.2986` Conf under `unipolar_inf`; `+0.3481 / +0.3586` Disc and `+0.3571 / +0.3613` Conf under `ref_guide_tube_200um`), but `r_gm` drops to `~ +0.29–0.31` and all interactions fail replication (`p_perm >= 0.125` Disc, `p_perm >= 0.5625` Conf across `r_ab`, `r_gm`, and `mid_gamma`).

---

## 3. Compartmental Currents, Realized Charge, Spikes & Bursts (`C1–C8`)

### 3.1 Compartmental Power Distribution (`C6`, `I_real`, Primary `D_GABA_SST`)

| Split | Reference | `P_S` (`Q00/Q10/Q01/Q11`) | `P_D` (`Q00/Q10/Q01/Q11`) | `P_D / P_S` (`10–30 Hz`) | $\mathcal{I}_{P_D/P_S}$ (`10–30 Hz`) | `p_perm` |
|---|---|---|---|---|---|---|
| Discovery | `unipolar_inf` | `0.261 / 0.229 / 0.415 / 0.386` | `0.396 / 0.434 / 0.193 / 0.218` | `1.5345 / 1.9269 / 0.4674 / 0.5725` | **`-0.2874`** | **`0.0625`** |
| **Confirmation** | `unipolar_inf` | `0.260 / 0.230 / 0.421 / 0.390` | `0.415 / 0.437 / 0.199 / 0.218` | `1.6097 / 1.9083 / 0.4746 / 0.5604` | **`-0.2127`** | **`0.0625`** |
| Discovery | `ref_guide_tube_200um` | `0.311 / 0.273 / 0.497 / 0.467` | `0.336 / 0.372 / 0.136 / 0.156` | `1.0922 / 1.3813 / 0.2733 / 0.3358` | **`-0.2267`** | **`0.0625`** |
| **Confirmation** | `ref_guide_tube_200um` | `0.313 / 0.276 / 0.504 / 0.473` | `0.357 / 0.375 / 0.140 / 0.155` | `1.1498 / 1.3654 / 0.2773 / 0.3278` | **`-0.1651`** | **`0.0625`** |

- Under `T0` (`distal_apical`), `D1` increases deep-to-superficial `10–30 Hz` LFP share `P_D / P_S` (`+0.3924` Disc, `+0.2985` Conf `unipolar_inf`), whereas under `T1` (`basal`), `D1` increases `P_D / P_S` by only `+0.1050` Disc and `+0.0858` Conf, producing a replicated negative interaction in both splits and both references (`p_perm = 0.0625`, minimum possible at `n = 5`). In `50–150 Hz`, `P_D / P_S` interaction is `-0.0280` (`p_perm = 0.0625`) Disc but `-0.0064` (`p_perm = 0.5625`) Conf (`unipolar_inf`).

### 3.2 Realized Synaptic Charge vs. Fixed-$V_{\text{ref}}$ Proxy (`C4`)

- Across both splits, excitatory mean voltage $\bar{V}_E$ is depolarized by `~ +5.6 to +5.9 mV` relative to `V_ref = -65.0 mV`:
  - Discovery (`D0 / D1`): `S_E = -59.20 / -59.13 mV`, `M_E = -59.44 / -59.39 mV`, `D_E = -59.29 / -59.38 mV`.
  - Confirmation (`D0 / D1`): `S_E = -59.17 / -59.07 mV`, `M_E = -59.37 / -59.26 mV`, `D_E = -59.21 / -59.15 mV`.
- Consequently, realized synaptic charge $Q_{\text{real}}$ differs systematically from $Q_{\text{ref}}$ (Confirmation `D0 / D1` relative discrepancy):
  - `AMPA`: `S` `-9.74% / -9.80%`, `M` `-10.97% / -11.02%`, `D` `-12.86% / -12.81%`.
  - `GABA_PV`: `S` `+38.38% / +38.99%`, `M` `+40.55% / +41.18%`, `D` `+44.73% / +44.91%`.
  - `GABA_SST`: `S` `+29.41% / +31.02%`, `M` `+11.94% / +14.21%`, `D` `+5.48% / +6.94%`.
- Replacing $I_{\text{ref}}$ with $I_{\text{real}}$ lifts `r_ab` by `+0.15–0.16` under `unipolar_inf` (`Q00`: `-0.6489 -> -0.4893` Conf) and `+0.10` under `ref_guide_tube_200um` (`Q00`: `-0.2490 -> -0.1465` Conf), while reducing `r_gm` slightly (`+0.3787 -> +0.3521` uni; `+0.5120 -> +0.4478` gt200).

### 3.3 Population Spikes & OCMA `k = 6 SD` Bursts (`C5`, Algebraic Negative Controls)

- **`D1 - D0` Dynamical Shift:** `S_SOM` firing rate decreases consistently (`4.83 -> 4.44 Hz`, `p_perm = 0.0625` Disc; `4.82 -> 4.33 Hz`, `p_perm = 0.0625` Conf), disinhibiting `S_E` (`0.404 -> 0.417 Hz` Disc; `0.409 -> 0.423 Hz` Conf, `p_perm = 0.0625` in both) and `S_PV` (`5.67 -> 5.75 Hz` Disc; `5.67 -> 5.74 Hz` Conf, `p_perm = 0.0625` in both). `M` and `D` firing rates show no replicated `D1 - D0` shift (`p_perm >= 0.125`).
- **OCMA `k = 6 SD` Bursts:** Burst duty cycle is low (`0.0054` `D0` vs `0.0037` `D1` Disc, `th = 3.9511 Hz`; `0.0036` `D0` vs `0.0000` `D1` Conf, `th = 3.7785 Hz`, `p_perm >= 0.50`).
- **Tier 1 Algebraic Negative Controls:** $\max |\mathcal{I}_{\text{spike}}| = 0.0$ and $\max |\mathcal{I}_{\text{burst}}| = 0.0$ across all populations and both splits, confirming that point-neuron `AdEx` isolates $V_E$-coupled current effects without dendritic shunting feedback (`Tier 2` boundary).

---

## 4. Scientific Interpretation & Next-Step Recommendation

1. **Preserved Negative:** Neither `D1` (`S:SOM -20 pA`, `D:SOM +20 pA`) nor `T1` (`basal` `D_GABA_SST`), alone or jointly, achieves `r_ab >= 0.60` and `r_gm >= 0.60` under `CL1-AdEx`.
2. **Value of Disjoint Confirmation (`C8`):** Discovery `s1..5` showed apparent `p_perm = 0.0625` interactions on `r_gm` and `mid_gamma` that completely vanished in Confirmation `s6..10` (`p_perm = 0.625–1.000`).
3. **Positive Mechanistic Signal (`P_D / P_S` & `C4`):** Closed-loop `V_E` coupling (`I_real`) shifts `AMPA`/`GABA` balance substantially relative to fixed `-65 mV` proxies, and `D1 × T` produces a replicated negative interaction on `P_D / P_S` (`10–30 Hz`).
4. **Tier 2 Boundary (No Execution Authorized Here):** Because point-neuron `AdEx` has $\mathcal{I}_{\text{spike}} \equiv 0$, testing whether dendritic `SST` shunting feeds back onto spiking and burst generation requires **Tier 2 (`CL1-2Comp`)** under a separate owner authorization.
