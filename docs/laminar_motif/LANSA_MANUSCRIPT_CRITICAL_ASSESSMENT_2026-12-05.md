# Critical Scientific Assessment of the LANSA Manuscript (`764831e`) vs. Published Literature (2026-12-05)

> **Scope & Baseline:** Sections 1–4 record the read-only scientific assessment of the frozen `764831e` manuscript against primary full-text sources: **Mendoza-Halliday et al. (2024)** (*Nat Neurosci*, `PMC10917659`), **Mejias et al. (2016)** (*Sci Adv*, `PMC5262462`), **Hagen et al. (2016)** (*Cereb Cortex*, `PMC6193674`), **Rimehaug et al. (2023)** (*eLife*, `PMC10393295`), **Herrera et al. (2026)** (bioRxiv PDF), and **Sanchez-Todo et al. (2023)** (*NeuroImage*). Engineering checklist scores (`98.0/100`, `355/355` M3 trace) are explicitly **not** substituted for scientific quality. Section 5 records post-`D8` standing after integrating Tier A additions into `paper/jomission_lansa/refs.bib` and `sections/*.tex` (with `tables/`, `data/`, and `CHECKLIST.md` untouched and `764831e` preserved in git history).

---

## 1. Comparative Matrix Against Directly Relevant Published Studies

| Dimension | Mendoza-Halliday et al. (2024, *Nat Neurosci*) | Mejias et al. (2016, *Sci Adv*) | Hagen et al. (2016, *Cereb Cortex*) & Rimehaug et al. (2023, *eLife*) | Herrera et al. (2026, bioRxiv) | Current LANSA Manuscript (`764831e`) |
|---|---|---|---|---|---|
| **Scientific Novelty** | Empirical discovery of ubiquitous primate spectrolaminar motif (`14` macaque areas + marmoset, human, mouse divergence) & `FLIP`/`vFLIP`. | Multiscale 30-area macaque SLN/FLN model linking FF gamma (`30–70 Hz`) & FB alpha-beta (`8–15 Hz`) + dynamic functional hierarchy. | `hybridLFPy` decoupling point-neuron spikes from multicompartment forward LFP (Hagen); 2-way spike/CSD dissociation in `>50k` HH V1 (Rimehaug). | BPTT-trained mouse V1 (`GLIF3`, `E, Pvalb, Sst, Vip, L1`) showing `L4` `Pvalb->E` kinetics (`4.54` vs `6.16 ms`) drive `50–80 Hz` L4 gamma. | First causal test of macaque density (`Mulvey 2024`) + `SST/PV` gradients in a 3-unit AdEx column with RWS/kernel field + null decompositions. |
| **Biological Plausibility** | In vivo laminar LFPs with electrolytic lesion histology. | Wilson-Cowan rate units (`L2/3`, `L5/6`); no spiking, no interneuron subtypes, no dendritic LFP. | High biophysical LFP/CSD plausibility (multicompartment morphologies, dendritic targeting); passive cables in Hagen 2016. | Large-scale spiking (`~67k` GLIF3 neurons [`66,552` core], `19` cell types) with mouse connectivity; omits dendritic dipoles & forward LFP. | Reduced 3-unit point-AdEx (`14,251` cells), no `VIP`, no dendrites in spiking, imposed `SST/PV` ramp opposite `Mulvey 2024` `CB/PV`, `0` drive to `SST`. |
| **Empirical Correspondence** | Ground-truth empirical dataset (`14` areas). | Captures V1 contrast gamma, interlaminar PAC, 30-area Granger hierarchy. | Captures Potjans-Diesmann LFP/CSD (Hagen); reproduces canonical mouse V1 flash CSD + grating tuning (Rimehaug). | Reproduces mouse V1 `50–80 Hz` L4 gamma & laminar power profile in spikes. | Matches deep alpha-beta (`r_ab = 0.83–0.86`), **fails mid-depth gamma** (`0.231–0.278` vs `0.85`; `0/6` ref runs and `0/12` ladder+confirmation runs pass `e2_scorer`). |
| **Causal Evidence** | Correlational/observational across areas & species (speculates PV/CB lamination drives species difference). | Rate-model perturbations of FF/FB drive, SLN, & top-down inputs. | Causal synaptic-placement vs weight dissociation of CSD vs spikes (Rimehaug); input correlation & density scaling (Hagen). | Causal `L4<->L6` parameter/cell-type swaps in BPTT model. | Strongest within-model causal controls: `T8B` gain-null (`phi_rgm = 1.00–1.02`), Poisson null (`0/21 > mid_gamma`), `EPH-1` (`alpha=3` STOP). |
| **Generalizability** | Primate-wide (`14` areas) + cross-species. | 30 macaque areas; generalizes across visual hierarchy & task states. | Generic `hybridLFPy` framework (Hagen); flash + drifting gratings out-of-class (Rimehaug). | Mouse V1 only. | Single isolated column (`C`) only; `LOAO` (`0.81/0.62 < 0.93`); no multi-area FF/FB; no non-stationary task drive. |
| **Predictive Value** | `FLIP` / `vFLIP` layer localization. | Predicts `L5/6->L2/3` interneuron PAC gating & dynamic hierarchy jumps. | Predicts realistic cell density cannot be downscaled under correlations (Hagen) & dendritic targeting shifts CSD without rate change (Rimehaug). | Predicts L4 `Pvalb->E` kinetics control gamma. | Predicts RWS/kernel readout inversions (`P0` `D>M>S` -> `S>M,D`) & that `M`-only `PV->E` speed-up breaks `r_ab` via `S` `10–30 Hz` surge (`PVE-KIN-1b`, not yet in `.tex`). |
| **Key Limitations** | No biophysical/circuit mechanism tested; debated ubiquity (`Mackey 2026`). | No spikes, no cell-type diversity, no dendritic LFP, parameter sensitivity. | Passive cables (Hagen); ~90 min/1 s on 384 cores prohibits full search (Rimehaug). | Preprint; no forward LFP; mouse-only. | Negative main result without `PVE-KIN-1b` resolution; missing core citations; `L_-` artifact in lone positive `e2x` run; repo lag & internal text contradictions. |

