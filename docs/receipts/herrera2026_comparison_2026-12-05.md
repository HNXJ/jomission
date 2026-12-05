# Comparative Receipt: LANSA vs. Herrera et al. (2026)

- **Date:** 2026-12-05
- **Scope:** Reopened D3 literature integration against the full text of Herrera et al. (2026), *Circuit and cell-type mechanisms of the spectrolaminar motif of cortical oscillations*, bioRxiv preprint posted 2026-11-06, DOI `10.64898/2026.11.04.763717` (CC-BY 4.0; **not yet peer-reviewed** in the supplied version; PDF read on 2026-12-05, not archived in the repository).
- **LANSA baseline:** `764831e875e4dfbb59456577150fa250b21c1799` (Batch 7 scientific closure, **98.0 / 100**, M1–M5 PASS); repo checkpoint `46cc15581e0f53e9560a95f060ad14a597f18f8c`. Zero `.tex`, `.bib`, `tables/`, `data/`, `scripts/`, or `results/` files were modified; zero new simulations were run.

---

## 1. Architecture, Constraints, Training, Inputs, and Synaptic Kinetics

| Dimension | Herrera et al. (2026) — Mouse V1 | LANSA (`jomission/laminar/caminos_stack.py`, `caminos_e0.py`) — Primate |
|---|---|---|
| **Model scale & layout** | ~67,000 GLIF3 point neurons across L1, L2/3, L4, L5, L6 (400 µm radius; 19 cell types: Exc in L2/3, L4, L5 IT/ET/NP, L6 + Pvalb, Sst, Vip per L2/3–L6 + L1 Htr3a/Inh; pp. 4, 29, lines 560–566) | 3-unit AdEx column (`S`, `M`, `D` at depths `-0.4, 0.0, +0.3` rel. mid-L4), $N_{\text{mean}}=4{,}000$ E/unit (`S`: 6,870, `M`: 4,356, `D`: 3,025; total 14,251 in reference), 3 types (`E`, `PV`, `SST`/`SOM`; `caminos_stack.py:246`, `sw_n4000_dens_k1_kd1_sst15_s1_T8.json`) |
| **Connectivity & weights** | EM connectomics (V1DD + MICrONS) + like-to-like orientation rules; **BPTT-trained** in TensorFlow (`2.14.0` in preprint p. 36, line 760; `2.15.0` in public repo `requirements.txt`) against Allen Neuropixels Visual Coding firing rates and OSI/DSI; **oscillations were never a training target** (pp. 3–4, 29–30, lines 63–68, 569–594) | Density-scaled sizes & local in-degrees (`kd1`), declared SST/PV ramp (`0.25, 1.0, 2.0`), one-way `SST->PV` (no `PV->SST` or `SST->SST`), inter-unit `E` projections (`k1`, `K_INTER=80`); fixed `PORT_SPEC` weights + motif-directed tuning (`T1`, `e2x_*`) |
| **External drive & stimuli** | 17,400 LGN filter units (no oscillatory peak > ~5 Hz, Suppl. Fig. 1C, p. 8, lines 175–180) + 100 Poisson BKG units; drifting gratings (0.04 cpd, 0.8 contrast, 2 Hz, 8 dirs), natural scenes, natural movies, gray screen (pp. 30–31, lines 595–625) | Stationary private Poisson drive (`EXT_RATE_HZ=4.0`, `Q_EXT=2.5` nS, `ampa`) to `E` and `PV` (`caminos_e0.py:20-21, 56-65`) |
| **Synaptic dynamics** | Double-alpha currents ($\tau_{\text{fast}}, \tau_{\text{slow}}$, slow amplitude, latency) from Allen multipatch physiology (Fig. 5A, Suppl. Fig. 8, pp. 21, 29, 46): e.g. `Pvalb->E4` $\tau_{\text{fast}}=1.49$ ms, $\tau_{\text{slow}}=4.54$ ms, latency $0.96$ ms, slow amp $0.42$ vs `Pvalb->E6` $\tau_{\text{slow}}=6.16$ ms | Single exponential per receptor: `TAU_E_MS=2.0`, `TAU_I_MS=8.0` (`PV->E`, `PV->PV`, `SST->PV`), tunable `tau_sst_e_ms` (`15`/`21` ms, charge-preserving), uniform `DELAY_MS=2.0` (`caminos_e0.py:17-18`, `caminos_stack.py:200-206, 285-314`). Layer-specific `PV->E` kinetics **not tested** |

---

## 2. Perturbations, Layer Isolation, and Parameter Swaps (Model Findings vs. *In Vivo* Citations)

