# Prospective Draft Seal: Middle-Module `PV->E` Synaptic Kinetics (`PVE-KIN-1`)

> **STATUS: DRAFT / UNSEALED — DO NOT EXECUTE WITHOUT OWNER SEAL.**
> Preserves `764831e` scientific fidelity baseline and existing sealed verdicts. Zero simulations run.

---

## 1. Scientific Question & Motivation

Herrera et al. (2026, DOI `10.64898/2026.11.04.763717`, Figs. 4–5) report that in a bio-realistic mouse V1 model, layer 4 generates 50–80 Hz gamma oscillations and `Pvalb->E` synaptic kinetics ($\tau_{\text{fast}} = 1.49$ ms, $\tau_{\text{slow}} = 4.54$ ms, latency $0.96$ ms vs. $\tau_{\text{slow}} = 6.16$ ms in L6) strongly govern that frequency. In LANSA (`jomission/laminar/caminos_e0.py:17-20`), every unit uses uniform `PV->E` kinetics (`TAU_I_MS = 8.0` ms, `DELAY_MS = 2.0` ms, `Q_INH = 5.0` nS), and layer-specific `PV->E` kinetics were not tested.

**Question:** Does accelerating `PV->E` synaptic decay and/or reducing `PV->E` delay in the middle module (`M`) of the reference 3-unit column (`sw_n4000_dens_k1_kd1_sst15` / `t8_ref`, `N_mean = 4000`) increase `M` gamma power (`50–80 Hz` and `50–150 Hz`) and gamma depth correlation $r_{gm}$ without breaking the alpha-beta/gamma crossing, after controlling for `M_E` firing rate and integrated conductance?

**P0 Diagnostic Motivation (`docs/receipts/herrera_spike_compare_2026-12-05.md`):** Zero-simulation Herrera-equivalent firing-rate spectral analysis of the 6 reference runs and 10 `eph1_off` seeds shows that `M` peaks at `11–12 Hz` (`10–34 Hz` across `eph1_off`, `0/10` in `50–150 Hz`) and remains below `max(S, M, D)` (`D > M > S`, reversing to `S > M, D` in Tier 2 RWS) in both aggregate (`0.321–0.670`) and per-neuron-normalized (`0.155–0.384`) firing-rate gamma power, directly supporting missing local `M` gamma dynamics (Hypothesis 1) over observation-operator suppression alone.

---

## 2. Reference Substrate & Implementation Hook

- **Base layout:** `e2_3unit_n4000_dens_k1_kd1_sst15` (`sizes`: `S` 5785/868/217, `M` 3668/344/344, `D` 2547/159/319; `p_local` from `kd1`; `k1` inter-unit coupling; `tau_sst_e_ms = 15.0` ms).
- **Proposed `caminos_stack.py` hook (not implemented yet):** Mirror `sst_taus` / `gaba_sst` receptor routing for `pv_e` in module `M` (`gaba_pve_M` receptor with configurable `tau_ms` and optional `delay_ms` on rule `pv_e` in `M` only). Pre-seal implementation note: `lfp_weights` (`caminos_stack.py:378-401`) enumerates `st["receptor_names"]` dynamically (so adding `gaba_pve_M` adds 3 columns to `g_nS`), and the final seal must pin the admitted `jaxfne` version (`0.5.8` vs. `0.5.9` under `AUTHORITY_RULING_2026-11-25_JAXFNE059.md`) to match the paired `t8_ref` baseline.

---

## 3. Experimental Arms (All Paired Across `n >= 6` Fresh Seeds)

| Arm | `M` `PV->E` $\tau$ (ms) | `M` `PV->E` Peak $w$ (nS) | `M` `PV->E` $Q = w\tau$ (nS·ms) | `M` `PV->E` Delay (ms) | Rate Control (`M_E` within $\pm 5\%$ of Ref) | Purpose |
|---|---|---|---|---|---|---|
| **Ref (control)** | `8.0` | `5.0` | `40.0` | `2.0` | Reference baseline | Unperturbed paired baseline |
| **Arm A1 (decay, Q-matched)** | `4.5` | `8.889` | `40.0` | `2.0` | Unmatched + matched check | Test faster $\tau_{\text{PV}\to E}$ at fixed $Q=40$ nS·ms |
| **Arm A2 (decay, Q-matched)** | `3.0` | `13.333` | `40.0` | `2.0` | Unmatched + matched check | Stronger fast-decay regime at fixed $Q=40$ nS·ms |
| **Arm B1 (decay, $w$-fixed)** | `4.5` | `5.0` | `22.5` | `2.0` | `ipvM` / drive matched to Ref `M_E` ($\pm 5\%$) | Separate decay vs. integrated conductance $Q$ |
| **Arm B0 (rate-matched null)** | `8.0` | `5.0` | `40.0` | `2.0` | Same `ipvM` / drive shift as B1 | Control for rate-shift alone without $\tau$ change |
| **Arm C (delay only)** | `8.0` | `5.0` | `40.0` | `1.0` | Unmatched + matched check | Isolate `PV->E` latency (`0.96` ms in Herrera Fig. 5A) |

---

## 4. Pre-Registered Observables, Stop States, and Falsification Criteria

1. **Standard LANSA scorer (`scripts/e2_scorer.py`, `2..8 s`):** `r_ab` (`10–30 Hz`), `r_gm` (`50–150 Hz`), `r_proto`, `mid_gamma` (`-0.2..0`), `crossing_2se`, `halves`.
2. **Herrera-equivalent firing-rate spectra (`counts.npy`, `2..8 s`, `2 ms` bins, Welch `nperseg=500`, `scaling="spectrum"`):**
   - Both aggregate (`(spikes/s)^2`) and per-neuron-normalized (`(spikes/s/neuron)^2`) spectra for `S`, `M`, `D` (`E`, `PV`, `SST`, and layer total).
   - Both `50–80 Hz` (Herrera band) and `50–150 Hz` (LANSA band) peak/band power and cross-layer normalized SL maps.
3. **Positive / falsification criteria:**
   - **Positive motif recovery:** `r_ab >= 0.6`, `r_gm >= 0.6`, `crossing_2se = True`, `halves = True`, and `r_proto > smooth_p95` across paired seeds, exceeding **Arm B0** rate-matched control.
   - **Circuit-vs-readout dissociation:** `M` firing-rate `50–80 Hz` or `50–150 Hz` power rises significantly above **Ref** and **Arm B0** without improving `r_gm`, isolating the deficit to the RWS/kernel observation operator.
   - **Null / falsification:** `M` gamma power and `r_gm` do not exceed **Arm B0** across `n >= 6` paired seeds, falsifying the hypothesis that `M` `PV->E` decay/delay alone explains the deficit in this stationary-drive AdEx column.
4. **Stop states:**
   - `M_E` firing rate cannot be stabilized within $\pm 5\%$ of Ref or enters depolarization block/runaway (`> 100 Hz` mean `M_E` rate).
   - `jaxfne` installation != execution authority (`0.5.8` / sealed version) or `git_dirty = True`.
