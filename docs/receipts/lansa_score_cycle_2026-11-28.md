# LANSA manuscript score cycle, 2026-11-28: report (v2, after the critic's review)

Plan: `docs/laminar_motif/PLAN_LANSA_SCORE_2026-11-28.md` (v2; its stale names are corrected below). Branch
`_temp_lansa_score_2026-11-28`, cut from `dev` at `303cf0c`. The old branch `_temp_lansa_draft_v1_defects` is deleted
on origin (merged into dev by another session; not touched here). `main` is at `ec21df7` and is not touched.

## Result

- Rubric score: UNKNOWN. Not recomputed this cycle. Gates M2, M3, M4 and M5 are UNKNOWN, so the cap is 89. Last
  recorded score was 36/100 at `2cb020f`, from reviewers' item counts.
- M1 PASS: final pass 0 errors, 0 undefined, 0 LaTeX warnings, 37 pages. Receipt:
  `docs/receipts/lansa_score_cycle_gate_2026-11-28.md`.
- M4 UNKNOWN (was PASS in v1 of this report). The 268 listed files hash OK, but I did not check that every source the
  text cites is in that manifest, which M4 requires.
- Text edits: seven text fixes and one citation (eight hunks). The text is checked against its sources; several owner
  decisions are open (table below) and none was made.

## Commits (this cycle, on top of `303cf0c`)

| Commit | Lane | What |
|---|---|---|
| `d4419ab` | B | discussion.tex: sigma = 0.15 stated for the gamma range; comma splice; "would fit" to "is consistent with"; supplement.tex: the ladder caption says the scores use the summed-over-cells map. The subject line says "two hedges"; one hedge changed (`discussion.tex:62`). The commit is not rewritten |
| `3a7dcc2` | C | methods.tex: metrics (1 ms bins, NW = 2, three tapers, sum over E cells) and the band names image and manuscript |
| `a785f7f` | A1b | receipt: trace of results.tex lines 319-518 |
| `8bdcbfd` | A1a | receipt: trace of results.tex lines 1-318 |
| `258a6aa` | A2 | results.tex: grammar at line 22; Fig S3 citation at line 200; receipt: claim rewrites as proposals, not applied |
| `a68be53` | dispatcher | this report, the plan, OPEN-71 and OPEN-72 |

Later commits (this v2 and the gate receipt) change only `docs/`.

## Gate (dispatcher, at `258a6aa`; full table in the gate receipt)