- **Whole-population vs. layer-specific silencing (Fig. 3, Suppl. Figs. 5–6, pp. 13–16):**
  - *Herrera model:* Whole-population `Pvalb` silencing abolished 50–80 Hz gamma network-wide and shifted all layers to bimodal low-frequency spectra (~25 & ~45 Hz in L2/3–5, ~15 & ~25 Hz in L6; lines 251–256). **Important layer-specific nuance:** silencing `L4 Pvalb` alone *promoted* broadband 50–80 Hz gamma across L2/3–L5 (except L6), whereas silencing `L6 Pvalb` increased ~15 Hz power in L2/3 and L5–6 (lines 272–277). `Sst` whole-population silencing increased 10–20 Hz alpha/beta power across layers, while `L5 Sst` silencing increased 10–30 Hz power in L2/3 and reduced 50–80 Hz gamma locally in L5 (lines 250–251, 281–284). `Vip` silencing (whole-network or L2/3) reduced oscillation magnitude without altering dominant frequencies or cross-layer structure (disinhibitory gain control; lines 246–250, 279–281).
  - *Separation from in vivo evidence:* Herrera et al. distinguish their model perturbations from *in vivo* optogenetic/electrophysiological findings (Chen et al. 2017 [16], Onorato et al. 2025 [17], Veit et al. 2017 [18], Veit et al. 2022 [19], Cardin et al. 2009 [67], Sohal et al. 2009 [68]). Any LANSA citation of Herrera et al. must preserve this boundary.
- **Layer isolation & `L4<->L6` parameter swaps (Figs. 4–5, Suppl. Fig. 9, pp. 16–24, 35):**
  - *Isolation:* Isolated `L4` sustained 50–80 Hz gamma, isolated `L5` retained a reduced 50–80 Hz component, and isolated `L2/3` and `L6` oscillated mainly at 15–50 Hz (lines 314–317).
  - *Swaps & BPTT retraining qualification:* Every `L4<->L6` swap variant was evaluated in **isolated** layers (all other layers silenced) and **retrained via BPTT** to match target *in vivo* firing rates before spectral analysis (pp. 20, 35, lines 341–344, 732–735). Replacing `L4` `Pvalb->E` parameters (especially $\tau_{\text{fast}}/\tau_{\text{slow}}$ and slow amplitude; latency had a smaller effect) with `L6` values suppressed `L4` 50–80 Hz gamma, whereas swapping `Sst->E` had minor effects (Fig. 5B3, lines 385–397). Conversely, transferring `L4` synaptic parameters into `L6` (preprint p. 23, line 400 names `L6 Pvalb-to-E`; Fig. 5C legend / public repo `core_L6-syn-as-L4-syn` names all L4 synaptic parameters) **failed** to induce 50–80 Hz gamma; inducing it in `L6` required transferring `L4` cell models, density, connectivity, and all synaptic parameters together (Fig. 5C, lines 398–407).
  - *Convergence with LANSA:* Neither study supports a single-parameter origin. In LANSA, neither density, `SST/PV` ratio, `SST->E` decay, middle-unit weights, nor tested RWS weights alone recover the primate motif (`results.tex`, `discussion.tex`).

---

## 3. Observables, Normalization, Species Differences, and Explicit Limitations

- **Observable & normalization boundary:**
  - *Herrera et al. (pp. 7, 31–33, lines 129–145, 628–649):* Point GLIF3 neurons output spikes only; power spectra are Welch spectra (`nperseg=500`, `bin=2 ms`, `scaling="spectrum"`, units `(spikes/s)^2`) of **unnormalized** population firing rates per layer/cell type (thus reflecting both firing rate and neuron count), followed by cross-layer division by the per-frequency maximum across layers.
  - *LANSA (`methods.tex`, `results.tex`):* Uses a synaptic-current LFP proxy ($L_-$ and sensitivity $L_+$ after Mazzoni et al. 2015) projected through an assumed Gaussian depth kernel $K$ ($C$ in the linear-response framework $S_y(\omega)=C H(\omega) G S_\xi(\omega) G^\ast H^\ast(\omega) C^\ast$), plus T8B gain/composition/coherence decomposition.
- **Frequency band & species mismatch:**
  - *Herrera:* Mouse V1 50–80 Hz gamma peaks in **L4** (matching mouse Neuropixels LFP datasets Steinmetz 2019 [41] & Sennesh 2025 [42], Fig. 1E–F; low-frequency component extends ~15–35 Hz).
  - *LANSA:* Macaque 11-area mean target peaks in **supragranular** cortex (`-0.2` to `0` rel. mid-L4) over **50–150 Hz**, with alpha-beta scored at **10–30 Hz**. Direct cross-study comparisons require matched frequency bands and attention to mouse L4 vs. primate supragranular differences.
