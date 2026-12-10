# Jomission-LANSA v2.2 — Submission-Ready Checklist & Anonymous Metadata Inventory

**Date:** 2026-12-10
**Title:** *Physical Constraints on the Generation of Spectrolaminar Motifs in Cortical Circuits*
**Status:** Editorial reconstruction **COMPLETE** (`VERIFY_LANSA_V2_2_PASS`, `test_lansa_v2_2_candidate.py` PASS). Internal peer-review metadata remains **anonymous** until owner authorization.

---

## 1. Artifact & Provenance Inventory (Read-Only SHA-256)

| Artifact | Role | Observed SHA-256 |
|---|---|---|
| `paper/jomission_lansa_v2_2/main.pdf` | Submission-ready manuscript (`v2.2`, 12 pp.) | `8d51757dfeeded7e9f562163e21c9f313465dca7ca0f5e810f72340709ca0bfd` |
| `paper/jomission_lansa_v2_2/supplement.pdf` | Submission-ready supplement (`v2.2`, Notes S1–S2, Tables S1–S4) | `633b8734dfbaa4019b19fa9a31efeebf5ac4f605d9b9a9d01c7ed6352ff82606` |
| `paper/jomission_lansa_v2_2/main.tex` | Submission LaTeX source | `2f5bb015f7a80439de33b2df43f773284d30b6cb6b93d349917be3d3cf2e8d5a` |
| `paper/jomission_lansa_v2_2/supplement.tex` | Supplement LaTeX source | `0f018b8cc5c9f398ddd1f4c0d6c5eccfe0faf2decbd842218c423faed36e72f4` |
| `paper/jomission_lansa_v2_2/refs.bib` | Bibliography (`plainnat`) | `f5f8b1075198371107f79d6ac9b2003da535ebb7a0f7f7efb616a27c46eb327c` |
| `paper/jomission_lansa_v2_1/main.pdf` | Frozen `v2.1` errata baseline (untouched) | `c594c09f102b263eee99437f36fff238d5dcd9c37a851ca902b8921dff67081c` |
| `paper/jomission_lansa_v2_1/supplement.pdf` | Frozen `v2.1` supplement (untouched) | `513a8301abb321cfefce6668f6d8c0b3bc9431a26d64b3e7c69f58b94834e8d3` |
| `paper/jomission_lansa_v2/main.pdf` | Frozen `v2` baseline (untouched) | `41d535be717f2a4db975c8115b0257b6c31243fa2df3aaf9d9e970fca5c6467a` |
| `paper/jomission_lansa_v2/supplement.pdf` | Frozen `v2` supplement (untouched) | `8babc06f73afda144a296442430832bbc0b12997f75172f17a64381c380a8c93` |
| `paper/jomission_lansa/main.pdf` | Frozen legacy baseline (`b34caa5`, untouched) | `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` |

---

## 2. Anonymous Metadata Placeholders (Fill Only Upon De-Anonymization)

| Location | Current Anonymous Placeholder | Required Owner Fields |
|---|---|---|
| `paper/jomission_lansa_v2_2/main.tex:20-21` | `\author{HN, \#001, \#002, \#003, AB\\ \small [OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]}` | Full author names/order, affiliations, ORCID iDs, corresponding author email. |
| `paper/jomission_lansa_v2_2/supplement.tex:14-15` | `\author{HN, \#001, \#002, \#003, AB\\ \small [OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]}` | Identical author block matching `main.tex`. |
| `paper/jomission_lansa_v2_2/main.tex:211` | `\texttt{[OWNER\_METADATA\_PENDING: repository archive DOIs, funding, acknowledgments, and author contributions]}` | Versioned Zenodo/code archive DOIs (`jomission`, `JaxFNE`), funding, acknowledgments, CRediT roles, competing interests. |

---

## 3. BioRxiv Submission Readiness Checklist

- [x] **Scientific & editorial reconstruction:** Calibrated title, concise abstract (`244` words $\le 260$), zero internal codenames, expanded Methods & Discussion, all exact numerical receipts preserved (`VERIFY_LANSA_V2_2_PASS`).
- [x] **Frozen baselines preserved:** `v2`, `v2.1`, and legacy `b34caa5` PDFs byte-identical.
- [x] **Omission firewall preserved:** Zero empirical omission outcomes (`nwb-omission`) accessed or cited.
- [ ] **Owner de-anonymization & archive DOIs:** Populate the 3 `[OWNER_METADATA_PENDING]` blocks.
- [ ] **Final owner authorization:** Promote `dev` SHA to `main`, supersede `b34caa5`, and authorize bioRxiv submission.
