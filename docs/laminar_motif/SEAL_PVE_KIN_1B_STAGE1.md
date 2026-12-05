# Seal: `PVE-KIN-1b` Stage 1 — Effective-Inhibition Rate-Matched `PV->E` Kinetics Gate

> **STATUS: SEALED FOR STAGE 1 EXECUTION ONLY (`2026-12-05`).**
> **Owner Authorization:** Hamm (`2026-12-05T14:32:00-06:00`, `"proceed"` on Option 1): authorizes **Stage 1 ONLY** of `PVE-KIN-1b` and explicitly pins **`jaxfne 0.5.9` (`351f6048`)** at `/mnt/d/repos/_work/_temp_jaxfne_351f6048` on `vlix` CPU (`edge_delivery=event`). **Stage 2 is NOT authorized** until the Stage 1 Gate outcome + `V0–V3` + analysis receipt are returned to the owner.
> **Supersedes `PVE-KIN-1` pilot stop (`25247b7`):** In [SEAL_PVE_KIN_1_STAGE1.md](SEAL_PVE_KIN_1_STAGE1.md), `W1_tau8_Q22p5` (`M_E = 11.33 Hz` uncalibrated) failed to bracket `Ref_isoM` (`0.8638 Hz`) within `|ipvM| <= 500 pA` (`0.9876 Hz` at `+500 pA`, `0` test seeds run). `PVE-KIN-1b` replaces `ipvM` tonic PV depolarization (`ipvM = 0` everywhere) with `w_pve` (`wpeM`) effective-inhibition rate-matching on `s901, s902`.
> **Baselines preserved:** `764831e` manuscript fidelity baseline (Batch 7 **98.0 / 100**), `2447f79` / `5367892` P0 diagnostic, and `25247b7` (`SEAL_PVE_KIN_1_STAGE1.md` kept intact).

---

## 1. Stage 1 Design & Locked Experimental Arms

