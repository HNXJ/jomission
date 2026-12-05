# LANSA Authoritative Manuscript Rubric Score (2026-12-04)

- **Commit evaluated:** `7ad4aac` (Batch 5, `paper/jomission_lansa/`)
- **Independent non-writer reviewer:** `research` subagent (`b7470266-64d5-4b4e-8ee6-1fdbd252497a`)
- **Rubric:** `paper/jomission_lansa/quality_rubric.md`
- **Authoritative manuscript rubric score:** **94.5 / 100** (`0 DEFECT`, `0` gate cap after M1 clean build PASS)
- **Checklist mean (reported separately, not manuscript quality):** **82.10 / 100** (`157` rows in `paper/jomission_lansa/CHECKLIST.md`)

## Mandatory Gates (M1–M5)

| Gate | Status | Evidence |
|---|---|---|
| M1 | **PASS** | Clean detached worktree build at `7ad4aac`: `latexmk -pdf` rc 0, 54 pages, `main.pdf` SHA-256 `f7a50d945b3ae9d655f9a0d84dd04cb2c8277e5c53aebcc5554d5b8e4df7d7e5`, 0 errors, 0 LaTeX warnings, 0 undefined references/citations, 0 overfull hboxes, 12 underfull hboxes. |
| M2 | **PASS** | Every claim stays within its sealed verdict; E0 `PASS` explicitly scoped to pipeline execution only (`sections/results.tex:47`, `sections/methods.tex:138`). |
| M3 | **PASS** | `scripts/verify_lansa_m3.py`: `342/342 PASS` (`0 DEFECT`, `0 UNKNOWN`, `paper/jomission_lansa/evidence/m3_trace_2026-12-04.tsv`); 18/18 independent spot checks PASS. |
| M4 | **PASS** | `sources_sha256.txt` 295/295 OK; `o38s_sha256.txt` 353/353 OK; `outside_d6_sha256.txt` 80/80 OK; `.mat` 8,736-byte SHA-256 verification cited in `sections/backmatter.tex:2` with unavailability disclosed. |
| M5 | **PASS** | Fresh independent non-writer review of `7ad4aac` found 0 open major findings. |

## Weighted Rubric Breakdown (C1–C8)

| Criterion | Weight | Score | Notes |
|---|---|---|---|
| C1 Numerical accuracy | 25 | 25.0 | `342/342` M3 trace + `18/18` independent spot checks |
| C2 Claim-evidence calibration | 20 | 19.0 | 4 `Herrera2026` abstract-only mentions (D3) & RWS sign sensitivity Test 4 (D1) pending owner decision, explicitly disclosed |
| C3 Statistics | 15 | 14.5 | Multiplicity disclaimers & intervals present; registered nulls Tests 2–5 pending owner authorization (D4) |
| C4 Reproducibility | 15 | 13.5 | All manifests verified; deductions for unrecorded `.mat` access terms / archive DOI (D5), historical `git_dirty` runs (D6), PNG font-fallback non-reproducibility (D7) |
| C5 Internal consistency | 10 | 9.5 | Batch 5 cross-references & counts consistent; `SOM` vs `SST` figure labels disclosed in `methods.tex:6` |
| C6 Figures | 5 | 4.0 | Print-width rendered font size check >= 6 pt open (D7) |
| C7 Methods completeness | 5 | 5.0 | EPH-1 Stage A/B and RWS sign-reversal/units methods complete |
| C8 Prose | 5 | 4.0 | `backmatter.tex` paragraph density and comprehensive stylistic pass deferred to Jarness writing campaign (D8) |
| **Total** | **100** | **94.5** | No gate cap applied (M1–M5 all PASS) |