---

## 2. Frank Scientific Critique of the Current LANSA Manuscript (`764831e`)

1. **Missing core literature in `refs.bib`:** `paper/jomission_lansa/refs.bib` contains **zero entries** for **Mejias et al. (2016)**, **Hagen et al. (2016)**, **Rimehaug et al. (2023)**, or **Sanchez-Todo et al. (2023)**, and `introduction.tex:33` cites Herrera et al. (2026) only *"according to its abstract"*. Any computational neuroscience reviewer will immediately flag this gap.
2. **Severe repo-to-manuscript lag:** `discussion.tex:15,34` still calls `PV->E` kinetics *untested*, omitting **`PVE-KIN-1b`** (Stage 1 `+12.74 dB`, Stage 2 `mid_gamma 0.245->0.648` & `r_ab 0.860->0.036/-0.629`, and the Stage 2 AB decomposition), **`P0`** (`D>M>S` spiking vs `S>M,D` RWS inversion), and the 45-run **`O38S`** experiment (`-0.725..-0.738` across the 6 empirical U-shaped `SST/PVALB` arms; `-0.706..-0.740` across all 8 arms including `flat`/`rev`, `p=7.6e-8`).
3. **`EPH-1` omitted from `results.tex` & diagnostics omitted from `discussion.tex:66`:** `EPH-1` is specified in `methods.tex:398` and discussed in `discussion.tex:66` with no Results section or table, and omits the `eph1_diagnostics.md` biophysical explanation (conductance shunt `gL/g_tot ~ 0.17`, `13–57 uV` loaded SD, `K_eph,I=0` vs `85–89%` GABA RWS variance, twin decorrelation).
4. **Internal text gaps & contradictions:**
   - `methods.tex:194` and `results.tex:534` place `SST` (`-0.15`) and half `AMPA` (`-0.10`) on offset dendritic planes for CSD; `discussion.tex:66` explicitly reconciles the `SST` offset (*"assumes apical source positions that the model does not have"*, and `:50` Table 8 notes rows 2–3 require apical compartments), omitting only the half-`AMPA` `-0.10` offset.
   - `methods.tex:73` writes a delay-free Jacobian `H(w) = (iwI - J)^{-1}`, omitting the `2.0 ms` synaptic delay present in every simulation (`OPEN-80`).
5. **`L_-` sign-reversal artifact in the sole positive weight run:** `results.tex:272` highlights `e2x_weeM1p68_wesS0p5_wesM0p5` (`B=1.41`, `r_gm = 0.643`) as beating Poisson, but `docs/receipts/null_rws_scan_2026-12-04.md:32` proves it collapses to `0.411` under Mazzoni's additive `L_+`.
6. **Framing reads as an engineering audit log:** `abstract.tex` reads like a list of failed internal gates rather than a focused mechanistic paper.
7. **Single-column point-neuron ceiling:** Without either a coupled-column resolution of `(r_gm, r_ab)` (`PVE-KIN-2`) or a biophysical forward-LFP test (`hybridLFPy` replay), LANSA cannot yet compete with Mejias (2016) on multi-area dynamics or Hagen (2016)/Rimehaug (2023) on forward-modeled LFPs.

---

## 3. What LANSA Genuinely Adds to Published Knowledge

