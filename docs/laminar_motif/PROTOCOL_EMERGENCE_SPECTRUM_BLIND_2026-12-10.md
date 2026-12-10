# Pre-Execution Protocol: Spectrum-Blind Emergence Experiment (`E0–E4`)

**Date:** 2026-12-10  
**Scope:** Independent biophysical emergence of the spectrolaminar (SL) motif in AdEx cortical microcircuits without any oscillatory, spectral, or extracellular LFP/CSD training objective (`E0–E4`), followed by blind frozen-weight spectral, physical LFP, and causal perturbation evaluation.  
**Authority:** Owner directive (2026-12-10), `AGENTS.md`, `manifests/gates/v2_local_operation.json`.  
**Holds:** All frozen LANSA manuscripts (`orig..v2_7`) remain untouched; Fixation `seed 2026` remains locked; zero omission outcome access.

---

## 1. Retrieved Reference Methodology (Ito et al., 2026; Herrera et al., 2026)

- **Ito et al. (2026)** (*"Deep-learning-assisted simulation of a cortical circuit: integrating anatomy, physiology and function"*, `bioRxiv 2026.03.13.711751`, `doi:10.64898/2026.03.13.711751`) and **Herrera et al. (2026)** (*"Circuit and cell-type mechanisms of the spectrolaminar motif"*, `doi:10.64898/2026.11.04.763717`):
  - **Cell models & connectivity:** ~67,000 GLIF3 point neurons across L1–L6 (Exc, Pvalb, Sst, Vip, L1 Inh), constrained by V1DD + MICrONS EM connectomics and Allen multipatch double-alpha synaptic physiology.
  - **Optimization:** GPU-accelerated BPTT with surrogate spike gradients (`tf` differentiable simulator) optimizing synaptic weights against non-oscillatory physiological objectives: Neuropixels cell-type/layer firing-rate distributions (quantile-Huber loss), orientation/direction selectivity (OSI/DSI), voltage/synchrony regularization, and experimental weight-distribution penalties. **Zero oscillatory, spectral, or LFP loss.**
  - **Post-training spectral evaluation:** Welch PSD (`2 ms` bins, `nperseg = 500`, `scaling = "spectrum"`, units `(spikes/s)^2`) on population firing rates, cross-layer normalized SL map, and cell-type/layer-resolved silencing (`PV`, `SST`, `VIP`), layer isolation (`L4`), and synaptic-kinetic swap perturbations.

---

## 2. Live JaxFNE (`0.5.8`) & Jomission Capability Audit

1. **AdEx HDP (`jaxfne.emitters_adex.simulate_adex_hdp_registered`):**
   - Natively executes registered `edge_weight` HDP rules with `plasticity_mask` and `w_bounds` inside `jax.lax.scan`.
   - In `jaxfne 0.5.8`, `drive_bias` returned by HDP rules is discarded (`_`), so AdEx HDP acts strictly on `edge_weight` ($W$), which matches BPTT's parameter space and preserves Dale's principle.
2. **AdEx BPTT (`jaxfne.emitters_adex.adex_step`):**
   - Uses hard threshold (`V >= v_thr`) without `custom_vjp`. Therefore `jomission/laminar/emergence_adex.py` implements `simulate_adex_surrogate(...)` with exact `< 1e-5` forward parity to `jaxfne.emitters_adex.simulate_adex` and a `@jax.custom_vjp` fast-sigmoid surrogate spike gradient + `jax.checkpoint` chunking.
3. **`AdEx2Comp` deferral (`E5`/`E6`):**
   - `emitters_adex2comp.py` currently lives on isolated worktree branches (`_temp_cl1_adex2comp`, `_temp_adex2comp_phase_a`) without HDP or surrogate-gradient support. Per plan, `E0–E4` (single-compartment AdEx) establish physiological emergence feasibility first; `E5`/`E6` follow in Phase 2.

---

## 3. Strictly Independent Circuit Construction (Zero LANSA SL Reuse)

To avoid hidden spectral optimization, **no** LANSA SL-tuned weights, monotone `[0.25, 1.0, 2.0]` SST/PV ramp, or LANSA firing rates are reused:

1. **Layer & cell-type composition:** Derived directly from Chen et al. (2023) macaque `V1` (`results/anatomy/macaque_population_tensor.json`, pooling L2+L3 $\to$ `S`, L4 $\to$ `M`, L5+L6 $\to$ `D`; normalized Exc/PV/SST for `E0–E2`, Exc/PV/SST/VIP for `E3–E4`, preserving the empirical U-shaped laminar SST/PV profile).
2. **Connectivity probabilities:** Derived directly from raw EM V1DD/MICrONS block probabilities in `docs/laminar_motif/data/allen_v1_blocks.json` (`wiring="A0"`, collapsed into `S/M/D` blocks, zero hand-edited LANSA `H` removals).
3. **Independent firing-rate targets $r^*_{l,c}$ (Hz)** (from mouse V1 Neuropixels physiological ranges, Billeh et al. 2020 / Siegle et al. 2021, within `prospective_v2` bands):
   - `S` (L2/3): Exc `2.0`, PV `15.0`, SST `6.0` (, VIP `8.0`)
   - `M` (L4): Exc `4.0`, PV `18.0`, SST `7.0` (, VIP `6.0`)
   - `D` (L5/6): Exc `5.0`, PV `16.0`, SST `8.0` (, VIP `5.0`)
