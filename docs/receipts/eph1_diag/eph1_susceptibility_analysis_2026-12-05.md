# `EPH-1` Susceptibility & Readout-Sensitivity Static Analysis (2026-12-05)

> **Status & Boundary:** Additive static & analytical diagnostic (`zero` new simulations). Preserves the sealed `EPH-1` `EPH1_POSITIVE_CONTROL_STOP` (`UNRESOLVED`, `H06 NOT TESTED`, `docs/receipts/eph1_result.md`) and the 2026-12-03 **deprioritization of `EPH-2`** (`docs/laminar_motif/DECISIONS_2026-12-03_EPH1_CLOSURE.md:61`). All constants verified directly from `jomission/laminar/eph1.py`, `jomission/laminar/eph1_readouts.py`, `41beee6:jaxfne/emitters_adex.py`, `results/laminar_e2/eph1_stage_b.json`, and `docs/receipts/eph1_diag/eph1_diagnostics.json`.

---

## 1. Exact Attenuation Chain (`q -> E_field -> Delta V_E -> RWS log a_u -> MDE`)

1. **Source currents `q` $\to$ slab-averaged `E_field` (`eph1.py:24-90`, `eph1_diagnostics.json:56-83,728-756,978-981`):**
   - Planar slab geometry (`sigma = 0.3` S/m, `T = 1750` um, disc radii `R_m = 197.61 / 124.12 / 133.53` um for `S/M/D`). `S` (`z_soma = +700` um) and `M` (`z_soma = 0` um) sit near their own slab centers, causing local geometric cancellation (`S` field variance is `91.2%` driven by `M` in seed 1 [`91.0%` 10-seed mean]; inter-module cancellation `D3 = 0.499` in `S`, `0.489` in `M`, `0.851` in `D`).
   - Resulting `a300` (`alpha = 3.0`) field SD: `S = 0.204`, `M = 0.392`, `D = 0.940` mV/mm (DC means `-0.280`, `+0.033`, `-0.580` mV/mm).
2. **`E_field` $\to$ feedback current `I_fb` (`eph1.py:30,113-133`, `eph1_diagnostics.json:27-55`):**
   - `K_EPH_MM = {"E": 0.12, "PV": 0.0, "SOM": 0.0}` mm (`g_L = 10.0` nS $\to$ `3.6 pA / (mV/mm)` at `alpha = 3`).
   - Resulting `I_fb` SD onto E cells: `0.735` (`S`), `1.411` (`M`), `3.383` (`D`) pA — only **`0.57%`, `0.56%`, `1.02%`** of common-mode recurrent synaptic SD (`128.2`, `252.0`, `332.1` pA, excluding independent Poisson drive).
3. **`I_fb` $\to$ conductance-shunted & low-pass `Delta V_E` (`41beee6:emitters_adex.py:37-50`, `eph1_diagnostics.json:172-257`):**
   - Total E-cell conductance `g_tot = g_L (10.0) + g_ext (11.2) + g_rec (35.35/37.81/38.53) = 56.55 / 59.01 / 59.73` nS yields **`g_L / g_tot = 0.1768 (S), 0.1695 (M), 0.1675 (D)`** (`~5.7–6.0x` shunt attenuation).
   - Leak-only polarization SD (`0.0735, 0.1411, 0.3383` mV) drops to **DC loaded SD `0.0130 (S), 0.0239 (M), 0.0566 (D)` mV** (`13–57 uV` at `alpha = 3`; `4.3–18.9 uV` at physical `alpha = 1`), i.e. **`0.65%–2.8%` of `Delta_T = 2.0` mV** (`V_T - E_L = 15.0` mV).
   - Membrane time constant `tau_eff = C_m / g_tot = 3.536 / 3.390 / 3.350` ms (`C_m = 200` pF) applies first-order low-pass gain `1 / sqrt(1 + (2 pi f tau_eff)^2)`: `0.914–0.922` at `20 Hz`, **`0.490–0.511` at `80 Hz`** (`6.4–28.9 uV`), and `0.287–0.302` at `150 Hz` (`DERIVED`; `V, w` unsaved, so AdEx `a = 4` nS DC shunt vs. near-`V_T` exponential gain remain `UNKNOWN`).
