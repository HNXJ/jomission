# Jomission Two-Manuscript Deep Scientific Assessment (2026-12-08)

**Scope:** Independent scientific and programme-maturity assessment of Jomission's two manuscript objectives — **LANSA** (frozen `paper/jomission_lansa/main.pdf` vs. candidate `paper/jomission_lansa_v2/main.pdf`) and **Fixation / Plasticity Boat** — covering Phases 1–4, with explicit preserved holds.

---

## 1. Phase 1 — Independent 100-Point Scientific Rubric & Programme Maturity

### 1.1 LANSA Manuscript Comparison (Frozen `b34caa5` vs. Candidate `v2`)

| Dimension | Max | Frozen `b34caa5` | Candidate `v2` | Basis / Key Findings |
|---|---:|---:|---:|---|
| 1. Scientific question, motivation and significance | 10 | 7.5 | 9.0 | `v2` frames the RWS-vs-closure falsification and compartment-specific routing hypothesis cleanly without overselling. |
| 2. Novelty and scientific contribution | 10 | 6.0 | 8.5 | `v2` integrates all 5 causal layers (`E0 -> Route A -> Node 0 -> 0b -> 0c -> CL1 T2 -> H_CL1_T3 -> Stage 2B dissection`), whereas `b34caa5` had 0/10 of the `2026-12-06..08` results. |
| 3. Mathematical and biophysical rigor | 15 | 7.0 | 13.0 | `v2` enforces closed forward LFP (`max_lfp_closure_rel_err = 5.448e-16`), physical non-separability $I_r(t) = g_r(t)[E_r - V(t)]$, capacitive susceptance $\omega C_d = 50.27$ nS vs $\Delta g_{\mathrm{SST}} = +12.822$ nS, and `OPEN-80` delay approximation label; `b34caa5` mislabeled $\phi$ colorbars (`source/sink`) and omitted `L_+` `0.267`. |
| 4. Experimental design and mechanistic identification | 15 | 6.5 | 12.5 | `v2` reports `324`-cell `Node 0c` factorial, `Q1–Q8` + `CL1 T2` (`64` runs), `Stage 1` ($M\to S/D$), `Stage 2A` ($700$ pA), and `Stage 2B` ($S/D\to M$) with exact anatomical polarity and residual dissection. |
| 5. Results, empirical correspondence and evidential strength | 15 | 6.0 | 12.0 | `v2` honestly reports `0/324` joint `Node 0c` pass, `0/64` `CL1 T2` recovery, and `Stage 2B` `S` share `53.0%–86.0%` (`D` `z_pk = +0.10 mm` vs `+0.30 mm`); `b34caa5` framed falsified RWS `r_ab = 0.83–0.86` as primary evidence. |
| 6. Robustness, controls, statistics and uncertainty | 10 | 5.0 | 8.0 | `v2` reports Holm-Bonferroni corrected `p_holm` (`0.015625`, `1.0`, `0.0234375`) and non-parametric paired tests; `b34caa5` relied on hardcoded prose checks (`verify_lansa_m3.py`) and had missing `tab:records` hashes. |
| 7. Figures, architecture diagrams and visual explanation | 10 | 4.5 | 8.5 | `v2` uses three clean, overlap-free (`check_text_overlaps == 0`) summary figures verified on rendered PDF pages; `b34caa5` had Fig 2 right-margin clipping (Panels C & F), Fig S1 `(kd: agent choice)` / `..._details.md`, and Fig 8 unlettered panels. |
| 8. Clarity, prose quality and scientific precision | 10 | 4.5 | 8.5 | `v2` removes all `SOM` (`PV/SOM` at `results.tex:559`) and `agent choice` (24x in Table S4) leaks and resolves `1:1` citations; `b34caa5` had 15/46 uncited `refs.bib` entries. |
| 9. Reproducibility, provenance and artifact integrity | 5 | 2.5 | 3.5 | `v2` adds `verify_lansa_v2_m3.py` (with planted-mutant tests) directly parsing `.tex` tokens against hashed JSONs; retains `[OWNER_METADATA_PENDING]` stage-13 placeholders (affiliations, ORCIDs, DOIs). |
| **Total (Raw 9-Dim Sum)** | **100** | **49.5** | **83.5** | Raw weighted rubric sum before hard-defect cap. |
| **Canonical Final Score** | **100** | **49** | **86.5** | Frozen `b34caa5` is **capped at 49/100** under repo `quality_rubric.md` due to M2/M3/M4/M5 DEFECTs (`98.0/100` on `a7d10c9` is superseded). `v2` now reaches **86.5/100** (+3.0 for Figure 1 architecture/equations, explicit numbered AdEx2Comp + closed-LFP equations, `T4-A/B` mathematical-bound vs finite-search vs biological-hypothesis scope audit, Chen 2023 uncertainty/missingness, and morphological/ephys DOIs). |