- **Substrate (`m_iso_kd1_sst15`):** Single-unit `M` layout (`E=3,668`, `PV=344`, `SOM=344`, `N=4,356`), $\rho = 1.0$, `p_local = 0.1399999` (`kd1` matching `t8b_ref_n4000_s1_T8.json:90`), `tau_sst_e = 15.0` ms (`gaba_sst`), `ipvM = 0.0` pA for all 6 arms, no inter-unit `S`/`D` inputs, `T = 8.0` s (`2.0` s discard, `6.0` s analysis window), `dt = 0.1` ms.
- **Engine & Environment Pin:** `jaxfne 0.5.9` (`351f6048`, `JAXFNE_SITE=/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `JAX_PLATFORMS=cpu`, `JAXFNE_EDGE_DELIVERY=event`, `float32` kernel, BLAS threads=1, $\le 11$ concurrent workers on `vlix`.
- **Paired fresh seeds (`n = 10`):** `s11..s20` (strictly disjoint from pilot calibration seeds `s901, s902`). Total production runs: `6` arms $\times$ `10` seeds = `60` runs.

| Arm | Layout | `M` `PV->E` $\tau$ (ms) | `M` `PV->E` $w$ scale (`wpeM`) | Delay (ms) | `wpeM` Pilot Calibration (`s901, s902`) | Role |
|---|---|---|---|---|---|---|
| `Ref_isoM` | `m_iso_kd1_sst15` | `8.0` (`gaba`) | `1.0` (`w = 5.0` nS) | `2.0` | Fixed (`~0.864 Hz`) | Low-rate paired reference |
| `A1_tau4p5_rm` | `m_iso_kd1_sst15_pveM4p5_wpeM<x>` | `4.5` (`gaba_pve`) | Calibrated (`wpeM * 8.889`) | `2.0` | `wpeM` tuned to `Ref_isoM` `M_E ± 5%` | **Timescale $\tau=4.5$ ms at matched `0.86 Hz`** |
| `A2_tau3p0_rm` | `m_iso_kd1_sst15_pveM3p0_wpeM<x>` | `3.0` (`gaba_pve`) | Calibrated (`wpeM * 13.333`) | `2.0` | `wpeM` tuned to `Ref_isoM` `M_E ± 5%` | **Timescale $\tau=3.0$ ms at matched `0.86 Hz`** |
| `C1_delay1p0_rm` | `m_iso_kd1_sst15_dpveM1p0_wpeM<x>` | `8.0` (`gaba`) | Calibrated (`wpeM * 5.0`) | `1.0` | `wpeM` tuned to `Ref_isoM` `M_E ± 5%` | **Synaptic latency `1.0 ms` at matched `0.86 Hz`** |
| `A1_tau4p5_Q40` | `m_iso_kd1_sst15_pveM4p5` | `4.5` (`gaba_pve`) | `1.0` (`w = 8.889` nS, $Q=40$) | `2.0` | Fixed (`~2.36 Hz`) | Uncalibrated fixed-$Q$ regime |
| `W1_tau8_matchA1` | `m_iso_kd1_sst15_wpeM<x>` | `8.0` (`gaba`) | Calibrated (`wpeM * 5.0`) | `2.0` | `wpeM` tuned to `A1_tau4p5_Q40` `M_E ± 5%` | **Strength control matched to `A1_tau4p5_Q40` (`~2.36 Hz`)** |

---

## 2. Primary & Secondary Estimands, Multiplicity & Gate 1 Rule

- **Primary estimand (rate-invariant, single primary band `50–80 Hz`):**
  For each run (`2.0–8.0` s post-discard), bin `M_E` spike counts into `2 ms` bins, convert to per-neuron firing rate (spikes/s/neuron), compute Welch PSD (`fs = 500 Hz`, `nperseg = 500`, `noverlap = 250`, `scaling = "spectrum"`), subtract the per-neuron Poisson floor $P_{\text{Poisson}, M, E} = (2 r_{M,E} / N_{M,E}) \cdot \text{ENBW}$ (where $\text{ENBW} = f_s \sum w^2 / (\sum w)^2$ for periodic Hann `nperseg=500`), and compute:
  $$M_{\text{mod}}(50\text{--}80) = 10\log_{10}\!\left(\frac{\max\!\left(\text{mean}_{f \in [50,80]}\,(P_{M,E}(f) - P_{\text{Poisson}, M, E}),\,10^{-12}\right)}{r_{M,E}^2}\right).$$
- **Secondary estimands (reported, non-gating):** `M_mod(50–150 Hz)`, raw Poisson-floor ratio (`50–80` and `50–150 Hz`), `1/f` residual (`50–80 Hz`), `E+PV+SOM` aggregate/per-neuron `M_mod(50–80 Hz)`, dominant frequency (`4–150 Hz`), and per-cell-type (`E, PV, SOM`) mean firing rates.
- **Locked Primary Contrasts (`m = 4`, `n = 10` paired seeds `s11..s20`):**
  1. `A1_tau4p5_rm` vs `Ref_isoM` (`tau = 4.5` ms at `0.86 Hz`)
  2. `A2_tau3p0_rm` vs `Ref_isoM` (`tau = 3.0` ms at `0.86 Hz`)
  3. `C1_delay1p0_rm` vs `Ref_isoM` (`delay = 1.0` ms at `0.86 Hz`)
  4. `A1_tau4p5_Q40` vs `W1_tau8_matchA1` (`tau = 4.5` ms vs `8.0` ms at `2.36 Hz`)
  Exact two-sided paired sign-flip permutation test ($2^{10} = 1{,}024$ permutations, $p_{\min} = 2/1024 = 0.001953125 < 0.05/4 = 0.0125$), **Holm–Bonferroni** adjusted over $m = 4$ primary contrasts, with 95% paired-bootstrap confidence intervals (10,000 resamples, seed `0`).
- **Gate 1 Advancement Rule (`PASS` vs `STOP`):** Advance to Stage 2 recommendation **only** if at least one of the 4 primary contrasts satisfies all three:
  1. Stability: all 10 seeds of both arms satisfy `0.1 Hz <= M_E <= 100 Hz` and finite spectra;
  2. Meaningful effect: mean $\Delta M_{\text{mod}}(50\text{--}80) \ge +1.0$ dB;
  3. Multiplicity-adjusted significance: $p^{\text{Holm}(m=4)} < 0.05$.
  Otherwise **STOP at Stage 1** (do not retune; report sealed negative/null).

---

## 3. Stop States, Provenance & Visualization Contract

- **Stop states:** `M_E < 0.1 Hz` or `> 100 Hz`; pilot `M_E` calibration fails $\pm 5\%$ on `s901, s902` within `wpeM in [0.25, 5.0]`; any NaN/Inf or incomplete `.npz`/`.json`; `V0`/`V1` visual inspection failure; `jaxfne_version != "0.5.9"` (`351f6048`), `edge_delivery != "event"`, or `jax_devices != ["cpu:0"]`; `git_dirty == True`.
- **Visualization contract (`results/viz/pve_kin_1b/`):**
  - `V0`: `results/viz/pve_kin_1b/jaxfne_network_hspice.png` (construct-only, generated & inspected before simulation)
  - `V1`: `results/viz/pve_kin_1b/raster_initial_1000ms.png` (`0–1000 ms` on `Ref_isoM`, `A1_tau4p5_rm`, `A1_tau4p5_Q40` `s11`, generated & inspected before the 60-run sweep)
  - `V2`: `results/viz/pve_kin_1b/raster_final.png` (`2000–3000 ms` across all 6 arms on `s11`, matching `V1` conventions)
  - `V3`: `results/viz/pve_kin_1b/atlas/index.html` (with `stage1_spectra_and_gate.png`)