4. **Independent synaptic kinetics** (Campagnola et al. 2022 / Allen multipatch): $\tau_{\mathrm{AMPA}} = 2.0$~ms ($E=0$~mV), $\tau_{\mathrm{PV}} = 5.0$~ms, $\tau_{\mathrm{SST}} = 12.0$~ms, $\tau_{\mathrm{VIP}} = 8.0$~ms ($E=-80$~mV); uniform $2.0$~ms delay.
5. **Reduced-scale cohort:** `N = 1,200` (`E0–E2`: Exc/PV/SST) and `N = 1,350` (`E3–E4`: Exc/PV/SST/VIP), $n = 3$ independent seeds per arm; `dt_ms = 0.2` during training rollouts (for GPU BPTT memory efficiency) and evaluated on frozen weights at `dt_ms = 0.1` (and `0.2`) on unseen evaluation seeds.

---

## 4. Experimental Arms & Non-Oscillatory Training Objectives

| Arm | Cell types | Learning mechanism | Objective / Rule (Strictly Non-Oscillatory) |
|---|---|---|---|
| `E0` | Exc/PV/SST | None (untrained control) | Independent EM/Chen2023 initialization only |
| `E1` | Exc/PV/SST | BPTT (surrogate gradient) | $\mathcal{L} = \lambda_r \sum_{l,c}[\log((\bar{r}_{l,c}+\epsilon)/(r^*_{l,c}+\epsilon))]^2 + \lambda_{\mathrm{spread}}\mathcal{L}_{\mathrm{spread}} + \lambda_W \sum_{b}[\log((\bar{w}_b+\epsilon_w)/(w^*_b+\epsilon_w))]^2 + \lambda_V \mathcal{L}_{\mathrm{volt}}$ |
| `E2` | Exc/PV/SST | HDP (`homeostatic_ei_rate_scaling`) | Local `edge_weight` adaptation driven by postsynaptic rate trace ($\tau_r = 500$~ms) vs. $r^*_i$, Dale bounds $w \in [0.05, 50.0]$~nS |
| `E3` | Exc/PV/SST/VIP | BPTT (surrogate gradient) | Same $\mathcal{L}$ extended to VIP populations |
| `E4` | Exc/PV/SST/VIP | HDP (`homeostatic_ei_rate_scaling`) | Same local HDP rule extended to VIP populations |

**Checkpoint selection rule:** `E1`/`E3` select the minimum non-oscillatory training loss $\mathcal{L}$; `E2`/`E4` freeze terminal weights after the fixed homeostatic adaptation horizon. **Zero spectral inspection during training.**

---

## 5. Pre-Registered Blind Evaluation & Stop Conditions

After freezing weights, evaluate on $n = 3$ seeds (unseen evaluation RNG keys) across baseline Poisson drive and held-out $1.5\times$ elevated drive:
1. **Physiological fidelity:** mean $|\log((\bar{r}_{l,c}+0.1)/(r^*_{l,c}+0.1))|$, `CV_ISI`, active fraction, and zero runaway synchrony.
2. **Neuronal SL motif (Herrera 2026 Welch estimator):** `2 ms` bins, `nperseg = 500`, `scaling = "spectrum"`; cross-layer normalized SL map, $r_{\alpha\beta}$ ($10\text{–}30$~Hz), $r_\gamma$ ($40\text{–}100$~Hz & $50\text{–}150$~Hz) vs. empirical `PROTO`, and superficial-gamma minus deep-alpha/beta contrast.
3. **Synaptic-current proxy (`RWS`) & Physical LFP spectra:** conservation-closed multi-kernel forward LFP (`unipolar_inf`, `ref_guide_tube_200um`, `ref_pia_0um`) on the exact same frozen network, populating the $2 \times 2$ Neuronal SL $\times$ Physical LFP SL table.
4. **Herrera-style causal perturbations:** PV silencing, SST silencing, VIP silencing (`E3`/`E4`), L4 isolation (`isolate:M`), and L4 $\tau_{\mathrm{PV}} \leftrightarrow \tau_{\mathrm{SST}}$ kinetic swap.

**Stop conditions:** Halt if forward surrogate parity vs. `jaxfne.emitters_adex.simulate_adex` exceeds `1e-5`, if both `E1` and `E2` fail physiological rate convergence (`mean |log(r/r*)| > 0.5`), or if NaN/divergence occurs.

---

## Amendment 1 (Pre-Run Smoke Calibration, 2026-12-10)

The initial `--smoke` run at `ext_rate_hz_base = 450.0` Hz yielded subthreshold excitatory/PV baseline firing (`E0`: `E ~ 0.003–0.014 Hz`, `PV ~ 0.33–0.67 Hz`, `rate_err = 2.632`), below the ~150 pA rheobase of AdEx `E`/`PV` cells, preventing both `E1` (`2.598`) and `E2` (`2.440`) from reaching physiological rates. Before any full-battery run, `ext_rate_hz_base` is calibrated to `1200.0` Hz (~4.8 nS, ~264 pA suprathreshold baseline drive) with HDP `tau_r_ms = 300.0` ms, `eta = 5.0e-4` (`6 × 3.0 s` blocks) and BPTT `lr = 0.08` (`50` epochs), plus explicit `synaptic_proxy_rws` readout alongside neuronal and conservation-closed physical LFP spectra.

---

## Amendment 2 (BPTT Optimizer Stability, 2026-12-10)

During `E0–E2` execution, `E2` (HDP) converged cleanly (`rate_err = 0.077`), whereas `E1` (BPTT at `lr = 0.08` Adam with single-key `1.0 s` rollouts) overshot epoch 0 and reverted to `log_m = 0` (`rate_err = 0.317 == E0`). Strictly non-oscillatory optimizer stabilization: reduce initial `lr` to `0.02` with cosine decay to `0.004`, `clip_norm = 0.5`, and average the loss and gradient across `2` fixed-seed RNG keys per epoch over `35` epochs.
