# LANSA Scientific Synthesis & Read-Only Frontend Blueprint

Canonical midend synthesis for the LANSA programme, integrating the biophysical forward-model findings, morphological transfer-function dispersion vs. cross-cell neuronal source coherence, spectrum-blind emergence diagnosis, test-tier baseline classification, and the read-only editorial blueprint for any future manuscript beyond frozen `paper/jomission_lansa_v2_9/`.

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
4. **Q4 (Geometry, covariance, and observability):** How do compartment targeting, macaque apical morphology, morphological transfer-function dispersion, neuronal source coherence, and electrode referencing jointly determine extracellular SL expression and inverse identifiability?

---

## 2. Consolidated Quantitative Findings (Observed)

### 2.1 Preceding-Sample FIR Reconstruction vs. Lagged Prediction (`spectral_decomp_and_fir_controls_v2_summary.json`)
- **Rates only (`base_syn_lfp`):** `cv_long_k0 = 0.2076`, `cv_long_k1 = 0.1954`.
- **Rates + synaptic currents (`rates_plus_syn`):** `cv_long_k0 = 0.9994` vs. `cv_long_k1 = 0.2054`.
- **Interpretation:** Near-perfect $R^2$ (`0.9994`) requires contemporaneous (`k=0`) synaptic currents that are themselves ingredients of the field generator; lagged prediction from preceding samples (`k=1`, >= 5 ms) collapses to `0.2054`. No causal identification is established by these regression fits.

### 2.2 Source-Geometry Factorial & Macaque Heterogeneity (`source_geometry_factorial_and_heterogeneity.json`)
Evaluated across $n=10$ `Stage2:Ref` archives (`parity_rung0_err = 1.110e-16`, `max_kirchhoff_err = 1.388e-16`, `max_cov_rel_closure_err = 5.259e-16`), applying a **common** 9-channel source covariance $S(f)$ across heterogeneous morphological transfer functions $K_m(z, f)$:

| Macaque Area | Coherent `r_ab` | Coherent `r_gm40` | Coherent `D/S` | Incoherent `r_ab` | Incoherent `r_gm40` | Incoherent `D/S` | Cov `diag` | Cov `diag+within` | Cov `full` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **V1** | `0.4014 ± 0.0430` | `0.3638 ± 0.0513` | `1.378` | `0.1768 ± 0.0850` | `0.6958 ± 0.0405` | `0.886` | `0.2232` | `0.2207` | `0.4014` |
| **V4/IT** | `0.3461 ± 0.0245` | `0.4895 ± 0.0521` | `1.245` | `-0.3417 ± 0.0727` | `0.6004 ± 0.0347` | `0.750` | `-0.0108` | `0.0270` | `0.3461` |
| **dlPFC** | `0.6954 ± 0.0168` | `0.6309 ± 0.0362` | `2.555` | `-0.1789 ± 0.0857` | `0.6009 ± 0.0311` | `0.987` | `0.2683` | `0.4402` | `0.6954` |

### 2.3 Morphological Transfer-Function Dispersion Normalization (`coherent_incoherent_norm_check.json`)
Exact algebraic identity verified to machine precision (`parity_rung0_err = 1.110e-16`, `max_kirchhoff_err = 1.388e-16`, `max_disp_rel_closure_err = 9.657e-16`):
$$P_{\mathrm{inc}} = P_{\mathrm{coh}} + P_{\mathrm{disp}}, \qquad P_{\mathrm{disp}} = \frac{1}{M}\sum_{m=1}^{M} (K_m - \bar{K})\,S\,(K_m - \bar{K})^*$$

| Macaque Area | Layer Retention `coh/inc` (S / M / D) | `P_inc / P_coh` | `P_inc` `r_ab` | `P_inc` (layer-norm matched) `r_ab` | `P_disp` `r_ab` | `P_disp` `D/S` |
|---|---|---:|---:|---:|---:|---:|
| **V1** | `0.369 / 0.549 / 0.567` | `1.806` | `0.1768` | `0.3714` | `-0.2148` | `0.320` |
| **V4/IT** | `0.415 / 0.560 / 0.545` | `1.867` | `-0.3417` | `-0.1815` | `-0.6207` | `0.250` |
| **dlPFC** | `0.470 / 0.560 / 0.514` | `1.983` | `-0.1789` | `-0.0875` | `-0.8122` | `0.235` |