4. **Sparse `E` firing $\to$ `K_eph,I = 0` vs. GABA-dominated RWS (`eph1_diagnostics.json:431-513,844-872`):**
   - `E` cells fire sparsely (`S_E = 0.406`, `M_E = 0.717`, `D_E = 1.485` Hz; `|Delta E_rate| <= 0.021` Hz in `a300 - off`), whereas `PV` (`5.67, 11.81, 22.05` Hz) and `SOM` (`4.83, 6.71, 9.31` Hz) fire rapidly with `K_eph,PV = K_eph,SOM = 0`.
   - RWS (`|I_ampa| - 1.65*|I_gaba|`) weights each `GABA` synapse's charge `3.81x` (`14.5x` squared) vs. `AMPA`, so **`86.5% (S), 89.0% (M), 85.3% (D)`** of RWS variance comes from `I_gaba`.
5. **Broadband `log a_u` + twin decorrelation + Bonferroni $\to$ wide MDE (`eph1_readouts.py:332-377`, `eph1_stage_b.json:29-45`, `eph1_diagnostics.json:635-715`):**
   - `log a_u` averages `log(S_a300 / S_off)` uniformly across `1–150 Hz` (`67.3%` of bins in `50–150 Hz`), blind to phase/PLV and canceling opposing band shifts.
   - Chaos decorrelates `a300` from its `off` twin over `2–8 s` (`r = 0.164 (S), 0.387 (M), 0.240 (D)`), preserving `56.9–82.7%` of unpaired variance (`SD_paired = 0.1191 (S), 0.1161 (M), 0.2142 (D)`).
   - With `n = 10` (`5` × `1` s windows/run) and 4-way Bonferroni (`t_{0.99375, 9} = 3.110935` vs `2.262157`, `1.3752x`), `positive_control` rejection half-widths are **`±0.117 (S, [-11.1%, +12.4%]), ±0.114 (M, [-10.8%, +12.1%]), ±0.211 (D, [-19.0%, +23.5%])`**, corresponding to parametric paired-`t` 80%-power MDEs of `~0.150, 0.147, 0.271` (`+16%, +16%, +31%`) and exact sign-flip grid MDEs (`results/lansa_nulls/eph1_power/summary.json:64-68`) of `0.20, 0.20, 0.30` (`0.15` family).

---

## 2. Five Structural Bottlenecks (Null Physical Effect vs. Readout Insensitivity)

1. **Readout-generator decoupling:** `K_eph,PV = K_eph,SOM = 0` excludes direct field coupling from the `PV/SOM` populations that generate `85–89%` of RWS variance.
2. **Conductance shunting & membrane low-pass:** `g_L / g_tot ~ 0.17` and `tau_eff ~ 3.4 ms` attenuate E-cell polarization to `13–57 uV` DC (`6–29 uV` at `80 Hz`) at `alpha = 3`.
3. **Unobserved subthreshold & phase/E-spike observables:** `V(t)` and `w(t)` are unsaved; `positive_control` ignores spike-field PLV, band-specific redistribution, and E-spike/AMPA-only readouts.
4. **Twin decorrelation + short-window variance + 4-way Bonferroni:** Limits broadband `log a_u` detection to `>= 12–24%` (`16–31%` at 80% power).
5. **Baseline non-specificity in recovery (`SEAL_EPH1.md:83-88`):** `7/10` onset windows in `alpha = 0` seed 1 triggered spontaneous excursions, preventing pulse-specific recovery attribution.

---

## 3. Five Distinctions & Prerequisites Before Any Future `EPH-2`

`EPH-1` remains **`UNRESOLVED` (`EPH1_POSITIVE_CONTROL_STOP`, `H06 NOT TESTED`)**, and `EPH-2` remains **deprioritized / held**. Any eventual `EPH-2` design must explicitly separate five analytical levels:
1. **Physical field strength** (slab geometry, cancellation `D3`, `mV/mm` magnitude).
2. **Cellular susceptibility & membrane filtering** (`K_eph` across `E`, `PV`, and `SOM`; conductance shunt `g_L / g_tot`; low-pass `tau_eff`).
3. **Population-level synchronization** (spike-field phase locking / PLV beyond mean firing rates).
4. **Network amplification or cancellation** (coupled-column gain vs. twin decorrelation).
5. **Sensitivity of the measurement operator** (E-spike / E-current / PLV readouts vs. GABA-dominated RWS `log a_u`, plus separating **generation**, **segregation**, and **stability**, and saving `V(t)` summaries).
