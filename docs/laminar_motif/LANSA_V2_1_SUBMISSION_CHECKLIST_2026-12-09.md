# Jomission-LANSA v2.1 — Owner Metadata Requirements & Submission Checklist

**Date:** 2026-12-09
**Status:** Bounded `v2.1` scientific revision **CLOSED** (`OPEN-81`); internal peer-review metadata remains **anonymous** until owner authorization.
**Scope:** Paper I (`Forward-Field Closure Falsifies Point-Neuron Spectrolaminar Motifs and Isolates Compartment-Specific Routing`). Do not reopen scientific development or submit without Hamm's explicit authorization.

---

## 1. Artifact & Provenance Inventory (Read-Only SHA-256)

| Artifact | Role | Observed SHA-256 |
|---|---|---|
| `paper/jomission_lansa_v2_1/main.pdf` | Adjudicated submission candidate (`v2.1`) | `c594c09f102b263eee99437f36fff238d5dcd9c37a851ca902b8921dff67081c` |
| `paper/jomission_lansa_v2_1/supplement.pdf` | Adjudicated supplement (`v2.1`, Notes S1–S2, Tables S1–S4) | `513a8301abb321cfefce6668f6d8c0b3bc9431a26d64b3e7c69f58b94834e8d3` |
| `paper/jomission_lansa_v2_1/main.tex` | Candidate LaTeX source | `151186f260cd62149f3ac211a726afd7119908c3eeeb85a2ab66814bd453e7f9` |
| `paper/jomission_lansa_v2_1/supplement.tex` | Supplement LaTeX source | `256948ae0fca90ecfeaf6fad92702d21c061c92c74cedda0218fa35a7b0499b3` |
| `paper/jomission_lansa_v2_1/refs.bib` | Bibliography (`plainnat`) | `f5f8b1075198371107f79d6ac9b2003da535ebb7a0f7f7efb616a27c46eb327c` |
| `paper/jomission_lansa_v2/main.pdf` | Frozen `v2` baseline (untouched) | `41d535be717f2a4db975c8115b0257b6c31243fa2df3aaf9d9e970fca5c6467a` |
| `paper/jomission_lansa_v2/supplement.pdf` | Frozen `v2` supplement (untouched) | `8babc06f73afda144a296442430832bbc0b12997f75172f17a64381c380a8c93` |
| `paper/jomission_lansa/main.pdf` | Frozen legacy baseline (`b34caa5`, untouched) | `abb150e591655215baf69b32583e7332a62866cc5933d0305bbcc488a841d8f4` |

---

## 2. Exact Owner Metadata Placeholders (To Fill Only Upon De-Anonymization)

Keep these placeholders **anonymous** during internal peer review. Populate them only when Hamm authorizes bioRxiv de-anonymization and submission:

| Location | Current Anonymous Placeholder | Required Owner Fields |
|---|---|---|
| `paper/jomission_lansa_v2_1/main.tex:20-21` | `\author{HN, \#001, \#002, \#003, AB\\ \small [OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]}` | Full author names/order, institutional affiliations, ORCID iDs, corresponding author designation and email. |
| `paper/jomission_lansa_v2_1/supplement.tex:14-15` | `\author{HN, \#001, \#002, \#003, AB\\ \small [OWNER\_METADATA\_PENDING: affiliations, ORCIDs, and corresponding author]}` | Identical author block, affiliations, ORCIDs, and corresponding author matching `main.tex`. |
| `paper/jomission_lansa_v2_1/main.tex:210` | `\texttt{[OWNER\_METADATA\_PENDING: repository archive DOIs, funding, acknowledgments, and author contributions]}` | Versioned Zenodo/code archive DOIs (`jomission` and `JaxFNE` release tags), dataset/NWB access note, funding/grant numbers, acknowledgments, CRediT author contributions, and competing interests statement. |

*(Optional date update at submission: `main.tex:22` and `supplement.tex:16` currently read `Final pre-submission manuscript (v2), 2026-12-09` and `Final pre-submission supplement (v2), 2026-12-09`.)*

---

## 3. BioRxiv Submission Readiness Checklist

- [x] **Scientific revision closure (`F1–F9`):** All 9 referee findings adjudicated with zero re-simulations (`results/anatomy/lansa_v2_referee_adjudication.json`), verified by `scripts/verify_lansa_v2_1.py` (`VERIFY_LANSA_V2_1_PASS`) and fresh critic `9dbf3fd2` (`VERDICT: ACCEPT`).
- [x] **Frozen baseline preservation:** `paper/jomission_lansa_v2/{main,supplement}.pdf` and `paper/jomission_lansa/main.pdf` match sealed SHA-256s (`VERIFY_LANSA_V2_M3_PASS`).
- [x] **Bibliography & cross-references:** Every `\cite` key in `main.tex` resolves in `refs.bib`; `pdflatex`/`bibtex` compile cleanly with no undefined references.
- [x] **Omission firewall compliance:** Zero empirical omission outcomes (`nwb-omission`) accessed, used, or reported in `v2.1`.
- [ ] **Owner de-anonymization:** Replace the 3 `[OWNER_METADATA_PENDING]` blocks in `main.tex` and `supplement.tex` with approved author, affiliation, ORCID, funding, CRediT, and competing-interest metadata.
- [ ] **Archive & DOI minting:** Tag/archive the exact release commit of `jomission` and `JaxFNE` (Zenodo/OSF) and insert the resulting DOIs into `main.tex:210`.
- [ ] **Final owner read-through & `main` promotion:** Hamm's explicit review of the de-anonymized PDFs, authorization to promote `dev` SHA to `main` and supersede `b34caa5` (`OPEN-81`), and explicit bioRxiv upload authorization.