- **Scope & Distinction:** This experiment applies a *common* 9-channel source covariance $S(f)$ to different morphological transfer functions $K_m$; it isolates **morphological transfer-function dispersion** ($K_m - \bar{K}$) and does **not** independently estimate arbitrary cross-cell neuronal source covariance. The coherent-vs-incoherent gap is not a uniform `1/M` vs. `1/M^2` scaling artifact or a per-layer RMS norm mismatch (`r_ab` remains `-0.1815` in V4/IT and `-0.0875` in dlPFC after layer-norm matching) because $P_{\mathrm{disp}}$ is superficial-biased (`D/S = 0.235–0.320`, `r_ab = -0.215` to `-0.812`).

### 2.4 Cross-Cell Neuronal Source Coherence vs. Morphological Dispersion (`coherence_vs_dispersion_analysis.json`)
To separate morphological transfer-function dispersion from parameterized neuronal source coherence under shared $S(f)$ (`parity_rung0_err = 1.110e-16`, `max_kirchhoff_err = 1.388e-16`, `max_uniform_direct_rel_err = 1.692e-15`, `min_psd_eig = -1.110e-16`):
$$P(\rho, M_{\mathrm{eff}}) = \left(\rho + \frac{1-\rho}{M_{\mathrm{eff}}}\right) P_{\mathrm{coh}} + \frac{1-\rho}{M_{\mathrm{eff}}} P_{\mathrm{disp}}$$

| Macaque Area | `M_eff=500, rho=0` `r_ab` / `r_gm40` | `M_eff=500, rho=0.01` `r_ab` / `r_gm40` | Depth `lambda_c=0.10mm` `r_ab` / `r_gm40` | `deep_enhanced` `(0.005,0.005,0.10)` `r_ab` / `r_gm40` | `band_diff` `(ab=0.05, gm=0.005)` `r_ab` / `r_gm40` |
|---|---:|---:|---:|---:|---:|
| **V1** | `0.1768 / 0.6958` | `0.3843 / 0.4864` | `0.3899 / 0.4800` | `0.4400 / -0.1945` | `0.3986 / 0.5603` |
| **V4/IT** | `-0.3417 / 0.6004` | `0.2361 / 0.5850` | `0.1858 / 0.4947` | `0.2683 / -0.7816` | `0.3244 / 0.6191` |
| **dlPFC** | `-0.1789 / 0.6009` | `0.5937 / 0.6824` | `0.5551 / 0.6166` | `0.6598 / -0.5804` | `0.6762 / 0.6919` |

- **Mechanistic Result:** At $M_{\mathrm{eff}} = 500$, even `1%` uniform cross-cell coherence ($\rho = 0.01$) flips `r_ab` positive in V4/IT (`-0.3417 -> +0.2361`) and dlPFC (`-0.1789 -> +0.5937`). Band-differential coherence (`rho_ab = 0.05`, `rho_gm = 0.005`) simultaneously yields positive `r_ab` and `r_gm40` across all three areas, whereas `deep_enhanced` inverts `r_gm40` (`-0.1945` to `-0.7816`). Note that cross-cell coherence is parameterized here under shared $S(f)$, not empirically estimated from single-cell traces.

### 2.5 Spectrum-Blind Emergence Diagnosis (`emergence_failure_diagnosis_v1.json`)
- Baseline recurrent-to-external excitatory ratio `g_rec_E / g_ext <= 0.0133` (`0.01325` in `D`, `B0`).
- Within the tested `I1` recurrent-excitation interventions on the `B0` baseline (`I1` in `0.223–0.314`), strengthening recurrent excitation recovers deep alpha/beta organization (`r_ab = +0.550`, `10–30 Hz` power `+4.09 dB`) while degrading gamma correspondence (`r_gm40 = +0.058`).

---

## 3. Seven Mandatory Scientific Qualifications

1. **Reconstruction vs. Preceding-Sample Prediction:** Contemporaneous (`k=0`) synaptic-current FIR fits (`0.9994`) represent instantaneous field reconstruction, not prediction from preceding samples (`k=1` `0.2054`), and establish no causal identification.
2. **Joint Geometry & Covariance Dependence:** Deep-layer apical geometry alone does not determine `r_ab`; superficial/middle-layer geometry (`S x M x D`) and cross-layer source covariance (`diag` vs `full`) jointly govern the profile.
3. **Morphological Dispersion vs. Neuronal Source Coherence:** `coherent_incoherent_norm_check.json` and `coherence_vs_dispersion_analysis.json` apply a common source covariance $S(f)$ across heterogeneous morphological transfer functions $K_m$; they isolate morphological transfer-function dispersion ($P_{\mathrm{disp}}$) and parameterize cross-cell coherence rather than independently estimating arbitrary cross-cell covariance.
4. **Passive Cable Limits:** Anatomically constrained passive Rall cables alone fail to rescue the SL motif under incoherent ($\rho = 0$) populations.
5. **Bounded Recurrent Excitation Trade-off:** In the tested `I1` recurrent-excitation interventions on the `B0` baseline, stronger recurrent excitation (`0.223–0.314`) improves deep alpha/beta at the expense of gamma correspondence (`r_gm40 = +0.058`); this trade-off is bounded to those tested interventions.
6. **Inverse Non-Identifiability:** LFP inversion is fundamentally ill-posed under Kirchhoff conservation without morphological and physiological priors; CSD vs. LFP SNR depends on source correlation length.
7. **Frozen Manuscript Boundary:** `paper/jomission_lansa/` through `paper/jomission_lansa_v2_9/` and `paper/jomission_fixation_v1/` are frozen historical records and remain untouched.

