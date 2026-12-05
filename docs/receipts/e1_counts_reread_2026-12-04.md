# Receipt: E1/E0 saved counts re-read on vlix (2026-12-04)

Diagnostic re-read of saved spike counts; no simulation, no sealed criterion or verdict changes. Closes the
provenance gap in LANSA checklist rows d-013 (D22 counts "not in this checkout") and d-095 (E1b gate-3 arrays
"not in the repository or in the hash manifest D6").

## Inputs

- Counts: `/mnt/d/tmp/_temp_o51_a1` (Windows `D:\tmp\_temp_o51_a1`), outside the repository: the A1 count-validated
  rerun of E0/E1 (receipts in `docs/laminar_motif/open51_a1/receipts/`; e.g. `R4_rho4_s3.receipt.json` records
  `counts_comparison.equal` true against the original array, SHA-256 672b81ed…).
- Hash manifest (tracked): `docs/laminar_motif/open51_a1/output_files.sha256`, SHA-256 77a8e5a7…dc875d63.
- `sha256sum -c` on the manifest lines for the 13 E1 count files (`R4_*`, `R4a_1`, `R4a_2`) and the 3 E0 files used by
  gate 3 (`R1`, `R3_s2`, `R3_s3`): 16 of 16 OK (observed, 2026-12-05T02:38Z, which is 2026-12-04 local time; dates in this receipt and the manuscript are local).

## Re-reads (observed)

| check | command | result |
|---|---|---|
| D22 | `python scripts/e1_band_floor_diag.py <repo> /mnt/d/tmp/_temp_o51_a1` (path args added at this commit; logic unchanged) | stdout equals `docs/laminar_motif/E1_BAND_FLOOR_DIAG_2026-11-19.txt` (SHA-256 ea35db6d…b1cee7) after CRLF→LF; byte difference is line endings only |
| E1b gate 3 | `gate3_positive_control("/mnt/d/tmp/_temp_o51_a1")` from `scripts/e1b_score.py`, no arm scored | pass true, 15 of 15 calls reproduced; equals `results/laminar_e1b/e1b_result.json` gate 3 (pass true, n_checked 15) |

Environment: Python 3.14, `/home/hamm/.venvs/jomission058`, JaxFNE 0.5.8 (site-packages), repo `_jomission_clone_2`
at 72d91d6 plus the script's path arguments. The 2026-11-19 D22 run was on Windows (`D:/jomission`); engine version
then is not recorded in D22 (unknown).

## E1 verdict under the excess-only reading (observed)

`python scripts/e1_excess_only_verdict.py <repo>` on the 15 tracked `results/laminar_e1/e1_rho*_seed*.json` with
`jomission/laminar/e1_verdict.py`: stored flags give c1 PASS (4, 4, 4 per seed), c2 PASS, c3 UNDEFINED, c4 PASS,
INCONCLUSIVE, equal to `e1_result.json`. With oscillates = peak excess >= 4 one run flips (rho 4, seed 3, excess 4.78,
21 Hz); rho 4 seeds 1 and 2 have excess 3.04 and 3.26; c1 (4, 4, 5), c3 UNDEFINED, INCONCLUSIVE. Closes LANSA d-094.

## Limits

- The counts stay outside the repository on a mutable scratch path; the tracked manifest makes a later copy checkable,
  not recoverable.
- These are count-validated reconstructions (A1 receipts), equal to the original arrays by the receipts' comparison,
  not the original files.
