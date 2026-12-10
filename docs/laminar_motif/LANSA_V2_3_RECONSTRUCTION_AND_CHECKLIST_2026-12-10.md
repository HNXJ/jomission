# LANSA `v2.3` Cortical-Neuroscience Reconstruction & Submission Checklist (2026-12-10)

## 1. Editorial & Scientific Positioning
`paper/jomission_lansa_v2_3/` reconstructs LANSA around the cortical-neurophysiology narrative, disciplinary vocabulary, and visual grammar of **Bastos et al. (2020, *PNAS*)** and **Herrera et al. (2026, *bioRxiv*)**, while preserving `paper/jomission_lansa_v2_2/` (and `v2_1`, `v2`, `jomission_lansa`) 100% frozen and untouched.

- **Epistemic order:** Phenomenon (experimental macaque SL map) $\to$ cortical microcircuit & macaque anatomy (`Fig. 1`) $\to$ laminar spiking raster, LFP traces & cell-type Welch spectra (`Fig. 2`) $\to$ synaptic proxy vs. conservation-closed extracellular LFP (`Fig. 3`) $\to$ dendrosomatic coupling & compartment-specific perturbations (`Fig. 4`) $\to$ apical dipole geometry & cross-area macaque heterogeneity (`Fig. 5`) $\to$ current-source non-identifiability, LFP--CSD noise bounds & integrative framework (`Fig. 6`) $\to$ thematic Discussion.
- **Methodological distinction preserved:** Explicitly states that unlike Herrera et al. (2026), where oscillations emerge spontaneously from firing-rate/tuning backpropagation without oscillatory objectives, our models are constructed to isolate biophysical LFP mechanisms under targeted circuit and parameter perturbations.

## 2. Anonymous `[OWNER_METADATA_PENDING]` Inventory (`v2.3`)
| File & Line | Placeholder | Required Owner Input |
|---|---|---|
| `paper/jomission_lansa_v2_3/main.tex:24-25` | `HN, \#001, \#002, \#003, AB` / `[OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]` | Full author list, affiliations, ORCIDs, and corresponding author email. |
| `paper/jomission_lansa_v2_3/main.tex:218` | `\texttt{[OWNER\_METADATA\_PENDING: repository archive DOIs, funding, acknowledgments, and author contributions]}` | Versioned Zenodo/code archive DOIs (`jomission`, `JaxFNE`), funding, acknowledgments, CRediT roles, competing interests. |
| `paper/jomission_lansa_v2_3/supplement.tex:14-15` | `HN, \#001, \#002, \#003, AB` / `[OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]` | Matching author list and affiliations. |

## 3. Verification & Frozen Baseline Receipts
- `scripts/verify_lansa_v2_3.py`: checks all 6 figures (`paper/jomission_lansa_v2_3/figures/fig1..fig6*.png`), `Bastos2020` & `Herrera2026` citations, zero internal codenames, zero path leaks, sealed numbers, and frozen PDF SHA-256s (`v2`, `v2.1`, `v2.2`).
- `tests/test_lansa_v2_3_candidate.py`: regression test asserting `VERIFY_LANSA_V2_3_PASS`.
