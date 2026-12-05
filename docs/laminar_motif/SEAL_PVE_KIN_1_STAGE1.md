# Seal: `PVE-KIN-1` Stage 1 — Isolated-`M` `PV->E` Synaptic Kinetics Gate

> **STATUS: SEALED FOR STAGE 1 EXECUTION ONLY (`2026-12-05`).**
> **Owner Authorization:** Hamm (`2026-12-05T13:39:59-06:00`, `"proceed with recommended"` on [PVE_KIN_1_AUTHORIZATION_PACKET_2026-12-05.md](PVE_KIN_1_AUTHORIZATION_PACKET_2026-12-05.md) Option 1): authorizes **Stage 1 ONLY** and explicitly pins **`jaxfne 0.5.9` (`351f6048`)** at `/mnt/d/repos/_work/_temp_jaxfne_351f6048` on `vlix` CPU (`edge_delivery=event`). **Stage 2 is NOT authorized** until Stage 1 Gate outcome + `V0–V3` + analysis receipt are returned to the owner.
> **Baselines preserved:** `764831e` manuscript fidelity baseline (Batch 7 **98.0 / 100**), `2447f79` / `5367892` P0 diagnostic, and all existing sealed verdicts.

---

## 1. Stage 1 Design & Locked Experimental Arms

- **Substrate (`m_iso_kd1_sst15`):** Single-unit `M` layout (`E=3,668`, `PV=344`, `SOM=344`, `N=4,356`), $\rho = 1.0$, `p_local = 0.1399999` (`kd1` matching `t8b_ref_n4000_s1_T8.json:90`), `tau_sst_e = 15.0` ms (`gaba_sst`), no inter-unit `S`/`D` inputs, `T = 8.0` s (`2.0` s discard, `6.0` s analysis window), `dt = 0.1` ms.
- **Engine & Environment Pin:** `jaxfne 0.5.9` (`351f6048`, `JAXFNE_SITE=/mnt/d/repos/_work/_temp_jaxfne_351f6048`), `JAX_PLATFORMS=cpu`, `JAXFNE_EDGE_DELIVERY=event`, `float32` kernel, BLAS threads=1, $\le 11$ concurrent workers on `vlix`.
- **Paired fresh seeds (`n = 10`):** `s11..s20` (strictly disjoint from pilot calibration seeds `s901, s902`). Total production runs: `6` arms $\times$ `10` seeds = `60` runs.

| Arm | Layout | `M` `PV->E` $\tau$ (ms) | `M` `PV->E` $w$ (nS) | $Q = w\tau$ (nS·ms) | Delay (ms) | `ipvM` Calibration Rule | Discriminates |
|---|---|---|---|---|---|---|---|
| `Ref_isoM` | `m_iso_kd1_sst15` | `8.0` (`gaba`) | `5.0` | `40.0` | `2.0` | `0.0` pA (baseline) | Paired reference |
| `A1_tau4p5_Q40` | `m_iso_kd1_sst15_pveM4p5[_ipvM*]` | `4.5` (`gaba_pve`) | `8.889` | `40.0` | `2.0` | Pilot `s901, s902` $\pm 5\%$ `M_E` | **Timescale $\tau$ at fixed $Q$** (Herrera `Pvalb->E4` $\tau_{\text{slow}}=4.54$ ms) |
| `A2_tau3p0_Q40` | `m_iso_kd1_sst15_pveM3p0[_ipvM*]` | `3.0` (`gaba_pve`) | `13.333` | `40.0` | `2.0` | Pilot `s901, s902` $\pm 5\%$ `M_E` | Stronger fast-decay regime at fixed $Q$ |
| `W1_tau8_Q22p5` | `m_iso_kd1_sst15_wpeM0p5625[_ipvM*]` | `8.0` (`gaba`) | `2.8125` | `22.5` | `2.0` | Pilot `s901, s902` $\pm 5\%$ `M_E` | **Inhibitory strength $Q$ at fixed $\tau$** |
| `C1_delay1p0` | `m_iso_kd1_sst15_dpveM1p0[_ipvM*]` | `8.0` (`gaba`) | `5.0` | `40.0` | `1.0` | Pilot `s901, s902` $\pm 5\%$ `M_E` | **Synaptic latency** (Herrera `0.96` ms) |
| `B0_pv_ctrl` | `m_iso_kd1_sst15[_ipvM*]` | `8.0` (`gaba`) | `5.0` | `40.0` | `2.0` | Signed `ipvM` of largest `\|ipvM\|` in `{A1, A2, W1, C1}` (tie-break `+`) | **`ipvM` / `PV`-excitability control** |