- **Herrera et al. explicit limitations (pp. 26–28, lines 467–480, 520–546):**
  - Firing-rate spectra omit subthreshold membrane fluctuations, dendritic dipoles (e.g., L2/3 and L5 pyramidal apical tufts), and volume conduction; compartmental dendritic-targeted `Sst` inhibition is absent (`Sst` role may be underestimated); V1 is modeled without oscillatory thalamic drive (> ~5 Hz), cortico-thalamic loops, or feedback projections; forward-modeled LFPs are explicitly flagged as future work.

---

## 4. Saved LANSA Outputs Feasibility Audit & Ranked Analysis Plan

### 4.1 Saved Output Inventory (Verified on Disk at `46cc155`)
- **Total `.npz` files in `results/laminar_e2/`:** `55` (`6` tracked LFS reference runs: `sw_n4000_dens_k1_kd1_sst15_s1_T8.npz`, `lfs_n4000_s{2,3}_T8.npz`, `t8_ref_n4000_s{1,2,3}_T8.npz`; `33` `eph1*` runs; `15` local untracked `t8b_*` runs across all 5 T8B arms $\times$ seeds 1–3; `1` `t8a_port_ref_n4000_s1_T8.npz`).
- **Exact `.npz` archive & companion `.json` schema (all inspected files):** `.npz` holds `counts` `(80000, 9)` `int32`, `g_nS` `(80000, 9)` `float32`, `lfp_pA` `(80000, 3)` `float32`, `block_keys = ['S_E', 'S_PV', 'S_SOM', 'M_E', 'M_PV', 'M_SOM', 'D_E', 'D_PV', 'D_SOM']`; companion `.json` metadata records `dt_ms=0.1`, `T_s=8.0` (`80,000` steps).
- **Absent `.npz` sets:** `results/laminar_e2_confirm_rerun_01891ac/` contains `0` `.npz` files; `t1_*` and `e2x_*` `.npz` files are absent from `results/laminar_e2/`. (`results/laminar_e1b/` retains `27` `*_counts.npy` files of shape `(120000, 3)` `int32` for single-module `E/PV/SOM`.)
- **Feasibility verdict:** **P0 zero-simulation analyses are 100% feasible** on the 6 reference runs and all 15 T8B arm runs (`counts` at `0.1 ms` bins cleanly to `2 ms` for Welch `nperseg=500`, `scaling="spectrum"`).

### 4.2 Ranked Analysis Plan
| Priority | Analysis | New Simulation? | Status & Finding |
|---|---|---|---|
| **P0** | Herrera-equivalent population firing-rate SL maps from saved `counts` (`t8_ref` n=3, `t8b_ref` n=3, `eph1_off` unique n=7, plus T8B arms & weight runs) | **No** | **Executed (`docs/receipts/herrera_spike_compare_2026-12-05.md`, `results/lansa_nulls/herrera_spikes/summary.json`):** `M` peaks at `11–12 Hz` (`0/10` `eph1_off` in `50–150 Hz`) and stays below `max(S,M,D)` (`D > M > S`, reversing to `S > M, D` in Tier 2 RWS), while exhibiting a weaker sub-dominant `50–80 Hz` bump (`+2.60` to `+4.97 dB` over 1/f; `17.69–29.32x` Poisson floor) |
| **P0** | Aggregate vs. per-neuron-normalized population spectra (`counts / N_pop` and `counts / N_unit`) | **No** | **Executed (same receipt):** Per-neuron normalization lowers `M / max(S,M,D)` from `0.295–0.670` (Tier 1a) to `0.142–0.384` (Tier 1b) across `t8_ref`/`t8b_ref`/`eph1_off` unique, confirming cell-count weighting inflates Tier 1a |
| **P0** | Matched-band comparison (`15–35 Hz` & `50–80 Hz` vs. `10–30 Hz` & `50–150 Hz`) across `counts`, `g_nS` (`L_-`, `L_+`), and kernel $K$ | **No** | **Executed (same receipt):** Tier 3 `r_gm` in `50–80 Hz` (`0.248–0.357`) remains close to `50–150 Hz` (`0.137–0.457`); band choice does not account for the deficit |
| **P1** | Prospective sealed rate-matched middle-module (`M`) `PV->E` kinetics (`SEAL_CANDIDATE_PVE_KIN_1.md`) | **Yes (requires owner seal)** | Seal candidate + authorization packet ready (`PVE_KIN_1_AUTHORIZATION_PACKET_2026-12-05.md`); directly motivated by P0 findings |
| **P2** | Prospective isolated-`M` vs. coupled `S-M-D` propagation test | **Yes (requires owner seal)** | Deferred pending P1 seal/outcome |

---

## 5. Verification & Subagent Note
- Independent non-writer reviews were run via two Antigravity `research` subagents (`Comparative Scientific Critic` and `Data & Design Auditor`; Antigravity's subagent runtime does not expose external Neon/Sonnet endpoints).
