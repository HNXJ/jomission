# LANSA Authoritative Manuscript Rubric Score (2026-12-04, Batch 6)

- **Commit evaluated:** `60b5c43` (Batch 6, `paper/jomission_lansa/`)
- **Independent non-writer reviewer:** `research` subagent (`6b4914d6-5f68-4064-b654-46ff7899f7e5`)
- **Rubric:** `paper/jomission_lansa/quality_rubric.md`
- **Authoritative manuscript rubric score:** **97.5 / 100** (`0 DEFECT`, `0` gate cap after M1 clean build PASS; `+3.0` vs Batch 5 `94.5 / 100`)
- **Checklist mean (reported separately, not manuscript quality):** **84.86 / 100** (`13323 / 157` rows in `paper/jomission_lansa/CHECKLIST.md`; `S 7`, `E 52`, `none 98`)

## Mandatory Gates (M1–M5)

| Gate | Status | Evidence |
|---|---|---|
| M1 | **PASS** | Clean detached worktree build at `60b5c43`: `latexmk -pdf` rc 0, 55 pages, `main.pdf` SHA-256 `ff6e139082b415546d7dd2de53fe22795add59d5039912dc1ee9e01e00fc8b81`, 0 errors, 0 LaTeX warnings, 0 undefined references/citations, 0 overfull hboxes, 12 underfull hboxes. |
| M2 | **PASS** | Batch 6 sensitivity checks (`S11`–`S15`) framed as retrospective/additive; sealed verdicts unchanged; E0 `PASS` remains scoped to pipeline execution. |
| M3 | **PASS** | `scripts/verify_lansa_m3.py`: `355/355 PASS` (`0 DEFECT`, `0 UNKNOWN`, `paper/jomission_lansa/evidence/m3_trace_2026-12-04.tsv`); `26/26` independent spot checks PASS. |
| M4 | **PASS** | `sources_sha256.txt` 295/295 OK; `o38s_sha256.txt` 353/353 OK; `outside_d6_sha256.txt` 102/102 OK; `Herrera2026` and `.mat` unavailability disclosed; `755` Class A Zenodo staging verified (`0` Class B). |
| M5 | **PASS** | Fresh independent non-writer review of `60b5c43` found 0 open major findings. |

## Weighted Rubric Breakdown (C1–C8)

| Criterion | Weight | Score | Delta vs Batch 5 | Notes |
|---|---|---|---|---|
| C1 Numerical accuracy | 25 | 25.0 | 0.0 | `355/355` M3 trace + `26/26` independent spot checks PASS |
| C2 Claim-evidence calibration | 20 | 20.0 | +1.0 | D1 Test 4 RWS sign/scan, D2 E0 controls, and D3 `Herrera2026` trim closed |
| C3 Statistics | 15 | 15.0 | +0.5 | D4 Tests 2, 3, 5 executed with intervals, multiplicity, and $n$ bounds |
| C4 Reproducibility | 15 | 14.0 | +0.5 | D5 Class-A Zenodo staging (`755` files) complete; DOI/access terms (D5), historical `git_dirty` (D6), and PNG font-fallback remain |
| C5 Internal consistency | 10 | 9.5 | 0.0 | Batch 6 cross-refs & counts consistent; `SOM` vs `SST` labels disclosed (`methods.tex:6`) |
| C6 Figures | 5 | 5.0 | +1.0 | D7 `15/15` figures PASS `>= 6.00 pt` at print width (`3` PNGs regenerated into `results/viz/paper_fonts_2026-12-04/`) |
| C7 Methods completeness | 5 | 5.0 | 0.0 | Batch 6 sensitivity analyses item added (`methods.tex:399`) |
| C8 Prose | 5 | 4.0 | 0.0 | `backmatter.tex` density & comprehensive stylistic pass deferred to Jarness writing campaign (D8) |
| **Total** | **100** | **97.5** | **+3.0** | No gate cap applied (M1–M5 all PASS) |
