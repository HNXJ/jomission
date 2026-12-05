# LANSA Manuscript Campaign — Consolidated Owner Packet (2026-12-04)

**Status:** Batch 5 complete on `dev` (`paper/jomission_lansa/`), M3 numeric trace `342/342 PASS` (`0 DEFECT`, `0 UNKNOWN`), `outside_d6_sha256.txt` `80/80 OK`, `sources_sha256.txt` `295/295 OK`, `o38s_sha256.txt` `353/353 OK`. Stylistic rewrite is deferred until the Jarness writing skills are qualified.

All remaining executable scientific, provenance, and M3 tasks are complete. The items below require an **owner decision** before further execution or before closing the corresponding `S` rows in `paper/jomission_lansa/CHECKLIST.md`.

---

## Decision Summary

| ID | Topic | Checklist Rows | Recommended Default |
|---|---|---|---|
| D1 | RWS sign reversal (`e2_motif_figure.py`) & Test 4 | `d-097`, `d-072` | Keep frozen script as-is for Batch 5; authorize Test 4 sensitivity run |
| D2 | E0 sealed-raster controls vs pipeline-only verdict | `d-012`, `d-015`, `d-093` | Accept pipeline-only verdict or authorize sealed-raster control run |
| D3 | `Herrera2026` 4 "per abstract" citations (O19) | `d-004`, `d-006`, `d-061`, `d-063`, `d-073` | Supply `Herrera2026` full text or approve reducing to 1 explicit caveat |
| D4 | Remaining registered null/power tests (Tests 2, 3, 5) | `d-045`, `d-069`, `d-102`, `d-027`–`d-029` | Authorize Test 2–5 execution on sealed specs |
| D5 | M4 archive DOI & `LANSA_processed_cyto.mat` access terms | `d-125`, `d-099`, `d-126` | Provide access terms / archive target (Zenodo/OSF) for M4 |
| D6 | Historical `git_dirty` runs (`t1_sstd21` s1/s3, T8 control records) | `d-121`, `d-035`, `d-080`, `d-124`, `d-154` | Retain disclosed historical status + T8B clean regeneration |
| D7 | PNG figure font-size verification / regeneration | `d-130`, `d-150` | Authorize figure script audit/re-render for >= 6 pt font check |
| D8 | Comprehensive stylistic rewrite (Jarness writing campaign) | `E` rows (52) | Defer until reference-calibrated Jarness writing skills are qualified |

---

## Detailed Options (Ranked, with Evidence)

### D1. RWS Sign Reversal & Weight Sensitivity (`d-097`, `d-072`)
- **Finding:** `scripts/e2_motif_figure.py` (frozen in `sources_sha256.txt`) computes `I = np.abs(g * (V_REF_MV - rev)[None])` before `ia[:-d] - RWS_ALPHA * ig[d:]`, yielding $L_u(t) = |I_{\text{AMPA},u}(t - 6\,\text{ms})| - 1.65\,|I_{\text{GABA},u}(t)| = 65\,g_{\text{AMPA},u}(t - 6\,\text{ms}) - 24.75\,g_{\text{GABA},u}(t)$ pA. In Mazzoni et al. (2015) Eq. (4) and Table 1 (verified from primary XML), AMPA and GABA carry opposite signs, so subtracting $1.65\,\text{GABA}$ adds their magnitudes ($|I_\text{AMPA}| + 1.65|I_\text{GABA}|$). Thus `e2_motif_figure.py` uses $\alpha = -1.65$ in Mazzoni et al.'s signed convention.
- **Done in Batch 5:** Documented the exact sign reversal, driving potentials ($-65$ mV, $+15$ mV), and units ($1\,\text{nS}\cdot\text{mV} = 1\,\text{pA}$) in `sections/methods.tex` and `sections/discussion.tex`.
- **Options:**
  1. **(Recommended)** Authorize Test 4 (`docs/laminar_motif/SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md`) as a descriptive sensitivity check comparing $\alpha = -1.65$ vs $+1.65$ on saved conductances without altering frozen verdicts.
  2. Leave sensitivity untested and retain the disclosure in Methods and Discussion.

