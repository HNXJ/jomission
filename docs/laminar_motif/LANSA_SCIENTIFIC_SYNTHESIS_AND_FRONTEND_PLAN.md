# LANSA Scientific Synthesis & Read-Only Frontend Blueprint

Canonical midend synthesis for the LANSA programme, integrating the biophysical forward-model findings, coherent-vs-incoherent population normalization check, spectrum-blind emergence diagnosis, and the read-only editorial blueprint for any future manuscript beyond frozen `paper/jomission_lansa_v2_9/`.

---

## 1. Three-Object & Four-Question Architecture

To separate cortical neurobiology from internal lab chronology, all outward-facing LANSA synthesis is organized around **three physical signal objects** and **four scientific questions**:

| Object | Definition | Physical / Statistical Role |
|---|---|---|
| **1. Neuronal population activity** | Spiking rates & power spectra across L2/3 (`S`), L4 (`M`), L5/6 (`D`) | Circuit-level rhythm generation |
| **2. Local synaptic-current proxy** | Signed local transmembrane synaptic drive (`I_AMPA`, `I_GABA`) | Unprojected local drive; matches empirical SL motif in LFP space only as a non-physical proxy |
| **3. Conservation-closed extracellular LFP** | Kirchhoff-closed ($\sum I_m = 0$) 2-compartment / Rall-cable projection $\phi(z_k) = \sum K \cdot I_m - \phi_{\mathrm{ref}}$ | Physical extracellular observable measured by laminar probes |

**Four Scientific Questions:**
1. **Q1 (Reconstruction):** Can a biologically constrained cortical column reproduce the empirical spectrolaminar (SL) motif?
2. **Q2 (Emergence without spectral objectives):** Which components of laminar spectral organization emerge from physiological rate homeostasis and interneuron circuitry without oscillatory objectives?
3. **Q3 (Proxy-to-LFP biophysical divergence):** Why does a local synaptic proxy match empirical LFP profiles while Kirchhoff-closed physical forward LFP models diverge?
4. **Q4 (Geometry, covariance, and observability):** How do compartment targeting, macaque apical morphology, population coherence, and electrode referencing jointly determine extracellular SL expression and inverse identifiability?

---

## 2. Consolidated Quantitative Findings (Observed)

### 2.1 Causal FIR Reconstruction vs. Prediction (`spectral_decomp_and_fir_controls_v2_summary.json`)
- **Rates only (`base_syn_lfp`):** `cv_long_k0 = 0.2076`, `cv_long_k1 = 0.1954`.
- **Rates + synaptic currents (`rates_plus_syn`):** `cv_long_k0 = 0.9994` vs. `cv_long_k1 = 0.2054`.
- **Interpretation:** Near-perfect $R^2$ (`0.9994`) requires contemporaneous (`k=0`) synaptic currents that are themselves ingredients of the field generator; strictly causal lag-1+ prediction (`k=1`, >= 5 ms) collapses to `0.2054`.

### 2.2 Source-Geometry Factorial & Macaque Heterogeneity (`source_geometry_factorial_and_heterogeneity.json`)
Evaluated across $n=10$ `Stage2:Ref` archives (`parity_rung0_err = 1.110e-16`, `max_kirchhoff_err = 1.388e-16`, `max_cov_rel_closure_err = 5.259e-16`):

| Macaque Area | Coherent `r_ab` | Coherent `r_gm40` | Coherent `D/S` | Incoherent `r_ab` | Incoherent `r_gm40` | Incoherent `D/S` | Cov `diag` | Cov `diag+within` | Cov `full` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **V1** | `0.4014 ± 0.0430` | `0.3638 ± 0.0513` | `1.378` | `0.1768 ± 0.0850` | `0.6958 ± 0.0405` | `0.886` | `0.2232` | `0.2207` | `0.4014` |
| **V4/IT** | `0.3461 ± 0.0245` | `0.4895 ± 0.0521` | `1.245` | `-0.3417 ± 0.0727` | `0.6004 ± 0.0347` | `0.750` | `-0.0108` | `0.0270` | `0.3461` |
| **dlPFC** | `0.6954 ± 0.0168` | `0.6309 ± 0.0362` | `2.555` | `-0.1789 ± 0.0857` | `0.6009 ± 0.0311` | `0.987` | `0.2683` | `0.4402` | `0.6954` |

### 2.3 Coherent vs. Incoherent Population Normalization (`coherent_incoherent_norm_check.json`)
Exact algebraic identity verified to machine precision (`parity_rung0_err = 1.110e-16`, `max_kirchhoff_err = 1.388e-16`, `max_disp_rel_closure_err = 9.657e-16`):
$$P_{\mathrm{inc}} = P_{\mathrm{coh}} + P_{\mathrm{disp}}, \qquad P_{\mathrm{disp}} = \frac{1}{M}\sum_{m=1}^{M} (K_m - \bar{K})\,S\,(K_m - \bar{K})^*$$