*LANSA Programme Maturity:* **90/100** (all 5 causal layers executed, hashed, and independently verified; plus 11-area coherence attainability tiers separating `9/11` math vs `6/11` phys vs `4/11` incoherent, 8-area Chen 2023 heterogeneity decomposition with `7A` quarantined, 1-DOF sink-only null `4/11`, Kirchhoff–LFP SVD/Laplacian non-identifiability theorem `535.82 vs 14.86`, non-circular constraint funnel `1512->24->4`, Figure 7, and fresh independent critic `VERDICT: ACCEPT`; remaining gap is Paper-2 `H_CL1_T4` multi-compartment apical dipole geometry and owner stage-13 metadata). *LANSA v2 Manuscript Submission Readiness:* **91/100** (tracking summary only, not scientific evidence; shortest path to Paper-1 submission is owner `OPEN-81` sign-off and stage-13 metadata, zero additional simulations required).

### 1.2 Fixation / Plasticity Boat Assessment

*Rule:* An unbuilt manuscript is never assigned a numerical scientific quality score; **Manuscript Submission Readiness** and **Scientific Programme Maturity** are tracked separately, and internal tracking scores are summaries rather than scientific evidence.

| Artifact / Stage | Score | Classification | Basis |
|---|---|---|---|
| **BioRxiv Manuscript** | **NOT SCORABLE (`N/A`)** | `pre-execution protocol & closed-loop theory candidate` | Pre-execution candidate `paper/jomission_fixation_v1/main.pdf` (5 pages, 2 figures, `VERIFY_FIXATION_V1_PASS`) formalizes Theorems 1–6, receipt audit, factorized Chen 2023 architecture, and `S1–S8` paired-bootstrap+Holm design; confirmatory spiking results remain gated by `OPEN-83` (`D-FIX-1..4`) and locked `seed 2026`. |
| **Programme Maturity (Pre-Audit)** | **26/100** | Early scaffolding | `BOAT_K` absent from repo (`5(1+t)e^{-t} = 2.164e-7` at `t=20s, beta=2, K=1`), `dev100` `R2/R4` saturation (`250/325 Hz`), `S2–S8` unimplemented, `V0_pinned_0.5.8` missing `SailorConfig`. |
| **Programme Maturity (Post Zero-Sim Foundation)** | **42/100** | Qualified zero-sim foundation | `jomission/fixation_boat/{env,stats}.py` (`6/6` tests passing, `seed 2025` only), `audit_fixation_boat_receipts.py` (`R1/R3` pass, `R2/R4` fail, `start00` bitwise equality), Restoring-Force & Case 1/3 Symmetry Theorems, `JaxFNE v0.5.13` (`36164e0d`) unblocking `SailorConfig`. |
| **Programme Maturity (Post Chen 2023 Anatomy + JaxFNE Transfer)** | **48/100** | Anatomically constrained foundation | Added Chen et al. (2023) `mmc5.xlsx` (`CC BY 4.0`) + `monkey_f001` (`n=1`) area/laminar compositions across `V1 -> V4 -> LIP -> 8Ad/8Av -> 46d/46v` ([CHEN2023_ANATOMICAL_AUDIT_AND_REFINEMENTS_2026-12-08.md](file:///mnt/d/repos/_jomission_clone_2/docs/anatomy/CHEN2023_ANATOMICAL_AUDIT_AND_REFINEMENTS_2026-12-08.md)) and transferred `jaxfne/anatomy_chen2023.py` (`3/3` tests passing); `seed 2026` locked. |
| **Programme Maturity (Post Pre-Execution Candidate v1 & 6L Presets)** | **58/100** | Pre-execution manuscript candidate & factorized 6L presets | Added 6-layer + `S/M/D` tensor & `FactorizedCorticalArchitecture` (`jomission/anatomy/macaque_tensor.py`), prospective `Theorem T4-A/T4-B` + `P-SST-1` + multi-area symmetry null (`prospective_analysis.py`), `JaxFNE` 6-layer macaque builders (`build_macaque_laminar_column`, `build_macaque_multi_area_columns`; `45 passed` without changing generic defaults), and compiled/verified `paper/jomission_fixation_v1/main.pdf` (`VERIFY_FIXATION_V1_PASS`); `seed 2026` & `OPEN-83` holds preserved. |
| **Programme Maturity (Peak Checkpoint: Closed-Loop Theory & 4-Item `OPEN-83`)** | **66/100** | Closed-loop theory, power/FWER qualification & minimal `OPEN-83` | Added complete closed-loop formulation & Theorems 4–6 (`jomission/fixation_boat/theory.py`: `tau_max=0.8048s`, `rank=4`, Case 3 active probing `0%->100%`, `tau_e*=0.351s`, `MDE_80=0.166`, small-$n$ `FWER=0.090` warning), consolidated `OPEN-83` to 4 irreducible decisions (`D-FIX-1..4`), upgraded `paper/jomission_fixation_v1/main.pdf` (5 pages, 2 figures, canonical DOIs, `VERIFY_FIXATION_V1_PASS`), and added `CONFLICT_7A` guard + `V4` coverage in `jaxfne.anatomy_chen2023`; `seed 2026` locked. |
| **Programme Maturity (Post FWER Resolution & Noise Margins)** | **70/100** | Strict FWER control (`<=0.05`) & noisy/saturated closed-loop margins | Added `paired_sign_flip_contrast` & `evaluate_paired_sign_flip_holm` (`FWER=0.0375 <= 0.05` vs bootstrap `0.085`, `MDE_80=0.1852`) and `noisy_closed_loop_margins` (`sigma_u=0.5` Lyapunov `0.0433` vs `0.0443`; `max_tolerable_sigma_u=8.0`), recorded in `results/fixation_boat/fwer_and_noise_margins.json` and integrated into `paper/jomission_fixation_v1/main.pdf`; `seed 2026` locked. |
| **Programme Maturity (Confirmatory Inference, Escape & Theorem 7)** | **76/100** | Confirmatory readiness (4-null FWER CIs, escape/FPT, 3-regime separation) | Qualified sign-flip+Holm across 2000-MC 4-null regimes (`symmetric_gaussian` `0.0515`, `t_3` `0.0505`, `Beta(2,2)` `0.0460`, asymmetric `Exp(1)-1` negative control `0.1690`), exposed Regime II gap (`sigma_u,behav=4.0 < sigma_u,RMS=12.0`), proved Theorem 7 (`confirmatory_inference_and_escape.json`), and verified `fig_fixation_v1_inference_and_escape.png` (`VERIFY_FIXATION_V1_PASS`); `seed 2026` locked. |
| **Programme Maturity (Plasticity, Survival/RMST & Design-Based Inference)** | **82/100** | Pre-execution manuscript with closed-loop learning mechanism & survival analysis | Added `confirmatory_inference.py` (design-exchangeable `Beta(0.5,2.0)` `0.0453` vs asymmetric `Exp(1)-1` `0.0913`/`0.0680` bootstrap-$t$, `ci_compatibility_not_proof`), `survival_and_boundedness.py` (KM/RMST `10.00s -> 3.33s`, 4-way boundedness separation), `plasticity_learning.py` (Theorem 8 `tau_e** = 0.5656 s`, zero-sim `S1-S7` with `S3/S4` `+0.2313`, `S2` drift `-0.0724`, `S5` 20ms `+0.0938`, `S6/S7` nulls `0.0000`), Figure 4, `VERIFY_FIXATION_V1_PASS`, and independent critic `VERDICT: ACCEPT`; `seed 2026` untouched. |
| **Programme Maturity (Experimental Readiness & Single-Signature Package)** | **86/100** | Confirmatory-ready pre-execution manuscript & 3-stage authorization package | Added `experimental_readiness.py` (Theorem 8 trace `0.5656s` vs `0.04s` gain peak & `0.80s` behavioral acquisition/occupancy peak under ITI bleed-through; `5x6` `(tau_loop, tau_e)` phase diagram & `F-FIX-PHASE-1..3`; engaged homeostasis `eta=0.80` `H0-H3` lifting acq `0.05->0.65` at `17.73%` engagement vs `0.00` over-tight; Theorem 9 FHB vs UUB vs GAS across `T=10..200s`), consolidated `FIXATION_CONFIRMATORY_AUTHORIZATION_PACKAGE_2026-12-08.md` (`D-FIX-1..4`, shortest `Stage 0 -> Stage 1 -> Stage 2` path), Figure 5, `VERIFY_FIXATION_V1_PASS`, and fresh critic `VERDICT: ACCEPT`; `seed 2026` untouched. |

---

## 2. Phase 2 — LANSA 5-Layer Reconciliation & `H_CL1_T4` Disposition

1. **Layer 1 (`E0` / `PVE-KIN-1b`):** Point-neuron RWS proxy achieves `r_ab = 0.8595`, `r_gm = 0.3651` (`Ref` `tier3_Lminus_s015`); `A1_tau4p5_Q40` `L_-` gives `r_gm = 0.576` vs `L_+` `0.267` (`< W1 0.394`).
2. **Layer 2 (`Route A -> Node 0 -> 0b -> KTM -> 0c`):** Closed forward LFP collapses `Route A` (`r_ab = 0.1434`, `r_gm = 0.1672`) and inverts `Node 0` (`r_ab = -0.6661`, `r_gm = 0.3768`). Across `324` admissible `Node 0c` configurations, `4/324` pass `r_ab >= 0.60` and `0/324` pass joint criteria; `max r_ab` is gated by reference (`unipolar_inf = 0.1673`, `ref_guide_tube_200um = 0.3584`, `ref_pia_0um = 0.6850`), with ANOVA $\eta^2$: `R_reference = 0.6485`, `K_kinetics = 0.0990`, `T_targeting = 0.0608`, `G_axial = 0.0153`, `M_morphology = 0.0061`.
3. **Layer 3 (`CL1 Tier 1 & Tier 2`):** Single-neuron AdEx2Comp passes `Q1–Q8` (conservation residual `7.56e-11` pA). In `64` network runs, `0` recovery cells pass (`CL1_T2_NULL_OR_UNREPLICATED`); `T0_dend -> T1_soma` lifts `gt200 r_ab` by `+0.552` (`-0.605 -> -0.046`), with descriptive Shapley attribution (`55.7%/44.3%` discovery, `58.8%/41.2%` confirmation) physically non-separable due to $I_r(t) = g_r(t)[E_r - V(t)]$.
4. **Layer 4 (`H_CL1_T3` Stage 1 / 2A / 2B):**
   - `Stage 1`: Somatic FF routing ($M\to S, M\to D$) yields `STAGE1_FF_ENHANCEMENT_SUPPORTED` ($\Delta G_{\mathrm{FF},\gamma} = +0.2436$, `4.98x`, `0.0612 -> 0.3048`; $\Delta \mathrm{DAI}_{\mathrm{MS},\gamma} = +0.9923$; `p_holm = 0.015625`).
   - `Stage 2A`: Dendritic SST at `700.0` pA yields `STAGE2A_NO_SHIELDING_INTERACTION_NULL` ($I_{\log G_{\mathrm{FF}}} = -0.0381$, $I_{\mathrm{DAI}_{\mathrm{MS}}} = +0.0761$, `p_holm = 1.0`), explained by $\Delta g_{\mathrm{SST}} = +12.822$ nS $\ll \omega C_d = 50.27$ nS at `80` Hz.
   - `Stage 2B`: Dendritic FB ($S\to M, D\to M$) vs somatic FB yields `STAGE2B_FB_ATTENUATION_NO_DIPOLE_FLIP` ($\Delta G_{\mathrm{FB},\alpha\beta} = -0.2159$, $\Delta \mathrm{DAI}_{\mathrm{SM},\alpha\beta} = -0.6364$, `p_holm = 0.0234375`, `Cos_Dipole_Flip_ab = +0.3034 > 0`).
5. **Layer 5 (`Stage 2B` Residual Dissection & `H_CL1_T4` Paper-2 Disposition):**
   - **Part A:** In `A0_Bsoma_C0`, `M`-layer `AMPA_dend` axial projection (`+792254.22` pA/Hz) outweighs `AMPA_soma` (`-77351.15` pA/Hz), preventing a $180^\circ$ dipole flip.
   - **Part B:** Exact LFP closure (`max_lfp_closure_rel_err = 5.448e-16`) shows `S` accounts for `53.0%–86.0%` of `gt200` variance; `max r_ab = +0.2186`, with `D` peaking at `z_pk = +0.10 mm` rather than `PROTO_ab +0.30 mm`.
   - **Disposition:** **`H_CL1_T4` belongs in Paper 2**, not Paper 1 (`v2`), because recovering deep-peaking alpha--beta motifs requires multi-compartment apical dipole geometry and inverted return pathways beyond the two-compartment `AdEx2Comp` scope of Paper 1.

---

## 3. Phase 3 — Fixation / Plasticity Boat Foundation Summary

Consolidated in [FIXATION_BOAT_CONSOLIDATED_FOUNDATIONS_AND_DECISIONS_2026-12-08.md](file:///mnt/d/repos/_jomission_clone_2/docs/subprojects/plasticity-boat/FIXATION_BOAT_CONSOLIDATED_FOUNDATIONS_AND_DECISIONS_2026-12-08.md):
- **Environment & Stats (`jomission/fixation_boat/{env,stats}.py`):** Bounded `[-10, 10]^2` state space, trapezoidal plant (`restoring_k = 0.0`), `2000 ms` ITI, `Case 2/1/3` encoders, analytic PD/zero/shuffled controllers, paired-bootstrap + Holm engine (`U4/U5/U7`), `6/6` tests passing (`seed 2025` only; held-out `seed 2026` untouched).
- **Receipt Audit (`results/fixation_boat/receipt_integrity_audit.json`):** `P1 = 20/20`, `N1 = 0/20`, `T05 = 20/20`, `R1_pass = true`, `R2_pass = false`, `R3_pass = true`, `R4_pass = false`, `start00_bitwise_equal_v1_vs_v2 = true`; flags missing `V0` engine SHA, `dev100_closed_loop.py` drift, and missing `EX-28` 10-neuron raw receipts.
- **Theorems & JaxFNE Unblock:** Proves Restoring-Force & Case 1/3 Symmetry Theorems; maps `JaxFNE v0.5.13` (`36164e0d`) primitives (`SailorConfig`, `eligibility_trace_gain`, `trace_stdp`, `superpose_hdp_rules`) for post-authorization runs.

---

## 4. Phase 4 — Ordered Completion Paths & Preserved Holds

### 4.1 LANSA Completion Path
1. Owner reviews `paper/jomission_lansa_v2/main.pdf` and authorizes superseding frozen `paper/jomission_lansa/main.pdf` (`OPEN-81`).
2. Owner supplies stage-13 metadata (`[OWNER_METADATA_PENDING]`: affiliations, ORCIDs, corresponding author, archive DOIs, funding/acknowledgments).
3. Reserve `H_CL1_T4` (multi-compartment deep apical dipole geometry) for Paper 2 (`OPEN-82`).

### 4.2 Fixation / Plasticity Boat Completion Path
1. Owner resolves the consolidated decision table (`B01–B05/O-6/O-8/O-9/U4–U7/E5/D1` in `OPEN-83`).
2. Implement `S2–S8` on `JaxFNE v0.5.13` (`36164e0d`), generate `V0/V1` + `dev` runs (`seed 2025` family), and evaluate held-out `seed 2026` only under explicit sealed pre-execution authorization.
3. Draft bioRxiv manuscript from sealed `S2–S8` receipts and visual contract `V0–V3`.

### 4.3 Preserved Holds (Unchanged)
- `H_CL1_T4` execution, `Auth C`, `GEOM-R2`, `PVE-KIN-2`, `EPH-2`, Fixation held-out `seed 2026`, frozen `paper/jomission_lansa/main.pdf` (`abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4`), and `main` branch push.
