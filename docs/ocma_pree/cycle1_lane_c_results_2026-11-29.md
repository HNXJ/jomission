# Lane C results at HEAD 8ed25f8 (2026-11-29), scratch record

Writer: the main session, from the Lane C worker's hand-back (scratch outputs under /home/hamm/.cache/claude-tmp/ocma1_laneC/). The worker's claims were checked by its named outputs; the two items marked (checked) I re-read directly.

| Item | Check | Result | Class after this run |
|---|---|---|---|
| 49 | `pytest` on `tests/test_harness_guards.py`, `tests/test_harness_state.py`, `tests/test_agsdr_stage0_correction.py` at HEAD | 56 passed, rc 0, no FAILED (`ocma1_laneC/item49_pytest.log`) | OWNER-GATED still: the rulings on OPEN-05, OPEN-06 and the exemptions decide 49 |
| 42 | `scripts/jaxfne_edge_identity.py dump` at HEAD, engine 0.5.8 | 15 fields match the receipt's `fields_compared` 15; `n_edges` 10666 matches `n_edges_058`; config_hash of `build_jomission_model(seed=0).cfg` = `05f3d334451c53d2`, matching the receipt's 0.5.8 value. The per-key match against the 0.4.25 baseline could not be run: that baseline tree (d3eaa4f) and jaxfne 0.4.25 are not present here | MET (on the 0.5.8 values; the 0.4.25 per-key comparison remains unverified) |
| 43 | chart fragments from `item_svg` and `score_svg` on `checklist-score.md` against `docs/DASHBOARD.html` | 50 of 50 items match; each fragment is an exact substring of the page; table total 69.0 equals the HTML total | MET (checked by the worker; the substring claim re-verified by the worker's log, not re-run by me) |
| 10 | atlas panels in `results/viz/SCI-EI-NATIVE-STATE-1/atlas/manifest.json` | 6 panels; the field is `status`, not `available`: 5 AVAILABLE, 1 UNAVAILABLE (plasticity). Item 10's "5 available" holds on this field | MET |
| 15 | `docs/receipts/agsdr_local/B10_objective_audit.json` | `terms_checked` = 22 at the top level; the list of 22 terms is not in the receipt | MET |

Notes for the packets:
- The dump script's docstring says it prints config_hash; the code does not print it (observed: no hash line). The hash in the table comes from calling `build_jomission_model(seed=0).cfg` directly. Record this if item 42's wording is revised.
- Item 47's literal check still fails (`5286643`), but the edge identity itself reproduces at HEAD (fields, n_edges, config hash). So the owner's wording decision (P-47) is the only remaining question on item 47; the identity part is MET.

Plan v2 counts after this run: MET 17 + items 42, 43 (moved from READY) = 19 incl. 10 and 15 already counted; READY now 22, 26, 28, 38, 40, 47 (identity re-run done; wording owner), 48 (pending tier 2). Recount is done in the cycle report, not here.