---

## 2. Primary & Secondary Estimands, Multiplicity & Gate 1 Rule

- **Primary estimand (rate-invariant, single primary band `50–80 Hz`):**
  For each run (`2.0–8.0` s post-discard), bin `M_E` spike counts into `2 ms` bins, convert to per-neuron firing rate (spikes/s/neuron), compute Welch PSD (`fs = 500 Hz`, `nperseg = 500`, `noverlap = 250`, `scaling = "spectrum"`), subtract the per-neuron Poisson floor $P_{\text{Poisson}, M, E} = (2 r_{M,E} / N_{M,E}) \cdot \text{ENBW}$ (where $\text{ENBW} = f_s \sum w^2 / (\sum w)^2$ for periodic Hann `nperseg=500`), and compute:
  $$M_{\text{mod}}(50\text{--}80) = 10\log_{10}\!\left(\frac{\max\!\left(\text{mean}_{f \in [50,80]}\,(P_{M,E}(f) - P_{\text{Poisson}, M, E}),\,10^{-12}\right)}{r_{M,E}^2}\right).$$
- **Secondary estimands (reported, non-gating):** `M_mod(50–150 Hz)`, raw Poisson-floor ratio (`50–80` and `50–150 Hz`), `1/f` residual (`50–80 Hz`), `E+PV+SOM` aggregate/per-neuron `M_mod(50–80 Hz)`, dominant frequency (`4–150 Hz`), and per-cell-type (`E, PV, SOM`) mean firing rates.
- **Hypothesis tests & multiplicity (`n = 10` paired seeds `s11..s20`):** Exact two-sided paired sign-flip permutation test ($2^{10} = 1{,}024$ permutations, $p_{\min} = 2/1024 = 0.001953125$), **Holm–Bonferroni** adjusted across the $m = 5$ primary contrasts (`A1, A2, W1, C1, B0_pv_ctrl` vs `Ref_isoM`), plus Holm–Bonferroni across the $m = 4$ non-control contrasts vs `B0_pv_ctrl` (and reported conservatively at $m = 5$ in the Gate 1 Intersection-Union test), with 95% paired-bootstrap confidence intervals (10,000 resamples, seed `0`).
- **Gate 1 Advancement Rule (`PASS` vs `STOP`):** Advance to Stage 2 recommendation **only** if at least one non-control arm (`A1`, `A2`, `W1`, or `C1`) satisfies all three:
  1. Stability: all 10 seeds satisfy `0.1 Hz <= M_E <= 100 Hz` and finite spectra;
  2. Meaningful effect: mean $\Delta M_{\text{mod}}(50\text{--}80) \ge +1.0$ dB above **both** `Ref_isoM` and `B0_pv_ctrl`;
  3. Intersection-Union significance: $\max(p^{\text{Holm}(m=5)}_{\text{vs Ref}},\, p^{\text{Holm}(m=5)}_{\text{vs B0}}) < 0.05$.
  Otherwise **STOP at Stage 1** (do not retune; report sealed negative/null).

---

## 3. Stop States, Provenance & Visualization Contract

- **Stop states:** `M_E < 0.1 Hz` or `> 100 Hz`; pilot `M_E` calibration fails $\pm 5\%$ on `s901, s902` (or `|ipvM| > 500 pA`); any NaN/Inf or incomplete `.npz`/`.json`; `V0`/`V1` visual inspection failure; `jaxfne_version != "0.5.9"` (`351f6048`) or `edge_delivery != "event"`; `git_dirty == True`.
- **Visualization contract (`results/viz/pve_kin_1/`):**
  - `V0`: `results/viz/pve_kin_1/jaxfne_network_hspice.png` (construct-only, generated & inspected before simulation)
  - `V1`: `results/viz/pve_kin_1/raster_initial_1000ms.png` (`0–1000 ms` on `Ref_isoM` + `A1` `s11`, generated & inspected before the 60-run sweep)
  - `V2`: `results/viz/pve_kin_1/raster_final.png` (`2000–3000 ms` across all 6 arms on `s11`, matching `V1` conventions)
  - `V3`: `results/viz/pve_kin_1/atlas/index.html` (with `stage1_spectra_and_gate.png`)
