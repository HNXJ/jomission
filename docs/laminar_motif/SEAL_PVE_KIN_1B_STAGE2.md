# Seal: `PVE-KIN-1b` Stage 2 — Coupled 3-Unit Column `S-M-D` & Readout Discrimination

> **STATUS: SEALED FOR STAGE 2 EXECUTION (`2026-12-05`).**
> **Owner Authorization:** Hamm (`2026-12-05T15:20:32-06:00`, `"proceed with the recommended"` on Stage 2 Option 1) + Sol's §6 scientific guidance: authorizes **Stage 2** of `PVE-KIN-1b` and explicitly pins **`jaxfne 0.5.9` (`351f6048`)** at `/mnt/d/repos/_work/_temp_jaxfne_351f6048` on `vlix` CPU (`edge_delivery=event`).
> **Stage 1 Preserved Distinct:** [SEAL_PVE_KIN_1B_STAGE1.md](SEAL_PVE_KIN_1B_STAGE1.md) (`60d0d2a`) established that accelerating `M` `PV->E` decay enhances `50–80 Hz` `M_E` modulation (`+12.74 dB` at `3.0 ms`, `+8.31 dB` at `4.5 ms` rate-matched, `+6.03 dB` at `4.5 ms` vs `8.0 ms` matched at `~2.1 Hz`, $p_{\text{Holm}}=0.007812$) in isolated `M`. Stage 1 did **not** establish dominant-mode recovery, full independence from `Q` or `PV`/`SOM` firing rates, or complete spectrolaminar motif recovery.
> **Baselines preserved:** `764831e` manuscript fidelity baseline (Batch 7 **98.0 / 100**), `2447f79` / `5367892` P0 diagnostic, `60d0d2a` Stage 1 receipt.

---

## 1. Stage 2 Design & Locked Experimental Arms (`N = 14,251`)