| Macaque Area | Layer Retention `coh/inc` (S / M / D) | `P_inc / P_coh` | `P_inc` `r_ab` | `P_inc` (layer-norm matched) `r_ab` | `P_disp` `r_ab` | `P_disp` `D/S` |
|---|---|---:|---:|---:|---:|---:|
| **V1** | `0.369 / 0.549 / 0.567` | `1.806` | `0.1768` | `0.3714` | `-0.2148` | `0.320` |
| **V4/IT** | `0.415 / 0.560 / 0.545` | `1.867` | `-0.3417` | `-0.1815` | `-0.6207` | `0.250` |
| **dlPFC** | `0.470 / 0.560 / 0.514` | `1.983` | `-0.1789` | `-0.0875` | `-0.8122` | `0.235` |

- **Result:** The coherent-vs-incoherent gap is **not** a uniform `1/M` vs `1/M^2` scaling artifact (which cancels in z-scored profiles) and is **not** eliminated by per-layer RMS kernel-norm matching (`r_ab` remains `-0.1815` in V4/IT and `-0.0875` in dlPFC). Morphological dispersion $P_{\mathrm{disp}}$ is strongly superficial-biased (`D/S = 0.235–0.320`, `r_ab = -0.215` to `-0.812`).

### 2.4 Spectrum-Blind Emergence Diagnosis (`emergence_failure_diagnosis_v1.json`)
- Baseline recurrent-to-external excitatory ratio `g_rec_E / g_ext <= 0.0133` (`0.01325` in `D`, `B0`).
- Increasing recurrent excitation (`I1` in `0.223–0.314`) recovers deep alpha/beta organization (`r_ab = +0.550`, `10–30 Hz` power `+4.09 dB`) but degrades gamma correspondence (`r_gm40 = +0.058`).

---

## 3. Seven Mandatory Scientific Qualifications

1. **Reconstruction vs. Prediction:** Contemporaneous (`k=0`) synaptic-current FIR fits (`0.9994`) represent instantaneous field reconstruction, not causal prediction (`k=1` `0.2054`).
2. **Joint Geometry & Covariance Dependence:** Deep-layer apical geometry alone does not determine `r_ab`; superficial/middle-layer geometry (`S x M x D`) and cross-layer source covariance (`diag` vs `full`) jointly govern the profile.
3. **Coherence & Dispersion:** Incoherent population divergence persists after layer-norm matching because morphological dispersion $P_{\mathrm{disp}}$ injects superficial-skewed power.
4. **Passive Cable Limits:** Anatomically constrained passive Rall cables alone fail to rescue the SL motif under incoherent populations.
5. **Recurrent Excitation Trade-off:** Stronger recurrent excitation (`I1` `0.223–0.314`) improves deep alpha/beta at the expense of gamma correspondence (`r_gm40 = +0.058`).
6. **Inverse Non-Identifiability:** LFP inversion is fundamentally ill-posed under Kirchhoff conservation without morphological and physiological priors; CSD vs. LFP SNR depends on source correlation length.
7. **Frozen Manuscript Boundary:** `paper/jomission_lansa/` through `paper/jomission_lansa_v2_9/` are frozen historical records and remain untouched.

---

## 4. Read-Only Frontend Editorial Blueprint (Derived from `v2.9` Audit)

When a future manuscript revision is authorized beyond `v2.9`, apply these non-destructive editorial transformations:
1. **Purge internal chronology & audit jargon:** Remove "withdrawing an earlier claim/artifact/stall," "repaired guide tube" / `corrected gt200`, `sealed cohort`, `qualified`, `parity err`, and `(v2)` banners. Replace `E0`–`E4` with descriptive biological arm names and `R0`–`R6` in prose with physical step names.
2. **Tighten Abstract & Results around Q1–Q4:** Move `dt = 0.1 ms`, `p_floor = 0`, `0.0039 pA`, `15,646 pA`, and `5 ms blocked-CV FIR` hyperparameters out of the Abstract (`main.tex:33`) into Methods/Supplement. Introduce forward LFP referencing before comparing proxy vs. LFP across emergence arms (`main.tex:74`), and split `Results 4` (`main.tex:120–185`) into *(4a) Compartment Routing & Apical Geometry* and *(4b) Inverse Observability & CSD Limits*.
3. **Repair `figS28` & `supplement.tex:446` mismatch:** Include `E3` and `VIP` (with `L2/3, L4, L5/6` labels) in `figS28A`, align `figS28C–D` with `supplement.tex:446` (or update the caption to match `r_gamma` + `L4 dB over 1/f`), and remove `(v2)`.
4. **Fix matplotlib typography (`fig3`–`fig8`, `figS29`):** Render proper mathtext (`$r_{\alpha\beta}$`, `$I_{m,s}$`, `$\phi_{\mathrm{ref}}$`, `$|G_{\mathrm{L4}\to\mathrm{L2/3}}(f)|$`), replace `I_m === 0` with `$I_m \equiv 0$`, remove `RhoTest` / `zero negative R2` / `Qualified`, and define `k=0` / `k=1` in `figS29` and `supplement.tex:453, 516`.