---

## 4. Read-Only Frontend Editorial Blueprint (Derived from `v2.9` Audit)

When a future manuscript revision is authorized beyond `v2.9`, apply these non-destructive editorial transformations:
1. **Purge internal chronology & audit jargon:** Remove "withdrawing an earlier claim/artifact/stall," "repaired guide tube" / `corrected gt200`, `sealed cohort`, `qualified`, `parity err`, and `(v2)` banners. Replace `E0`–`E4` with descriptive biological arm names and `R0`–`R6` in prose with physical step names.
2. **Tighten Abstract & Results around Q1–Q4:** Move `dt = 0.1 ms`, `p_floor = 0`, `0.0039 pA`, `15,646 pA`, and `5 ms blocked-CV FIR` hyperparameters out of the Abstract (`main.tex:33`) into Methods/Supplement. Introduce forward LFP referencing before comparing proxy vs. LFP across emergence arms (`main.tex:74`), and split `Results 4` (`main.tex:120–185`) into *(4a) Compartment Routing & Apical Geometry* and *(4b) Inverse Observability & CSD Limits*.
3. **Repair `figS28` & `supplement.tex:446` mismatch:** Include `E3` and `VIP` (with `L2/3, L4, L5/6` labels) in `figS28A`, align `figS28C–D` with `supplement.tex:446` (or update the caption to match `r_gamma` + `L4 dB over 1/f`), and remove `(v2)`.
4. **Fix matplotlib typography (`fig3`–`fig8`, `figS29`):** Render proper mathtext (`$r_{\alpha\beta}$`, `$I_{m,s}$`, `$\phi_{\mathrm{ref}}$`, `$|G_{\mathrm{L4}\to\mathrm{L2/3}}(f)|$`), replace `I_m === 0` with `$I_m \equiv 0$`, remove `RhoTest` / `zero negative R2` / `Qualified`, and define `k=0` / `k=1` in `figS29` and `supplement.tex:453, 516`.

---

## 5. Test-Tier Baseline Classification (Observed, Non-Hardening)

Failures observed during an unflagged bare `pytest tests` run are classified against `manifests/test_tiers.json` and known baselines (no full-suite pass is claimed; no unrelated hardening campaign is initiated):

| Test | Declared Tier | Observed Behavior | Classification |
|---|---|---|---|
| `tests/test_harness_state.py::test_test_tiers_consistent` | Tier 0 (`401/402` Tier-0 pass) | Fails asserting `tests/test_lansa_p0_geometry_and_emergence_diagnosis.py` is not Tier 3 | Pre-existing regex false positive (`json\.dump` matching read-only `json.dumps` at `test_lansa_p0_geometry_and_emergence_diagnosis.py:30`, from `65f261e`) |
| `tests/test_hdp_scale.py` | Tier 3 (explicitly ignored in Tier 2) | Fails with `SealedArtifactWriteError` on `results/hdp_scale_shape_s*.json` | Expected seal-guard enforcement (`ENV-BATTERY-REWRITES-RESULTS`) when run outside an authorizing TODO |
| `tests/test_adex_hdp_adaptation.py` | Tier 1 | Passes `8/8` standalone and `30/30` with `test_activity_balance*.py` | CPU-only `jaxfne 0.5.8` venv; bare whole-tree failure was order/cross-contamination outside declared Tier 1/2 invocations |
| `tests/test_hdp_integration.py` | Tier 1/2 simulating | Passes `2/2` standalone | Same whole-tree cross-contamination artifact; not a standalone HDP regression |
| `tests/test_hdp_attractor.py` | Tier 1/2 simulating | Passes `36/36` standalone | Same whole-tree cross-contamination artifact; not a standalone HDP regression |
