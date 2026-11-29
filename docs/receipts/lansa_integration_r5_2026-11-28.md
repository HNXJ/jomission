# LANSA integration r5: candidate be1634b, 2026-11-28

Candidate `be1634b` on `_temp_lansa_score_2026-11-28`: local commits, not pushed. Chain: `05fb7a9` (pushed) → `7d26a50` (review fixes) → `be1634b` (registry records). `dev` (`5ccf779`) and `main` (`baeda24`) were not advanced; `dev` is an ancestor of the candidate. Rubric UNKNOWN, cap 89. This receipt covers `be1634b` only; any later commit needs its own receipt.

## Changes

| Commit | File | Change |
|---|---|---|
| `7d26a50` | `sections/results.tex` 326-347 | T8 paragraph: labels, mean differences and bounds for r_gm, mid-depth gamma and r_proto against every control; marked descriptive (n = 3, no inferential test). |
| `7d26a50` | `sections/methods.tex` 6 | Figure note narrowed: the figures and the `PORT_SPEC` parameter rows of the T8 table still print SOM; the text and other tables print SST. |
| `7d26a50` | `sections/methods.tex` 58-59 | Event runs pinned: the T8 reference runs name JaxFNE commit `351f6048` (version string 0.5.9); the v0.5.9 tag (commit `e0160dfc`) has no delivery guard. |
| `7d26a50` | `sections/abstract.tex` 2 | Depth sentence: "out of 1,330 placements of which 59 qualified" (superlative removed; owner-held, ruling 6). |
| `7d26a50` | `scripts/e2_paper_block.py` | Connection rows use the display labels. |
| `7d26a50` | `results/viz/paper_w3/..._T8_details.md` | Now tracked; the table regenerates from it byte for byte. |
| `7d26a50` | `tables/..._T8_details.tex`, `data/sources_sha256.txt`, `docs/OPEN.md` | Regenerated; one hash added; OPEN-72 item 9 corrected. |
| `be1634b` | `manifests/lineage_registry.json` | Three records added for `results/laminar_e2/t8_ref_n4000_s{1,2,3}_T8.json`, `first_tracked_commit` `465149d`. Records only: no verdict, no seal, no lineage claim. Made by the writer as the fix for the coverage gate; reversible; the owner can object. |

## Gates on be1634b

| Check | Result | Evidence |
|---|---|---|
| `latexmk -pdf` on `paper/jomission_lansa/main.tex` (at `7d26a50`; no manuscript change in `be1634b`) | rc 0; 38 pages; no `^!` | `<scratch>/build-r6.log` |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` (at `7d26a50`) | rc 0; 269 entries, all OK | run from repo root |
| `details_md_to_tex.py` on the tracked md (at `7d26a50`) | output byte-identical to `tables/..._T8_details.tex` | `cmp` |
| tier-0 (33 files from `manifests/test_tiers.json`), clone at `be1634b`, suite lock | 3 failed, 258 passed, 29.68 s, rc 1 | `<scratch>/tier0_be1634b.log` |
| `project_check` (clone at `be1634b`, suite lock) | FAIL: editable install (environment); tier-0 3 failed, 258 passed; rc 1 | `<scratch>/project_check_be1634b.log` |

Earlier, at `7d26a50` (same list): 4 failed, 257 passed; at `05fb7a9`: 4 failed, 257 passed; the failing sets were identical. The only difference at `be1634b` is that `test_results_coverage_registered` now passes (red at `7d26a50`, green at `be1634b`, shown by `pytest` on that test id).

`test_jomission_import_resolves_to_this_checkout` uses a cleared `PYTHONPATH` and imports `scratchpad/integ/jomission`; pytest's own `pythonpath` setting puts the clone first for in-process imports (checked by `probe_import_7d26.py` under `PYTHONPATH`).

## Remaining tier-0 failures (not waived)

| Test | Class | Evidence | Status |
|---|---|---|---|
| `test_environment_provenance.py::test_jomission_import_resolves_to_this_checkout` | ENVIRONMENT (`ENV-STALE-EDITABLE`, `manifests/harness/environment_failures.json`) | The venv `jomission_verify_r2` has an editable install pointing at `scratchpad/integ/jomission`. The record's repair is `pip install --no-deps -e <checkout>`. | Open. Needs a decision: reinstall into the shared venv, or use a new venv. Not done. |
| `test_dashboard_build.py::test_rebuild_is_byte_identical` | OPEN-70 (pre-existing) | `docs/DASHBOARD.html` stale; fails at `05fb7a9` too. | Open. The OPEN-70 row names a fix on `_temp_open47_integrate_20261114`; not checked here whether it is on `dev`. |
| `test_dashboard_build.py::test_open_stack_rows_shown` | OPEN-70 (pre-existing) | 40 rows rendered against 45 parsed; fails at `05fb7a9` too. | Same as above. |

No failure in `be1634b` is new relative to `05fb7a9`. Two of the three are gates that `dev` does not pass either.

## Checks by the writer (not independent)

- T8 numbers, labels and bounds in `results.tex` 326-347 against `data/t8_summary.json`: means, decisions and bounds match (bound = 2·SD/√3).
- Abstract depths against `results/laminar_e2/depth_placement.json`: own `r_proto` 0.3765 at own depths (-0.4, 0.0, 0.3), the source of "0.38"; selected 0.7197 at (-0.25, -0.05, 0.2), "0.72"; `n_placements` 1330; `n_r_ab_and_r_gm_ge_0p6` 59.
- JaxFNE at `/mnt/d/repos/jaxfne`: commit `351f6048` has the guard at `jaxfne/_model_simulate.py:99-103` and `pyproject.toml` version 0.5.9; tag `v0.5.9` (tag object `e621eff7`, commit `e0160dfc`) has no `edge_delivery` match (`git grep` empty).
- Records: `t8_ref_n4000_s{1,2,3}_T8.json` all have `edge_delivery` event, `jaxfne_git_sha` `351f6048`, `jaxfne_version` 0.5.9. `sw_n4000_dens_k1_kd1_sst15_s1_T8.json` has `edge_delivery` null, `git_sha` `5992eb7`, `jaxfne_version` 0.5.9.

## Independent review

A reviewer agent was started on `7d26a50` with a read-only brief (changed passages, sources to check, the event-delivery and T8 claims). It is waiting on a Bash permission prompt; no result exists. Pending. It has not seen `be1634b`, which changes only the registry.

## Open

1. Stale editable install in `jomission_verify_r2`: reinstall for this checkout into the shared venv, or a new venv. Blocks a green `project_check`.
2. OPEN-70 dashboard pair: pre-existing on `dev`; blocks a green tier-0 on `dev` until its fix lands.
3. Independent review of the manuscript changes: pending (permission prompt).
4. Owner confirmation of the three registry records in `be1634b` (records only; can be removed).
5. `main` at `baeda24`: preserved provisionally; authorization unresolved (`lansa_main_authorization_2026-11-28.md`).
6. Committed PNGs still show SOM; font equivalence not established (r4).
7. Control arms' event delivery: UNKNOWN (OPEN-75).

## Integration

Blocked. `dev` and `main` are not advanced. Integration needs items 1–3 closed and a green `project_check` at the final SHA.
