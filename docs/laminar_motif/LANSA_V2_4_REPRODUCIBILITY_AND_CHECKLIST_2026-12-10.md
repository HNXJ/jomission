# LANSA `v2.4` Reproducibility Archive & Submission Checklist (2026-12-10)

## 1. Major Reconstruction Summary (`v2.3` $\to$ `v2.4`)
- **Title & Abstract:** *Biophysical Origins of the Spectrolaminar Motif in Cortical Local Field Potentials*; discovery-led abstract (~210 words) without diagnostic inventory.
- **Discovery-led Results:** Reorganized around 5 biological headings (`Laminar differentiation` $\to$ `Spiking vs extracellular potentials` $\to$ `Somatic/dendritic perturbations` $\to$ `Pyramidal current-source geometry` $\to$ `Constraints on LFP interpretation`) + standalone Discussion (`Fig. 7`).
- **Seven Biological Figures:** Cellular pyramidal/PV/SST drawings (`Fig. 1`), 3-seed Welch spectra with mean $\pm$ SEM + explicit `300/layer` subset & $\mathrm{CV}_{\mathrm{ISI}}$ (`Fig. 2`), measurement-model schematic + consistent 324-config dendritic ANOVA $\eta^2_R = 0.6766$ (`Fig. 3`), simulation-vs-hypothesis separation (`Fig. 4`), physical apical-return source diagram + Chen 2023 inset (`Fig. 5`), inverse-problem LFP–CSD bounds (`Fig. 6`), and standalone Bastos-style integrative model (`Fig. 7`).
- **All 8 Scientific Claim Corrections Applied:**
  1. `0.6766` / `0.6485` explicitly scoped as variance in the **$r_{\alpha\beta}$ profile-correlation metric**, not physiological alpha/beta power.
  2. Kirchhoff current conservation framed around transmembrane return currents shaping extracellular potentials.
  3. Synaptic-proxy breakdown scoped to the tested conservation-closed forward models.
  4. Observed dendritic SST null ($p_{\mathrm{Holm}} = 1.0$) explicitly separated from the passive-admittance hypothesis.
  5. KKT non-negative bound scoped to linearly reweighting **fixed laminar LFP templates** (does not exclude nonlinear endogenous dynamics from altered cell ratios).
  6. Extended apical-return necessity scoped to the tested conservation-closed dipole model family.
  7. Removed `"CSD disambiguation"`; stated that $1$D CSD improves estimator contrast under correlated noise ($\ell_c > 0.2005$~mm) without resolving the exact LFP nullspace or exceeding the Data Processing Inequality.
  8. Supplement Note S1 explicitly states consistent per-channel RMS normalization vs. $\sqrt{19/21} \approx 0.9512$ noise-only scaling.
- **Expanded Methods & Purely Scientific Supplement:** Self-contained 3-page Methods (`main.tex`); repository provenance table removed from `supplement.tex` to this archive document.

## 2. Anonymous `[OWNER_METADATA_PENDING]` Inventory (`v2.4`)
| File & Line | Placeholder | Required Owner Input |
|---|---|---|
| `paper/jomission_lansa_v2_4/main.tex:24-25` | `HN, \#001, \#002, \#003, AB` / `[OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]` | Full author list, affiliations, ORCIDs, and corresponding author email. |
| `paper/jomission_lansa_v2_4/main.tex:217` | `\texttt{[OWNER\_METADATA\_PENDING: repository archive DOIs, funding, acknowledgments, and author contributions]}` | Versioned Zenodo/code archive DOIs (`jomission`, `JaxFNE`), funding, acknowledgments, CRediT roles, competing interests. |
| `paper/jomission_lansa_v2_4/supplement.tex:13-14` | `HN, \#001, \#002, \#003, AB` / `[OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]` | Matching author list and affiliations. |

## 3. Sealed Artifact Provenance (Moved from Scientific Supplement)
| Artifact Path | Blob Prefix | Sealed In |
|---|---|---|
| `results/anatomy/chen2023_summary.json` | `51e188a9` | `1bd74ca` |
| `results/anatomy/lansa_heterogeneity_and_coherence.json` | `edd0e6d38cd0` | `ef500c8` |
| `results/anatomy/lansa_hierarchy_and_t4_bounds.json` | `01ae4a7e3116` | `0ad77e6` |
| `results/anatomy/lansa_noise_and_identifiability.json` | `731f074ff289` | `a43b30f` |
| `results/anatomy/lansa_v2_referee_adjudication.json` | `—` | `v2.1` |
| `results/lansa_nulls/cl1_tier2_2comp/summary.json` | `9acc0dc72e9d` | `5b2a320` |
| `results/lansa_nulls/cl1_tier3_stage1/stage1_summary.json` | `cd5293355656` | `eb315e6` |
| `results/lansa_nulls/cl1_tier3_stage2a/stage2a_summary.json` | `9494cd0e5710` | `1327309` |
| `results/lansa_nulls/cl1_tier3_stage2b/stage2b_summary.json` | `d6cbfa84aecb` | `c7573b2` |
| `results/lansa_nulls/cl1_tier3_stage2b_residuals/stage2b_residuals_summary.json` | `0a8e1df3c9a3` | `f4da6fb` |
| `results/lansa_nulls/forward_lfp_route_a/summary.json` | `8803ad694750` | `90d971f` |
| `results/lansa_nulls/node0_replay/summary.json` | `c6cb05cba997` | `41fbefa` |
| `results/lansa_nulls/node0c_factorial/summary.json` | `07ff4779e2e3` | `ed67126` |
| `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.npz` | `—` | `OPEN-73` |