| Check | Result |
|---|---|
| `latexmk -pdf`, final pass | rc 0; 0 errors, 0 undefined, 0 LaTeX warnings; 37 pages |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt`, from the repo root | 268 OK |
| `python3 scripts/check_confirmed_runs.py` | rc 0 |
| `results.tex` line 480 md5 | `40e9cfb5a966eaca45af211f0538abc3` (unchanged) |
| `project_check.py` | not run (needs the venv; the handoff asks for it before a push) |

## Trace receipts (M3 partial)

- `docs/receipts/lansa_trace_results_p1_2026-11-28.md`: lines 1-318. 697 rows: PASS 606, DEFECT 0, UNKNOWN 91; 24 gaps.
- `docs/receipts/lansa_trace_results_p2_2026-11-28.md`: lines 319-518. 459 rows: PASS 442, DEFECT 0, UNKNOWN 17.

Corrected PASS caveat (v1 was wrong): in p1, 45 PASS rows contain "tag": 35 run-tag rows, 9 verdict-tag seed rows and
one tag-derived count (p1 line 613). These check a label, not a result. The 35 literal-constant rows are already UNKNOWN,
not PASS; my v1 claim that they were PASS was wrong. The text of discussion, methods, supplement and tables is not
traced, so M3 stays UNKNOWN.

Errors in the p1 receipt, found in review and recorded here (the receipt itself is not rewritten):
- Rows 179 (`0.32`, `0.47`) say "B = 1 deep-21 level". The records say B = 1.41 (see item 8).
- The rows at p1 lines 404 and 796 (both results.tex line 190) say `results/viz/paper_w7/band_scatter.json` is absent.
  It is on disk and hashed (`sources_sha256.txt:138`).
- Six rows (p1 lines 193-194, 199-200, 219-220) are script errors ("invalid literal"), not missing sources. The review
  also flagged p1 lines 270 and 434-436; not checked here.

## Open items for Hamm

| # | Item | Where | Why it is open |
|---|---|---|---|
| 1 | JaxFNE 2026-11-25 ruling not stated in Methods | methods.tex:43 | Methods says T1 axes 1-2 are 0.5.8. The ruling (`docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md` section 3) says the axis-1 reference level mixes 0.5.9 (seed 1) and 0.5.8 (seeds 2-3). Both sides stand in the repo; the sentence is held out |
| 2 | Fig S1 PNG: "(kd: agent choice)" and the details filename | `results/viz/paper_w3/...V0_architecture.png`; generator `scripts/e2_paper_block.py:38` (AGENT label) and `:415-416` (filename line) | `kd` is the local in-degree scaling parameter (`methods.tex:25`), and the label says the value was chosen by the agent. Removing it hides that fact, so the replacement wording is Hamm's. The table `tables/...details.tex` has the same label 24 times and is under O1 |
| 3 | Which run the prose "selection run" names | results.tex:478; discussion.tex:49; introduction.tex:46; abstract.tex:2 (owner) | The repo records it: `results/laminar_e2/depth_placement.json:2` gives `select_on: sw_n4000_dens_k1_kd1_sst15_s1_T8`, and `docs/laminar_motif/FINDINGS_2026-11-10.md:246` says "Selected on n4000 s1". The prose omits the tag. Hamm decides the wording |
| 4 | SST or SOM as the one term for the cell class | methods.tex lines 88, 271-272, 283-287; results.tex:67; figure labels say SOM | Naming is a ruling. Recommendation: SST for the model class everywhere, a one-line note for the SOM label |
| 5 | "relative power" | results.tex:328 and :359, against the Methods definition (per-frequency maximum over contacts, `methods.tex:151`) and the inline unit-share reading at :328 | Two readings; the atlas colourbar matches Methods. Not changed. (v1 cited line 327; wrong) |
| 6 | "87-100% of frequencies" | results.tex:328 only | No tracked source: `t8_summary.json` has no dominance field. Source or cut |
| 7 | Claim rewrites: results.tex:131-132, 333-334, 398; discussion.tex:49-50 (offset 0.5 omitted) | `docs/receipts/lansa_claim_proposals_2026-11-28.md` covers results.tex only; the discussion item is not yet written | Two alternatives each; not applied |
| 8 | r_ab 0.32-0.47 with B = 1.41 and 21 ms, results.tex:179 and :182 | records `results/laminar_e2/t1_sstd21_n4000_s{1,2,3}_T8.json` (layout `kd1p41_sst15_sstd21`, kd 1.41, sstd 21) and their verdicts (r_ab 0.3200, 0.4728, 0.3765); `scripts/check_confirmed_runs.py` checks these runs | Resolved in the repo; v1 said no such run exists, and that was wrong. Only the p1 label (item in the p1 errors above) is wrong. Hamm may still want the prose to name the layout |
| 9 | CSD values at results.tex lines 494-510 (0.979, 108 troughs, rank 9); 1-150 Hz spectra behind 328; "1 s rasters" at 360; 0.828 at 431 | p2 receipt OPEN rows | No output on disk for the CSD and spectra values; wording needs a record. (v1 also listed "2 s discarded" and "highest of 59". The first is on disk: the 12 T8 control verdicts record `discard_s` 2.0. The second is produced by `scripts/e2_depth_placement.py:52-54, 63-64`, but the list of 59 placements is not stored; it stays unresolved as a record gap) |
| 10 | Unasked contrasts and hedges | methods.tex:78 ("would oscillate"), :125 ("would not"); discussion.tex:33-34; introduction.tex:16, :18; supplement.tex:15-16 | Counterfactual and predictive "would" is Hamm's wording; the supplement contrast removes a stated number if cut |
| 11 | Per-cell map not described in Methods | Fig S3 uses it; methods.tex has no description | Add a sentence, once Hamm confirms the wording |
| 12 | refs.bib:103 "branch dev"; refs.bib:111 "[CHECK]" | refs.bib | Needs a stable record (commit or tag) for the repository and for JaxFNE 0.5.8 |
| 13 | Handoff O1 to O5 | `docs/laminar_motif/HANDOFF_LANSA_MANUSCRIPT_2026-11-28.md` | Owner items, not touched |
| 14 | Effect intervals for T8 (C3) | `t8_summary.json` has per-seed values | The interval method needs a ruling; E1 and E1b use 95% t-intervals |
| 15 | Parentheses in running text (about 140 in results.tex) | results.tex | Dedicated pass |
| 16 | Full-draft fresh review (M5) | none this cycle | Scope needs Hamm; the critic here reviews the plan and the report only |
| 17 | `dev` and `main` | origin | Superseded 2026-11-28: `303cf0c` carried a "WIP (tier-0 pending)" commit (`20ff5e3`) and a gate-blocker note (`793f8f4`); both are now integrated. `dev` and `main` are at `8e16c84`; `main` moved there on Hamm's approval of that SHA |
| 18 | Scope of the ruling for the T8 reference records | `docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md:24` admits the `sw_n4000_dens_k1_kd1_sst15_*` T1 reference records; `:40` says the T8 records were not checked and are not covered by the ruling | Methods line 43 says T8 controls are outside the ruling, which matches. Whether the T8 reference numbers (results 243-260) may be cited as 0.5.9 is Hamm's call; item 1 covers the T1 conflict |
| 19 | theta = 90 degrees with no outcome in Results | results.tex:487-494 | Needs a result, not an edit; the Methods line for theta = 90 (methods.tex:298) has no matching Results sentence |
| 20 | M4 coverage: every source the text cites must be in the hash manifest, or the text must say it is unavailable | paper/jomission_lansa/quality_rubric.md:21; the manifest has 268 entries | Agent work, not an owner item: list the cited files and check each one against the manifest. Until then M4 is UNKNOWN |

## Review of v1 (agy neon, `gemini-4-neon-high`, read only, 2026-11-28)

The review returned REVISE with six majors. Each was checked against the repo:

| Major | Outcome |
|---|---|
| 1. M4 PASS unsupported | Confirmed in part: M4 needs every cited source hashed. Now UNKNOWN |
| 2. M1 and gate receipts absent from the repo | Confirmed. Receipt added (`lansa_score_cycle_gate_2026-11-28.md`) |
| 3. "selection run" has no definition | Wrong. `depth_placement.json:2` records the tag (item 3) |
| 4. No B = 1.41 run | Wrong. Three run records and verdicts exist (item 8) |
| 5. PASS caveat miscounts; literal rows PASS | Confirmed. Corrected above |
| 6. T8 controls lack discard_s | Wrong. `discard_s` 2.0 is on disk; removed from item 9 |

Minor findings also confirmed: the edit count (now seven and one, not five and one); `kd` is not "kernel density"; the
sha command path (now from the repo root); the plan's stale names (below); the item-5 line number.

Re-review of v2 (agy neon, read only, 2026-11-28): REVISE, two majors, both fixed in this version. (a) The OPEN-72
numbering did not match items 1-19 (item 17 and an M4 entry); fixed, and M4 is now item 20. (b) Item 18 said the
ruling does not cover the `sw_*` records; the ruling admits them (`:24`) and excludes the T8 records (`:40`); fixed.
The re-review also confirmed the p1 tag and literal counts, the B = 1.41 records, the selection-run tag and discard_s.
Its minor findings on the p1 line numbers were fixed in the p1 note and the report.

## Plan corrections

The plan still names `_temp_lansa_draft_v1_defects` and `aa868ca` in its scope and baseline sections; those names are
stale (the branch is deleted, the cycle runs on `_temp_lansa_score_2026-11-28`). The plan's open items are not in the
control stack as first written. This report now lists them: items 7 (discussion offset), 14 (T8 interval ruling), 16
(M5 scope) and 19 (theta = 90). `docs/OPEN.md` OPEN-72 points at this report's items.

## Not done

- Fig S1 PNG regeneration (item 2).
- Rescore by the rubric item set (the score stays UNKNOWN).
- M2 recheck of claims against verdicts.
- Full trace of discussion, methods, supplement and tables for M3.
- `project_check.py` run on this branch.
- Any push. The critic's review of this v2 comes first.

## Control stack

- `docs/OPEN.md`: rows OPEN-71 (handoff owner items O1 to O5) and OPEN-72 (this cycle's owner questions; see the
  report's items).
- `docs/laminar_motif/PLAN_LANSA_SCORE_2026-11-28.md`: the plan (v2) and the critic's round-1 note.
- `docs/receipts/lansa_score_cycle_gate_2026-11-28.md`: the gate receipt.
