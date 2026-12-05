# Seal Candidate: `PVE-KIN-1` — Middle-Module `PV->E` Synaptic Kinetics & Observation-Model Discrimination

> **STATUS: SEAL CANDIDATE — AWAITING OWNER APPROVAL; DO NOT EXECUTE BEFORE SEAL.**
> Preserves `764831e` scientific fidelity baseline, `2447f79` P0 diagnostic, and all existing sealed verdicts. Zero new simulations executed.
> **Implementation status:** Required `caminos_stack.py` (`m_iso`, `gaba_pve_M`, per-rule `delay_ms`), `run_e2_stack.py` (`delay_ms` alignment), and `V0–V3` visualization hooks are **NOT YET IMPLEMENTED** (built only after owner authorization, before execution).

---

## 1. Scientific Motivation & Mechanistic Question

Herrera et al. (2026, DOI `10.64898/2026.11.04.763717`, Figs. 4–5; bioRxiv preprint) report that in a BPTT-trained mouse V1 model, isolated L4 sustains 50–80 Hz gamma oscillations and `Pvalb->E` synaptic kinetics ($\tau_{\text{fast}} = 1.49$ ms, $\tau_{\text{slow}} = 4.54$ ms, latency $0.96$ ms vs. $\tau_{\text{slow}} = 6.16$ ms in L6) strongly govern that frequency. In LANSA (`jomission/laminar/caminos_e0.py:17-20`), every module uses uniform `PV->E` kinetics (`TAU_I_MS = 8.0` ms, `DELAY_MS = 2.0` ms, `Q_INH = 5.0` nS, $Q = w\tau = 40.0$ nS·ms), and layer-specific `PV->E` kinetics were not tested.

The hardened P0 diagnostic (`docs/receipts/herrera_spike_compare_2026-12-05.md`) established on saved runs (`t8_ref` $n=3$, `t8b_ref` $n=3$, `eph1_off` unique $n=7$) that:
1. Module `M` peaks at `11–12 Hz` (`10–34 Hz` across `eph1_off`, `0/10` in `50–150 Hz`) and stays below `max(S, M, D)` (`D > M > S`), while already exhibiting a weaker sub-dominant `50–80 Hz` bump (`+2.60` to `+4.97 dB` over 1/f; `17.69–29.32x` Poisson floor).
2. The RWS proxy reverses the gamma ranking from `D > M > S` (spiking) to `S > M, D` (RWS).

**Question:** In the middle module `M`, does accelerating `PV->E` synaptic decay $\tau$ (at fixed conductance integral $Q = w\tau = 40.0$ nS·ms) or reducing `PV->E` delay increase `M` gamma modulation (`50–80 Hz` primary, `50–150 Hz` secondary) and full-column $r_{gm}$ independently of integrated inhibitory strength $Q$, firing-rate shifts, `ipvM` `PV`-excitability shifts, and the RWS/kernel observation operator?

---

## 2. Two-Stage Gated Architecture & Experimental Arms

### Stage 1 — Isolated-`M` Gate (Cheap Mechanistic Screen)
- **Substrate (`m_iso`, new single-unit `"M"` layout):** `E=3,668`, `PV=344`, `SST=344`, `total=4,356`, $\rho=1.0$, `p_local = 0.140` (`0.1399999`, matching `t8b_ref_n4000_s1_T8.json:90` `kd1`, NOT `0.135` `kd1p41`), `tau_sst_e=15.0` ms, `8.0 s`, `2.0 s` discard, `dt=0.1` ms. *(Boundary noted: isolated `M` omits the `2*K_INTER = 160` inter-unit E inputs from `S` and `D` present in Stage 2.)*
- **Paired fresh seeds:** `n = 10` (`s11..s20`), paired across all 6 arms below (`60` runs + `10` parallel pilot calibration runs on separate seeds `s901, s902`).

