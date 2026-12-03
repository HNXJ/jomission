# LANSA M5 full-manuscript review: reconciliation, 2026-12-02

Reviews of paper/jomission_lansa at dev 4899b93, both read-only:
- Sonnet (reviewer subagent): REVISE, 2 majors.
- Neon (agy gemini-4-neon-high): REVISE, 3 new majors, and M1, M2, M4–M7 marked OPEN.

Each finding below was checked against source before any edit. Rubric unchanged. Gate M5 stays REVISE, and M5 is not rescored here.

## Dispositions

| finding | verdict | disposition | evidence |
|---|---|---|---|
| Sonnet A1 / Neon a1: Code availability names deleted branch `_temp_lansa_pree_c1` | confirmed | fixed: names branch `dev`, ancestry checked | `_temp_check_prov.py`: 45 rows, 0 fail (each commit is an ancestor of origin/dev and holds the blob) |
| Neon a1: "61 T1 run-record JSON files" | confirmed (57 T1 + 8 other = 65) | fixed: 57 | `data/outside_d6_sha256.txt` |
| Neon A2a: methods.tex:110 says no edge record gives the sign at seeds 2, 4, 5 | confirmed false | fixed: seeds 1–5 ratios given (0.977–1.037); sign changes with seed at every unit; run files named | `_temp_triangle.py`; seed 1 reproduces 1.005/0.990/1.037 (known positive) |
| Neon A2b: results.tex:224 unit-power source "not in this checkout" | confirmed false | fixed: cites tracked `results/laminar_e2/t1_kd_n4000_unit_power.json` | `git ls-files` |
| Neon A3: macOS vs Linux host for the T1 confirmation not stated | confirmed | fixed: host change and T8 reference cross-host seed-1 r_gm 0.400 vs 0.330 stated; cause left unresolved | `PROVENANCE.md`; `SEAL_T8B.md` |
| Neon a4: "0.178 on average" reads above the 0.1778 bound | confirmed | fixed: 0.1776 | `data/t8_summary.json` mean −0.17763 |
| Sonnet A6 / Neon M8: Mulvey stated flat | confirmed | fixed: "According to its abstract" | introduction.tex:15 |
| Sonnet A3: seeds 4/5 reference-layout values not given | confirmed | fixed: r_ab 0.82, 0.87; r_gm 0.39, 0.31; duration caveat kept | `o38s_pc_ref_n4000_s{4,5}_T8_verdict.json` (hashed in `o38s_sha256.txt`) |
| Neon M4 OPEN vs Sonnet M4 CLOSED (E0 gate 4) | conflict resolved by source | fixed: results.tex:48 now matches methods.tex:135 (synthetic-raster tests; no control on the sealed raster) | `pytest tests/test_caminos_e0.py -k "known_positive or rate_matched_poisson or known_answer"`: 3 passed in ~/.venvs/jomission058 (JaxFNE 0.5.8); under JaxFNE 0.5.10+ two of these fail on the `population_rates` dt_ms/discard_ms signature change (test API, not the estimator), reported by the Sonnet review; E0_SEAL.md:33 |
| Sonnet A4: T8 caption lacks "descriptive" | already fixed | caption reads "labelled by the descriptive rule in the text" | results.tex:366 |
| Neon a3: "all 12 stored receipts" omits the shared rho=1 receipts | rejected | the sentence concerns arm B receipts `e1bB_*`; 12 exist | `ls results/laminar_e1b/e1bB_*.receipt.json` = 12 |
| H05 limitation (campaign priority 2) | confirmed | fixed: one-way SST→PV wiring added to the scope conditions in discussion.tex:14 | `lansa_h05_reconciliation_2026-12-02.md` |

## Open

| item | source | owner of next step |
|---|---|---|
| T8B amplitude/composition decomposition absent from the manuscript | Neon A1, Sonnet A7 | agent: next block (Results/Methods/Discussion); abstract mention is owner-held |
| Abstract omits sigma = 0.15 and stationary vs peri-stimulus drive | Sonnet A2, Neon M6/M7 | owner (abstract held at 271 words, commit 0c9dd03) |
| r_ab has no null of its own | Sonnet A5 | proposal: identical-unit or smooth-spectrum r_ab null from existing runs, else soften wording |
| unit bin ranges unstated; no NG-only size sensitivity | Sonnet/Neon M5 | agent: bin ranges from `lansa_density_X.json`; sensitivity needs owner scope |
| halves.agree failure counts reported unevenly | Neon a2 | agent |
| binomial SE at results.tex:462 mixes (3+1)/(20+1) with n = 20 | Neon a4 | agent: check |
| discussion.tex:77 mixes r_proto-minus-control with raw r_proto | Neon a5 | agent |
| M1 archive/DOI; LFS objects on remote unverified | both | owner |
| M2 mixed JaxFNE 0.5.8/0.5.9; T8 control delivery mode unknown | both | disclosed; pinned rerun needs owner |
| tests/test_caminos_e0.py fails 3 of 7 under JaxFNE 0.5.10+ (`population_rates` keyword rename) | Sonnet review of this diff | agent: port the test call when jomission moves past 0.5.8 |

Independent review of the diff: Sonnet reviewer, PASS, 2 minors (test-version scope, origin/dev wording), both fixed.
