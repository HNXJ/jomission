# LANSA integration r5: candidate 5b4bb4d, 2026-11-28

Candidate `5b4bb4d` on `_temp_lansa_score_2026-11-28`: local commits, not pushed. Chain: `05fb7a9` (pushed) → `7d26a50` (writer's review fixes) → `be1634b` (registry records) → `ed9d13a` (receipts) → `569c1dd` (fixes from the independent review) → `5b4bb4d` (tag wording, comma). `dev` (`5ccf779`) and `main` (`baeda24`) were not advanced; `dev` is an ancestor of the candidate. Rubric UNKNOWN, cap 89. This receipt covers `5b4bb4d` only; any later commit needs its own receipt.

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
| `ed9d13a` | `docs/receipts/lansa_main_authorization_2026-11-28.md`, `lansa_integration_r4_2026-11-28.md` | Owner answer on `main` (not approved) and the keep-provisionally ruling, as an addendum; r4 points here for gates. |
| `569c1dd` | `sections/methods.tex` (lines 6, 41, 58, 300); `docs/receipts/lansa_jaxfne_families_2026-11-28.md` | Fixes from the independent review (table below). |
| `5b4bb4d` | `docs/receipts/lansa_jaxfne_families_2026-11-28.md`; `sections/results.tex` | Tag wording corrected (`e621eff7` is the tag object; `e0160dfc` is the tagged commit); comma splice replaced by a semicolon. |

## Gates on 5b4bb4d

| Check | Result | Evidence |
|---|---|---|
| `latexmk -pdf` on `paper/jomission_lansa/main.tex` | rc 0; 38 pages; no `^!` | `<scratch>/build-r8/main.pdf`, `<scratch>/build-r8.log` |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` | rc 0; 269 entries, all OK | run from repo root |
| tier-0 (33 files from `manifests/test_tiers.json`), clone at `5b4bb4d`, suite lock | 3 failed, 258 passed, 29.70 s, rc 1 | `<scratch>/tier0_5b4bb4d.log` |
| `project_check` | last run at `be1634b`: FAIL on the editable install (environment) and tier-0 3 failed, 258 passed; not re-run at `5b4bb4d` | `<scratch>/project_check_be1634b.log` |
| editable reinstall (owner-approved), then tier-0 and `project_check` in the LANSA checkout at `aa9db5b` (a docs-only commit on `5b4bb4d`) | tier-0 2 failed, 259 passed, 37.2 s, rc 1; `project_check` FAIL on tier-0 only (editable check PASS) | `<scratch>/tier0_reinstall_aa9db5b.log`, `<scratch>/project_check_reinstall_aa9db5b.log` |

Tier-0 history, same list: `05fb7a9` 4 failed, 257 passed; `7d26a50` 4 failed, 257 passed; `be1634b` 3 failed, 258 passed; `569c1dd` 3 failed, 258 passed; `5b4bb4d` 3 failed, 258 passed. The failing set at `be1634b` onward is the same three tests. `test_results_coverage_registered` was red at `7d26a50` and passes from `be1634b`, shown by `pytest` on that test id.

`test_jomission_import_resolves_to_this_checkout` uses a cleared `PYTHONPATH` and imports `scratchpad/integ/jomission`; pytest's own `pythonpath` setting puts the clone first for in-process imports (checked by `probe_import_7d26.py` under `PYTHONPATH`).

## Remaining tier-0 failures (not waived)

| Test | Class | Evidence | Status |
|---|---|---|---|
| `test_environment_provenance.py::test_jomission_import_resolves_to_this_checkout` | ENVIRONMENT (`ENV-STALE-EDITABLE`, `manifests/harness/environment_failures.json`) | The venv `jomission_verify_r2` has an editable install pointing at `scratchpad/integ/jomission`. The record's repair is `pip install --no-deps -e <checkout>`. | Open. Needs a decision: reinstall into the shared venv, or use a new venv. Not done. |
| `test_dashboard_build.py::test_rebuild_is_byte_identical` | OPEN-70 (pre-existing) | `docs/DASHBOARD.html` stale; fails at `05fb7a9` too. | Open. The OPEN-70 row names a fix on `_temp_open47_integrate_20261114`; not checked here whether it is on `dev`. |
| `test_dashboard_build.py::test_open_stack_rows_shown` | OPEN-70 (pre-existing) | 40 rows rendered against 45 parsed; fails at `05fb7a9` too. | Same as above. |

No failure is new relative to `05fb7a9`. Two of the three are gates that `dev` does not pass either.

## Independent review

1. Reviewer on `7d26a50`: VERDICT REVISE. No wrong number or sign found. Findings: (major) methods claimed the T8 controls, weight and sweep runs were at 0.5.9, which the records do not show; (minor) the SOM note missed the edge-key identifiers `x_*_e_som`; (minor) the O38 records name no JaxFNE commit; (minor) the event commit's retrieval point was missing; (minor) "turned"/"raised" were causal verbs for descriptive values; (minor) the families receipt said the `t8_ref` files were absent, but `465149d` tracked them.
2. All six fixed in `569c1dd`. The reviewer's focused re-check: five closed, one minor left: the families receipt misdescribed the tag. Fixed in `5b4bb4d`, together with a comma splice in `results.tex`.
3. Final check of those two corrections at `5b4bb4d`: VERDICT ACCEPT. Both confirmed against git (`v0.5.9` is `e621eff7`, `v0.5.9^{commit}` is `e0160dfc`, `e0160dfc` is an ancestor of `351f6048`; `results.tex` reads "the flat control gave $r_{gm}$ 0.51; the reversed control, at 0.49, had no consistent difference").

Writer's checks (not independent): T8 numbers, labels and bounds against `data/t8_summary.json`; abstract depths against `results/laminar_e2/depth_placement.json` (own `r_proto` 0.3765 is the source of "0.38"; selected 0.7197 is "0.72"); JaxFNE `351f6048` has the guard at `jaxfne/_model_simulate.py:99-103`, the tagged commit `e0160dfc` does not, and `origin/dev` contains `351f6048`; the `t8_ref` records name event delivery, commit `351f6048`, version 0.5.9.

## Open

1. Resolved at `aa9db5b`: the editable jomission in `jomission_verify_r2` points at `/home/hamm/workspace/dev/jomission-lansa` (reinstall approved by the owner; `pip install --no-deps -e`). The environment test passes there. Clones of other checkouts fail that test by design, because the editable install names one checkout.
3. OPEN-70 dashboard pair: pre-existing on `dev`; blocks a green tier-0 on `dev` until its fix lands.
4. Owner confirmation of the three registry records in `be1634b` (records only; can be removed).
5. `main` at `baeda24`: preserved provisionally; authorization unresolved (`lansa_main_authorization_2026-11-28.md`).
6. Committed PNGs still show SOM; font equivalence not established (r4).
7. Control arms' event delivery: UNKNOWN (OPEN-75).
8. O38 runs: JaxFNE commit not recorded; version 0.5.9 and event delivery recorded.

## Integration

Blocked. `dev` and `main` are not advanced. Integration needs a green tier-0 (item 2: the two OPEN-70 dashboard tests) and a green `project_check` at the final SHA. Review of the manuscript changes is closed at `5b4bb4d` (ACCEPT).