| Arm | `M` `PV->E` $\tau$ (ms) | `M` `PV->E` $w$ (nS) | $Q = w\tau$ (nS·ms) | Delay (ms) | Rate Control (`M_E` vs. `Ref_isoM`) | Discriminates |
|---|---|---|---|---|---|---|
| `Ref_isoM` | `8.0` | `5.0` | `40.0` | `2.0` | Baseline | Paired reference |
| `A1_tau4p5_Q40` | `4.5` | `8.889` | `40.0` | `2.0` | `ipvM` matched within $\pm 5\%$ (pilot `s901, s902`) | **Timescale $\tau$ at fixed $Q$** (Herrera `Pvalb->E4` $\tau_{\text{slow}}=4.54$ ms) |
| `A2_tau3p0_Q40` | `3.0` | `13.333` | `40.0` | `2.0` | `ipvM` matched within $\pm 5\%$ (pilot `s901, s902`) | Stronger fast-decay regime at fixed $Q$ |
| `W1_tau8_Q22p5` | `8.0` | `2.8125` | `22.5` | `2.0` | `ipvM` matched within $\pm 5\%$ (pilot `s901, s902`) | **Inhibitory strength $Q$ at fixed $\tau$** |
| `C1_delay1p0` | `8.0` | `5.0` | `40.0` | `1.0` | `ipvM` matched within $\pm 5\%$ (pilot `s901, s902`) | **Synaptic latency** (Herrera `0.96` ms) |
| `B0_pv_ctrl` | `8.0` | `5.0` | `40.0` | `2.0` | Largest `|ipvM|` used among `A1, A2, W1, C1` | **`ipvM` / `PV`-excitability control** without $\tau$/$Q$/delay change |

- **Gate 1 -> Stage 2 advancement rule:** Advance to Stage 2 only if at least one non-control arm (`A1`, `A2`, `W1`, or `C1`) passes stability (`0.1 Hz <= M_E <= 100 Hz`), achieves the Stage 1 primary meaningful effect ($\ge +1.0$ dB above both `Ref_isoM` and `B0_pv_ctrl`), and passes Intersection-Union significance ($\max(p_{\text{vs Ref}}, p_{\text{vs B0}}) < 0.05$ after **Holm–Bonferroni** over $m = 5$ primary contrasts on `50–80 Hz`). Otherwise **STOP at Stage 1**.

### Stage 2 — Full 3-Unit Column `S-M-D` & Alternative Readouts (`N = 14,251`, `n = 10` Paired Seeds)
- **Arms (`4` arms $\times$ `10` seeds `s11..s20` = `40` runs):** Paired `Ref`, **best advancing Stage 1 arm** (highest `50–80 Hz` `E`-rate-normalized gain among Holm-significant arms; if `W1` is the sole winner, run `Ref`, `W1`, `A1`, `B0_pv_ctrl` to avoid duplicating `W1`), `W1_tau8_Q22p5` (strength control), and `B0_pv_ctrl`, applied to `M` inside `e2_3unit_n4000_dens_k1_kd1_sst15`.
- **Fixed-circuit alternative readouts (zero extra simulation):** Every Stage 2 `<TAG>.npz` (`counts`, `g_nS`) is scored identically across:
  1. Spiking (`counts`: Tier 1a aggregate & Tier 1b per-neuron, `50–80` and `50–150 Hz`),
  2. Unit RWS (`g_nS`: $L_-$ and $L_+$, `50–80` and `50–150 Hz`),
  3. Kernel-$K$ probe (`e2_scorer.rp_map` at $\sigma \in \{0.15, 0.20\}$, `50–150` and `50–80 Hz`).

---

## 3. Prospective Estimands, Meaningful Effects, Uncertainty & Seed Justification

- **Stage 1 primary estimand (rate-invariant, single primary band):** Band-mean (`50–80 Hz`) rate-normalized `E`-population excess modulation power:
  $$M_{\text{mod}}(50\text{--}80) = 10\log_{10}\!\left(\frac{\max\!\left(\text{mean}_{f \in [50,80]}\,(P_{M,E}(f) - P_{\text{Poisson}, M, E}),\,10^{-12}\right)}{r_{M,E}^2}\right),$$
  which is invariant to mean firing rate $r_{M,E}$ under coherent modulation (whereas raw $P / P_{\text{Poisson}} \propto r_0$). Secondary estimands: `50–150 Hz` band-mean, raw Poisson-floor ratio, and `E+PV+SOM` spectra.
  - *Meaningful effect size:* $\Delta M_{\text{mod}}(50\text{--}80) \ge +1.0$ dB ($\ge 1.26\times$) above both `Ref_isoM` and `B0_pv_ctrl`.