### D2. E0 Sealed-Raster Controls (`d-012`, `d-015`, `d-093`, O20)
- **Finding:** `results/laminar_e0/e0_result.json` is `PASS` on the 5 sealed E0 seeds, while the Poisson null and known-answer check of `E0_SEAL.md` item 4 were run on synthetic rasters in `tests/test_caminos_e0.py`, not on the sealed E0 raster.
- **Done in Batch 5:** Reconciled `sections/results.tex`, `Table 1`, and `sections/methods.tex` so the E0 `PASS` verdict explicitly certifies pipeline execution only and distinguishes untested controls on the sealed raster from negative controls.
- **Options:**
  1. **(Recommended)** Authorize running the sealed-raster Poisson null and known-answer control on `results/laminar_e0/` as an additive receipt to close `d-012`/`d-093`.
  2. Accept the pipeline-only E0 `PASS` verdict as final and close `d-012`/`d-015`/`d-093` as owner-accepted.

### D3. `Herrera2026` "Per Abstract" Citations (`d-004`, `d-006`, `d-061`, `d-063`, `d-073`, O19)
- **Done in Batch 5:** Removed `"According to its abstract, "` from `Mulvey2024` in `sections/introduction.tex:15` (full text read and verified 2026-12-03).
- **Remaining:** Four `Herrera2026` abstract-only mentions remain (`introduction.tex:33`, `discussion.tex:16, 39, 93`).
- **Options:**
  1. **(Recommended)** Provide the `Herrera2026` full text so claims can be verified against the paper body.
  2. Approve reducing the four mentions to one explicit "per abstract" note in Discussion (or removing unverified kinetic attributions).

### D4. Remaining Registered Null & Power Analyses (`d-045`, `d-069`, `d-102`, `d-027`–`d-029`)
- **Finding:** Test 1 (independent-spiking Poisson null) is complete (`results/lansa_nulls/poisson/summary.json`, `docs/receipts/null_poisson_2026-12-04.md`). Tests 2–5 in `docs/laminar_motif/SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` await owner authorization to seal and run.
- **Options:**
  1. **(Recommended)** Seal and run Tests 2–5 (`coherence screen`, `EPH-1 power`, `readout rho`, `t-quantile flips`).
  2. Defer Tests 2–5 and retain their `UNKNOWN`/limitation disclosures in the manuscript.

### D5. M4 Archive & `LANSA_processed_cyto.mat` Access Terms (`d-125`, `d-099`, `d-126`)
- **Done in Batch 5:** Added `SEAL_EPH1.md`, `eph1_stage_a.json`, `eph1_stage_b.json`, and `eph1_laminar_bounds_2026-12-03.json` to `paper/jomission_lansa/data/outside_d6_sha256.txt` (now 80/80 `OK`), and cited `eph1_laminar_bounds_2026-12-03.json` in `sections/backmatter.tex` as an independent verification of `LANSA_processed_cyto.mat`'s SHA-256 (`8,736 bytes`).
- **Remaining:** Access terms for `LANSA_processed_cyto.mat` and archive DOI/location for repository artifacts remain unrecorded (`backmatter.tex`).
- **Options:**
  1. **(Recommended)** Supply `LANSA_processed_cyto.mat` provenance/access terms and target archive (e.g. Zenodo/OSF) for submission packaging.
  2. Retain the explicit "not recorded in this repository" statement in `backmatter.tex`.

### D6. Historical `git_dirty` Runs & Absent T8 Control Records (`d-121`, `d-035`, `d-080`, `d-124`, `d-154`)
- **Status:** T8 control arms were regenerated cleanly on Linux in T8B (`results/laminar_e2/t8b_summary.json`, `docs/receipts/t8b_result.md`, `SEAL_T8B.md`), while T8's original macOS control records remain absent from this checkout and `t1_sstd21` seeds 1 and 3 remain `git_dirty=true`.
- **Options:**
  1. **(Recommended)** Retain the current explicit disclosures (T8 historical + T8B clean regeneration; T1 `git_dirty` disclosed).
  2. Authorize clean reruns of `t1_sstd21` seeds 1–3 on Linux if clean provenance is desired for selection seeds.

### D7. Figure Font-Size Audit (`d-130`, `d-150`)
- **Options:**
  1. **(Recommended)** Authorize measuring/re-rendering figure PNGs to confirm >= 6 pt rendered font size across all panels.
  2. Defer to final editorial/visual polish pass.

### D8. Comprehensive Stylistic Rewrite
- **Status:** Explicitly deferred per owner directive until the reference-calibrated Jarness writing skills are qualified; LANSA will serve as their first downstream application.
