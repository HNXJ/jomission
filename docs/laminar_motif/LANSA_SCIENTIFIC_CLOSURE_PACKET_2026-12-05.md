# LANSA Manuscript Campaign — Scientific Closure Packet (Batch 7, 2026-12-05)

## 1. Scientific Closure Summary

All executable scientific-defect rows and Batch 7 scientific-precision refinements are closed on `dev`:

1. **SST/SOM terminology closure (`d-074`, `d-145`):**
   - `scripts/details_md_to_tex.py` normalizes leading `"SOM "` in `Parameters` rows to `"SST "` and appends a terminology note while preserving `x_*_e_som` edge-key identifiers verbatim (`tests/test_details_md_to_tex.py`: `4 passed in 0.04s`).
   - `paper/jomission_lansa/tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex` regenerated without modifying any frozen D6 file.
   - `scripts/regen_lansa_sst_figures.py` regenerated the 6 `SOM`-printing figures (`Fig 1`, `Fig 3`, `Fig 4`, `Fig 5a`, `Fig 5b`, `Fig 6`) into `results/viz/paper_sst_2026-12-05/` while leaving all 295 D6 files untouched; `scripts/audit_lansa_figure_fonts.py` passes (`FONT_AUDIT: total=15 fail=0`).
   - `sections/methods.tex:6` and `sections/results.tex` updated to reference the SST figures and note `x_*_e_som` edge keys.

2. **Scientific precision refinements (`sections/results.tex`, `sections/discussion.tex`):**
   - **RWS local-vs-spatial & model scope:** explicitly distinguishes local mid-depth gamma amplitude (`0.231--0.278` -> `0.395--0.438` under additive $L_+$, vs `0.85` observed) from spatial-profile correlation ($r_{gm}$ drops in every reference run `0.137--0.407` -> `0.075--0.364`), and states that excluding the tested RWS signs and 42-point grid does not establish that all plausible field-generation models would produce the same deficit.
   - **EPH-1 STOP & H06:** explicitly states **H06 NOT TESTED** alongside EPH-1 STOP and Test 3 S-only $\pm 10\%$ equivalence (`[-0.0950, 0.0940]`), leaving M and D unresolved.
   - **Test 5 sensitivity:** names the `20/166` `halves` flips (`False->True`, including reference seed 3 `lfs_n4000_s3_T8`/`t8_ref_n4000_s3_T8`, `t1_sstd21` seed 1, and 5 weight runs) and `8/64` `crossing_2se` flips (`True->False`, including `t8b_ref` seed 1 reducing T8B reference crossings from `3/3` to `2/3`, `t8a_port_ref_s1`, `eph1smoke_off_s1`, and 5 of 7 `o38s` runs), while confirming `0` overall `FAIL` verdicts change.

## 2. Remaining Owner-Held Items

Zero executable scientific-defect rows remain. The 7 remaining `S` rows in `paper/jomission_lansa/CHECKLIST.md` (`sum=13339/157`, `mean=84.96`) and the deferred stylistic pass are all owner-held:

| Item | Scope | Owner Action |
|---|---|---|
| **D5** (`d-125`, `d-099`) | Zenodo publication & `LANSA_processed_cyto.mat` access terms | Local Class-A staging verified (`761` files, `75,420,329` bytes, `0` Class B files; `docs/receipts/zenodo_staging_2026-12-04.md`). Provide `.mat` access terms, license, and DOI in `zenodo_metadata_draft.json` and authorize upload/publication |
| **D6** (`d-121`, `d-035`, `d-080`, `d-124`, `d-154`) | Historical `git_dirty` runs & absent T8 macOS control records | Disclosures retained per owner ruling |
| **D8** (remaining `E` rows) | Comprehensive stylistic rewrite | Deferred until reference-calibrated Jarness writing skills are qualified |

## 3. Verification Receipts

- `paper/jomission_lansa/data/sources_sha256.txt`: 295/295 OK
- `paper/jomission_lansa/data/o38s_sha256.txt`: 353/353 OK
- `paper/jomission_lansa/data/outside_d6_sha256.txt`: 108/108 OK
- `scripts/verify_lansa_m3.py`: `M3_TRACE: total=355 pass=355 defect=0 unknown=0`
- `scripts/audit_lansa_figure_fonts.py`: `FONT_AUDIT: total=15 fail=0`
- `scripts/build_lansa_zenodo_package.py`: `ZENODO_STAGING_PASS: verified=761, bytes=75420329, class_b=0`