- **Stage 2 primary estimands:** Paired $\Delta r_{gm}$ (`50–150 Hz` primary, `50–80 Hz` secondary), $\Delta\text{mid\_gamma}$ (`-0.2..0`), $\Delta r_{ab}$, and `M` spiking gamma excess.
  - *Meaningful effect size:* $\Delta r_{gm} \ge +0.15$ (or full `e2_scorer.py:192` joint motif recovery: `r_ab >= 0.6`, `r_gm >= 0.6`, `crossing_2se == True`, `perm_rank == 1`, `r_proto > max(smooth_p95, identical_control)`, and `halves["agree"] == True`). Note LANSA's proven single-M ceiling (`0.615` mid-depth gamma at $\sigma = 0.15$ vs. `0.85` observed without inter-unit coherence).
- **Sample size & multiplicity (`n = 10` paired seeds `s11..s20`):** Exact two-sided paired sign-flip test over $2^{10} = 1{,}024$ permutations has $p_{\min} = 2 / 1{,}024 = 0.001953125 < 0.05 / 5 = 0.01$, supporting **Holm–Bonferroni** control across the 5 primary Stage 1 contrasts (`A1, A2, W1, C1, B0_pv_ctrl` vs `Ref_isoM`), with 95% exact sign-flip / paired-bootstrap confidence intervals.

---

## 4. Falsifiers, Stop States, Provenance & Compute Budget

- **Explicit falsification outcomes:**
  1. *Timescale effect:* `A1` or `A2` passes Gate 1 (exceeds `Ref_isoM` and `B0_pv_ctrl`, $\ge +1.0$ dB, IUT Holm $p < 0.05$) and descriptively exceeds `W1` ($\ge +1.0$ dB).
  2. *Strength ($Q$) or `ipvM` artifact:* `W1` or `B0_pv_ctrl` reproduces `A1`/`A2` (falsifying pure timescale attribution).
  3. *Circuit-vs-readout dissociation:* Stage 2 `M` spiking gamma rises ($\ge +1.0$ dB, Holm $p < 0.05$) **and** `M == max(S, M, D)` in Tier 1a/1b while Tier 2 ($L_-/L_+$) or Tier 3 ($K$) fails ($\Delta r_{gm} < +0.15$), isolating RWS (Tier 1->2) vs. kernel $K$ (Tier 2->3).
  4. *Null:* Neither Stage 1 nor Stage 2 exceeds `B0_pv_ctrl` across `n = 10` paired seeds, falsifying `M` `PV->E` kinetics as a standalone explanation in this stationary-drive AdEx substrate.
- **Stop states:** `M_E < 0.1 Hz` (silence) or `> 100 Hz` (runaway); Stage 1 `M_E` calibration fails $\pm 5\%$ (`s901, s902` / Stage 1); any NaN/Inf or incomplete `.npz`; `V0`/`V1` visual failure; `jaxfne` != pinned `0.5.9` (`351f6048`) on `vlix` CPU (`edge_delivery=event`); `git_dirty = True`.
- **Authority & code prerequisites (required on seal approval):**
  - Explicit owner authorization in the seal header for `jaxfne 0.5.9 (351f6048)` on `PVE-KIN-1` (`AUTHORITY_RULING_2026-11-25_JAXFNE059.md` left unlisted families `NOT COVERED`).
  - Implement and unit-test `m_iso` (`"M"`, `p_local=0.140`), `gaba_pve_M`, and per-rule `delay_ms` in `caminos_stack.py` + `run_e2_stack.py:122` (`g_nS` delay alignment for `C1`), plus `lfp_weights` dynamic receptor check (`caminos_stack.py:378-401`).
- **Visualization contract (`manifests/visualization_contract.json`):** Artifacts under `results/viz/pve_kin_1/`: `V0` (`jaxfne_network_hspice.png`, construct-only before simulation), `V1` (`raster_initial_1000ms.png`, 0–1000 ms on `Ref_isoM` + `A1` `s11`, before interpretation), `V2` (`raster_final.png`), `V3` (`atlas/index.html`).
- **Compute budget (`vlix` CPU, 11-way concurrency, BLAS=1):** Grounded in `t8b_ref_n4000_s1_T8.json:155-158` (`459.13 s` total = `7.7 min` for `N=14,251`):
  - Stage 1 (`60` isolated-`M` runs, `N=4,356` $\approx 0.31\times$ cells, ~`2–3 min`/run inferred + `10` parallel pilot probes): **~18–25 min**.
  - Stage 2 (`40` full-column runs = `4` waves $\times \sim 7.7\text{ min}$): **~30–35 min**.
  - **Total maximum budget (if Stage 1 advances):** **~48–60 min** on `vlix` CPU.
