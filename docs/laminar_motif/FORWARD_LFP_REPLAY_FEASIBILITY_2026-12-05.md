# Forward-LFP Replay Feasibility Assessment (2026-12-05)

> **Status & Scope:** Zero-simulation technical feasibility assessment (`simulation hold active`). Evaluates whether saved LANSA `.npz` archives suffice for biophysically grounded forward-LFP modeling (**Hagen et al., 2016**, `hybridLFPy`; **Rimehaug et al., 2023**) without running new spiking simulations.

---

## 1. Exact Saved `.npz` Contents & Installed Environment

Inspected directly on `outputs/pve_kin_1b_stage2/pve_kin1b_s2_Ref_s11.npz`, `results/laminar_e2/t8b_ref_n4000_s1_T8.npz`, `results/laminar_e2/eph1_off_n4000_s1_T8.npz`, and `scripts/run_e2_stack.py:36,164-183`:
- **Saved arrays (22 entries, `0.1 ms` step over `8 s` = `80,000` steps):**
  - `counts.npy` (`[80000, 9]`, `int32`): full population spike counts per step for `{S,M,D}_{E,PV,SOM}`.
  - `g_nS.npy` (`[80000, 9]`, `float32`): full population-summed recurrent synaptic conductances onto each unit's `E` cells (`AMPA`, `GABA_PV`, `GABA_SST`).
  - `lfp_pA.npy` (`[80000, 3]`, `float32`): summed unit RWS current proxy (`V_ref = -65 mV`).
  - `block_keys.npy` (`9` labels) and **raster subsamples** (`*_t.npy`, `*_c.npy`): **only `RASTER_N = {"E": 200, "PV": 50, "SOM": 50}` cells per module (`900` of `14,251` total cells = `6.3%`)** are saved.
- **Installed Python packages (`~/.venvs/jomission058`):** `jaxfne 0.5.8` only; **`LFPy`, `hybridLFPy`, `LFPykernels`, and `NEURON` are NOT installed**.

---

## 2. Two Feasibility Routes

| Dimension | Route A: Population-Kernel Replay (Zero Spiking Sims) | Route B: Full Cell-by-Cell `hybridLFPy` Replay |
|---|---|---|
| **Inputs used** | Saved `0.1 ms` `counts.npy` (`9` pops) and/or `g_nS.npy` (`9` conductances) from existing `T8B` / `O38S` / `PVE-KIN-1b` `.npz` files. | Requires **new spiking simulations** saving all `14,251` per-neuron spike trains (`100%` vs. current `6.3%` raster). |
| **Forward operator** | Hagen et al. (2016) / `LFPykernels`-style causal linear forward kernels $H_{YX}(z, \tau)$ convolved with population firing rates or synaptic currents, using assumed macaque pyramidal/interneuron morphologies, compartment-specific AMPA/PV/SST placement, and `sigma_e = 0.3 S/m`. | Full `hybridLFPy` + `NEURON` multicompartment passive/quasi-active cable simulation receiving replayed individual spike trains. |
| **Compute & tooling cost** | Very low (`seconds–minutes` on CPU in Python/NumPy/SciPy or `LFPykernels`); no `NEURON` required if analytical/precomputed kernels are used (or `LFPykernels` + `NEURON` for kernel generation). | High: requires installing `NEURON` + `hybridLFPy`, re-running `N_0` / `PVE-KIN-1b` to export full spikes, and running multicompartment forward sims. |
| **Recommended first step** | **Route A first** (immediately tests whether the mid-depth gamma deficit and `L_-`/`L_+` sensitivity persist under biophysical dendritic-dipole forward kernels on exact saved runs). | **Route B only if Route A reveals major sensitivity** or if single-cell input correlations (`Hagen 2016`) must be resolved beyond population-rate kernels. |

---

## 3. Mandatory Scientific Qualification

Replaying saved population counts/conductances (Route A) or saved spikes (Route B) tests **only the forward observation model conditionally on those fixed spikes and the assumed morphologies, passive/active cable parameters, and synaptic placements**. It **cannot** independently validate compartment-specific circuit dynamics (e.g., dendritic `Ca^{2+}`/`NMDA` spikes, `I_h` resonance, or apical-tuft disinhibition altering somatic firing).
