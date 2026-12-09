# LANSA v2 (`OPEN-81`) Owner Review & Publication Qualification Package (2026-12-09)

**Status:** `FROZEN_FOR_OWNER_ASSESSMENT_AND_OCMA_PEER_REVIEW` · **Zero additional simulations required.** · **Peer-Review Dossier:** `docs/laminar_motif/LANSA_V2_OCMA_PEER_REVIEW_DOSSIER_2026-12-09.md` (`86c9cf5c` `83/100 MINOR_REVISION`, `efb88b63` `83/100 MAJOR_REVISION`).

---

## 1. Candidate vs. Frozen Artifact Provenance

| Artifact | Path | Status | Verification / SHA-256 |
|---|---|---|---|
| **Frozen Paper 1 (legacy)** | `paper/jomission_lansa/main.pdf` | Preserved untouched | `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` |
| **Candidate Paper 1 (`v2`, 13 pp.)** | `paper/jomission_lansa_v2/main.pdf` | Compiled & verified (`VERIFY_LANSA_V2_M3_PASS`) | `41d535be717f2a4db975c8115b0257b6c31243fa2df3aaf9d9e970fca5c6467a` |
| **Candidate Supplement (`v2`, 3 pp.)** | `paper/jomission_lansa_v2/supplement.pdf` | Compiled & verified (`build_lansa_v2_supplement.py`) | `8babc06f73afda144a296442430832bbc0b12997f75172f17a64381c380a8c93` |
| **Paper 2 (`H_CL1_T4`)** | `minimal_H_CL1_T4_spec` (`F-T4-1..3`) | Execution **HELD** (`OPEN-82`) | Analytical bounds & `C0–C4` funnel sealed |

---

## 2. Publication Qualification Summary (New & Verified)

1. **Exact Non-Identifiability vs. Ill-Conditioning (`results/anatomy/lansa_noise_and_identifiability.json`):**
   - `A_LFP_matched` (`21 x 20`): full column rank `20`, `nullspace_dim = 0`, `kappa = 535.82` (**numerical ill-conditioning**).
   - `A_LFP_underdetermined` (`21 x 40` sub-grid): exact algebraic non-identifiability (`nullspace_dim = 19`, silent unit current `||I||_2 = 1.0`, `|1^T I| = 5.00e-16`, `||K_LFP I||_2 = 1.54e-15`).
   - `A_CSD_interior` (`19 x 20`): exact `1`-D boundary-linear nullspace (`||A_CSD v_null||_2 = 1.02e-13`) alongside well-conditioned `19`-D range (`kappa = 14.86`).
2. **Propagated LFP Noise Covariance (`Sigma_Phi -> Sigma_CSD = D_2 Sigma_Phi D_2^T`):**
   - Optimal whitened SNR satisfies the **Data Processing Inequality** (`SNR_CSD,w / SNR_LFP,w <= 1.0`) at all correlation lengths (`0.9316..0.99996`).
   - Standard unwhitened CSD/LFP SNR ratio crosses `1.0` at `ell_c* = 0.2005 mm`: naive CSD loses under white contact noise (`0.4042x` at `0.0 mm`) and wins under spatially correlated LFP noise (`1.4037x` at `0.40 mm`, `1.9816x` at `0.80 mm`).
3. **Epistemic Constraint Taxonomy:** Separates independent measured/physical constraints (`Kirchhoff`, `PROTO + 11 areas`, `Chen 2023 mmc5`, `Amatrudo 2012 / Gilman 2017`) from non-binding grid constraints (`C2` unimodal CSD, `C3` L5/L6 bounds) and working assumptions (`|xi| <= 0.40`, `gamma_S/D = 0.20`, `r0 = 0.10 mm`, `sigma = 0.30 S/m`, `OPEN-80` uniform delay).

---

## 3. `[OWNER_METADATA_PENDING]` Items Required for Final Submission

1. Author full names, affiliations, ORCIDs, and corresponding-author email (`paper/jomission_lansa_v2/main.tex:19-20`, `paper/jomission_lansa_v2/supplement.tex:14-15`).
2. Repository/Zenodo archive DOIs, funding acknowledgments, and author-contribution statements (`paper/jomission_lansa_v2/main.tex:209`).
3. **Owner `OPEN-81` Decision:** Approve superseding frozen `paper/jomission_lansa/main.pdf` (`b34caa5`) with `paper/jomission_lansa_v2/main.pdf` + `paper/jomission_lansa_v2/supplement.pdf` for submission.