- **Substrate (`e2_3unit_n4000_dens_k1_kd1_sst15`):** Coupled 3-unit column (`S`: `E=5,785, PV=868, SOM=217`; `M`: `E=3,668, PV=344, SOM=344`; `D`: `E=2,547, PV=159, SOM=319`; total `N = 14,251`), inter-unit E->E/PV/SOM `k1` (`2*K_INTER = 160` per unit), `tau_sst_e = 15.0` ms (`gaba_sst`), `ipvM = 0.0` pA everywhere, `T = 8.0` s (`2.0` s discard, `6.0` s analysis window), `dt = 0.1` ms. `S` and `D` parameters are completely frozen.
- **Engine & Environment Pin:** `jaxfne 0.5.9` (`351f6048`, `JAXFNE_SITE=/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `JAX_PLATFORMS=cpu`, `JAXFNE_EDGE_DELIVERY=event`, `float32` kernel, BLAS threads=1, $\le 11$ concurrent workers on `vlix`.
- **Paired fresh seeds (`n = 10`):** `s11..s20` (disjoint from pilot calibration seeds `s901, s902`). Total production runs: `4` arms $\times$ `10` seeds = `40` runs.

| Arm | Layout (`M`-only `PV->E` edits) | `M` `PV->E` $\tau$ (ms) | `M` `wpeM` | Realized `M` `PV->E` $Q = w\tau$ (nS·ms) | Pilot Calibration (`s901, s902`) | Role |
|---|---|---|---|---|---|---|
| `Ref` | `e2_3unit_n4000_dens_k1_kd1_sst15` | `8.0` (`gaba`) | `1.0` | `40.0` | Fixed | Baseline 3-unit column |
| `A2_tau3p0_rm` | `..._pveM3p0_wpeM<x>` | `3.0` (`gaba_pve`) | Calibrated | `40.0 * wpeM` | `wpeM` tuned to `Ref` `M_E ± 5%` | **Top Stage 1 winner ($\tau=3.0$ ms)** |
| `A1_tau4p5_Q40` | `..._pveM4p5` | `4.5` (`gaba_pve`) | `1.0` | `40.0` | Fixed | **Fixed-$Q$ $\tau=4.5$ ms (Herrera `Pvalb->E4`)** |
| `W1_tau8_matchA1` | `..._wpeM<x>` | `8.0` (`gaba`) | Calibrated | `40.0 * wpeM` | `wpeM` tuned to `A1_tau4p5_Q40` `M_E ± 5%` | **Strength control matched to `A1_tau4p5_Q40`** |

*Calibration rule:* Held-out `s11..s20` firing rates are reported as observed with **zero** retrospective retuning.

---

## 2. Locked Primary Contrasts, Six Analytical Distinctions & Outcome Classes

- **Locked Primary Contrasts (`m = 3`, `n = 10` paired seeds `s11..s20`):**
  1. `A2_tau3p0_rm` vs `Ref`
  2. `A1_tau4p5_Q40` vs `W1_tau8_matchA1`
  3. `A1_tau4p5_Q40` vs `Ref`
  Exact two-sided paired sign-flip test ($2^{10}=1{,}024$ permutations, $p_{\min}=2/1024=0.001953125 < 0.05/3 = 0.01667$), **Holm–Bonferroni** over $m=3$, with 95% paired-bootstrap CIs (`10,000` resamples, seed `0`).

- **Six Required Analytical Distinctions (Sol §6):**
  1. **Absolute vs. normalized gamma power:** raw Welch band-mean power `P_raw(50–80)` & `P_raw(50–150)`, Poisson-subtracted excess `P_excess`, rate-normalized `M_mod(50–80)` & `M_mod(50–150)` (dB), Poisson ratio, cross-module relative power `S/M/D`, and 21-channel normalized `R`.
  2. **Spiking vs. current-derived field spectra:** Tier 1a/1b (`counts`: `M_E` and `E+PV+SOM`), Tier 2 unit RWS (`g_nS`: $L_-$ and $L_+$), Tier 3 kernel-$K$ (`e2_scorer` at $\sigma \in \{0.15, 0.20\}$ for $L_-$ and $L_+$).
  3. **Local `M` vs. cross-module propagation:** all 3 modules (`S, M, D`) gamma & alpha-beta power plus inter-module cross-spectral coherence (`(S,M)` and `(M,D)` in `10–30 Hz`, `50–80 Hz`, `50–150 Hz` on `counts` and RWS $L_-$).
  4. **Gamma recovery vs. deep alpha-beta preservation:** official `e2_scorer.py:192` joint motif criteria (`r_gm >= 0.6`, `r_ab >= 0.6`, `crossing_2se`, `perm_rank == 1`, `r_proto > max(smooth_p95, identical_control)`, `halves["agree"]`), `mid_gamma` (`-0.2..0`), plus deep-`D` `10–30 Hz` power and $\Delta r_{ab}$ ($\Delta r_{gm} \ge +0.15$ meaningful threshold; `r_ab` preservation checked against `Ref`).
  5. **Kinetics, integrated conductance $Q$, and 9-block firing rates (`{S,M,D}_{E,PV,SOM}`):** report `wpeM`, $Q$, and all 9 population firing rates across `s11..s20` without equating `M_mod` normalization to rate-independent dynamics.
  6. **RWS sign ($L_-$ vs. $L_+$) & kernel width ($\sigma = 0.15$ vs. `0.20`) sensitivity** across `50–150 Hz` and `50–80 Hz`.

- **Outcome Classification:**
  - `MOTIF_RECOVERED`: Tier 3 `L_-` ($\sigma=0.15$) `motif_pass` or `r_gm` rises meaningfully ($\Delta r_{gm} \ge +0.15$, $p_{\text{Holm}}<0.05$) with `r_ab` preserved (`r_ab >= 0.6` or $\Delta r_{ab} > -0.10$) and `A1_tau4p5_Q40` / `A2_tau3p0_rm` outperforming `W1_tau8_matchA1` / `Ref`.
  - `GAMMA_RECOVERED_AB_DETERIORATED`: Tier 3 gamma improves ($\Delta r_{gm} \ge +0.15$, $p_{\text{Holm}}<0.05$) while `r_ab` deteriorates ($\Delta r_{ab} \le -0.10$ or `r_ab < 0.6`).
  - `CIRCUIT_READOUT_DISSOCIATION`: Tier 1 `M` spiking gamma rises significantly ($\ge +1.0$ dB, $p_{\text{Holm}}<0.05$) while Tier 2 ($L_-/L_+$) or Tier 3 ($K$) fails ($\Delta r_{gm} < +0.15$).
  - `STRENGTH_ARTIFACT`: `W1_tau8_matchA1` reproduces `A1_tau4p5_Q40` without significant kinetic advantage.
  - `COUPLED_NULL`: Stage 1 `M` spiking improvement disappears in the coupled `S-M-D` column and Tier 3 fails.

---

## 3. Stop States & Visualization Contract

- **Stop states:** any module `E` rate (`S_E`, `M_E`, `D_E`) `< 0.1 Hz` or `> 100 Hz`; pilot `M_E` calibration fails $\pm 5\%$ on `s901, s902` within `wpeM in [0.25, 5.0]`; any NaN/Inf or incomplete `.npz`/`.json`; `V0`/`V1` visual inspection failure; `jaxfne_version != "0.5.9"` (`351f6048`), `edge_delivery != "event"`, `jax_devices != ["cpu:0"]`, `triple_drive != None`, or `git_dirty != False`.
- **Visualization contract (`results/viz/pve_kin_1b_stage2/`):**
  - `V0`: `results/viz/pve_kin_1b_stage2/jaxfne_network_hspice.png`
  - `V1`: `results/viz/pve_kin_1b_stage2/raster_initial_1000ms.png`
  - `V2`: `results/viz/pve_kin_1b_stage2/raster_final.png`
  - `V3`: `results/viz/pve_kin_1b_stage2/atlas/index.html` (`stage2_slm_and_tiers.png`)