1. **First causal test of Mendoza-Halliday (2024)'s primate interneuron-composition hypothesis** in a macaque-density-constrained spiking column (`T8B`, `O38S`).
2. **Quantitative dissociation of amplitude-mediated density gamma (`phi_rgm = 1.00–1.02`) from genuine spectral-composition `SST/PV` alpha-beta control** (`T8B` gain-null decomposition).
3. **Separation of circuit dynamics from observation/normalization operators** (`P0` `D>M>S` $\to$ `S>M,D` inversion; `L_-` vs `L_+`; `max_c P` normalization `delta_norm = -0.276` in `W1`).
4. **Causal demonstration that fast `PV->E` kinetics recover middle-module gamma while destabilizing `S` `10–30 Hz` power** (`PVE-KIN-1b` Stage 1–2 + AB decomposition).
5. **First closed-loop, biophysically calibrated ephaptic sensitivity bound in a spectrolaminar column** (`EPH-1` + 6-stage shunting/GABA-RWS attenuation analysis).

---

## 4. `D8` Readiness & Minimum Necessary Scientific Additions

- **Tier A — Mandatory Zero-Sim Additions for `D8`:**
  1. Integrate `P0`, `PVE-KIN-1b` (Stages 1–2 + AB decomp with `A–D` caveats), `O38S`, and `EPH-1` Results + diagnostics (`results.tex`, `discussion.tex`).
  2. Add full citations & comparative discussion for **Mejias et al. (2016)**, **Hagen et al. (2016)**, **Rimehaug et al. (2023)**, **Sanchez-Todo et al. (2023)**, and full-text **Herrera et al. (2026)** in `refs.bib` / `introduction.tex` / `discussion.tex`.
  3. Resolve `methods.tex:73` (`OPEN-80` delayed Jacobian) and clarify static CSD offsets vs. point-neuron dynamics.
  4. Reframe `abstract.tex` and `discussion.tex` around **generation / segregation / stability** and the 7-step `D8` narrative.
- **Tier B — Minimum Prospective Additions That Materially Upgrade Competitiveness (Requires Hold Lift & Seals):**
  1. **`PVE-KIN-2`:** Tests whether a layer-specific `PV->E` gradient jointly achieves `r_gm >= 0.6` and `r_ab >= 0.6` (resolving the Stage 2 trade-off).
  2. **`hybridLFPy`-style forward LFP replay on saved spikes:** Tests whether the mid-depth gamma deficit and `L_-`/`L_+` sensitivity persist under realistic multicompartment dendritic dipoles.

---

## 5. Post-`D8` Standing & Minimum Remaining Experimental Program (2026-12-05)

`D8` integration (`paper/jomission_lansa/refs.bib` + `sections/*.tex`, preserving `764831e` in git history and `355/355` M3 traceability) **closes the Tier A zero-simulation gaps**:
- Incorporates `O38S`, `P0`, `PVE-KIN-1b` (Stage 1, Stage 2, and the 40-run alpha-beta decomposition with `A–D` qualifications), and `EPH-1` Results + 6-stage attenuation diagnostics directly into `results.tex` and `discussion.tex`.
- Adds full-text citations and comparative synthesis for `Mejias2016`, `Hagen2016`, `Rimehaug2023`, `SanchezTodo2023`, and `Herrera2026`.
- Fixes the delay-free Jacobian (`methods.tex`, `OPEN-80`) and reconciles the `0.643 -> 0.411` `L_+` collapse and half-`AMPA` `-0.10` CSD offset.
- Frames `abstract.tex`, `introduction.tex`, and `discussion.tex` around **spectral generation**, **laminar segregation**, and **dynamical stability**.

**No numerical scientific-quality score is assigned** pending direct owner inspection of the integrated `D8` manuscript. **Minimum remaining experimental program** (all held under simulation hold) needed for a competitive multi-area LANSA manuscript:
1. **Forward LFP replay (`Route A` population-kernel replay first):** Establish whether the `N_0` / `PVE-KIN-1b` motif conclusions survive a biophysical forward observation model (`FORWARD_LFP_REPLAY_FEASIBILITY_2026-12-05.md`).
2. **`GEOM-R2` parity re-verification & execution:** Clear the active `next_authorized_task` blocker.
3. **`PVE-KIN-2`:** Test whether a layer-specific `PV->E` gradient (`DESIGN_PVE_KIN_2_2026-12-05.md` r2) jointly resolves `r_gm >= 0.6` and `r_ab >= 0.6`.
4. **Targeted mechanistic completions (`H03/H05a`, `E/I ratio`, `E/I balance`):** Disentangle `dens x rho`, `SST->PV`, `N_I/N_E`, and `T2` `giX`.
5. **Multi-area FF/FB extension (`T7` / SLN–FLN):** Required for the Reconstruction Track ($N_\star$) multi-area objective; `EPH-2` remains deprioritized.
