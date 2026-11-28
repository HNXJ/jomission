# LANSA manuscript score cycle, 2026-11-28: report

Plan: `docs/laminar_motif/PLAN_LANSA_SCORE_2026-11-28.md` (v2, after the critic's round-1 review). Branch
`_temp_lansa_score_2026-11-28`, cut from `dev` at `303cf0c`. The old branch `_temp_lansa_draft_v1_defects` is deleted
on origin (merged into dev by another session; not touched here). `main` is at `ec21df7` and is not touched.

## Result

- Rubric score: UNKNOWN. Not recomputed this cycle. Gates M2, M3 and M5 are UNKNOWN, so the cap is 89. Last recorded
  score was 36/100 at `2cb020f`, from reviewers' item counts.
- Gates at the final commit: M1 PASS (final pass 0 errors, 0 undefined, 0 LaTeX warnings, 37 pages). M4 PASS (268 OK).
  M2, M3, M5 UNKNOWN.
- Five text fixes and one citation were made and checked. Several owner decisions are open; they are listed below and
  are not made.

## Commits (this cycle, on top of `303cf0c`)

| Commit | Lane | What |
|---|---|---|
| `d4419ab` | B | discussion.tex: sigma = 0.15 stated for the gamma range; comma splice; "would fit" to "is consistent with"; supplement.tex: the ladder caption says the scores use the summed-over-cells map |
| `3a7dcc2` | C | methods.tex: metrics (1 ms bins, NW = 2, three tapers, sum over E cells) and the band names image and manuscript |
| `a785f7f` | A1b | receipt: trace of results.tex lines 319-518 |
| `8bdcbfd` | A1a | receipt: trace of results.tex lines 1-318 |
| `258a6aa` | A2 | results.tex: grammar at line 22; Fig S3 citation at line 200; receipt: claim rewrites as proposals, not applied |

Plus this report and the control stack rows (next commit).

## Gate (dispatcher, at `258a6aa`)

| Check | Result |
|---|---|
| `latexmk -pdf`, final pass | rc 0; 0 errors, 0 undefined, 0 LaTeX warnings; 37 pages |
| `sha256sum -c data/sources_sha256.txt` | 268 OK |
| `python3 scripts/check_confirmed_runs.py` | rc 0 |
| `results.tex` line 480 md5 | `40e9cfb5a966eaca45af211f0538abc3` (unchanged) |
| `project_check.py` | not run (needs the venv; the handoff asks for it before a push) |

## Trace receipts (M3 partial)

- `docs/receipts/lansa_trace_results_p1_2026-11-28.md`: lines 1-318. 697 rows: PASS 606, DEFECT 0, UNKNOWN 91; 24 gaps.
- `docs/receipts/lansa_trace_results_p2_2026-11-28.md`: lines 319-518. 459 rows: PASS 442, DEFECT 0, UNKNOWN 17.

Caveat on the PASS count: about 36 PASS rows in p1 check a verdict tag label, not a result, and about 35 are literal
constants that the packet asked to mark UNKNOWN. Read those as "matches the named label", not as a result check. The
text of discussion, methods, supplement and tables is not traced, so M3 stays UNKNOWN.

## Open items for Hamm

| # | Item | Where | Why it is open |
|---|---|---|---|
| 1 | JaxFNE 2026-11-25 ruling not stated in Methods | methods.tex:43 | Methods says T1 axes 1-2 are 0.5.8. The ruling (`docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md` section 3) says the axis-1 reference level mixes 0.5.9 (seed 1) and 0.5.8 (seeds 2-3). Both sides stand in the repo; the sentence is held out |
| 2 | Fig S1 PNG: "(kd: agent choice)" and the details filename | results/viz/paper_w3/...V0_architecture.png; generator scripts/e2_paper_block.py:38, :416 | The label discloses that the kernel density was chosen by the agent. Removing it hides that fact, so the replacement wording is Hamm's. The table `tables/...details.tex` has the same label 24 times and is under O1 |
| 3 | Which run "selection run" names | results.tex:478; discussion.tex:49; introduction.tex:46; abstract.tex:2 (owner) | No definition in the repo. A1b notes the 59-of-1330 placement set is not stored |
| 4 | SST or SOM as the one term for the cell class | methods.tex lines 88, 271-272, 283-287; results.tex:67; figure labels say SOM | Naming is a ruling. Recommendation: SST for the model class everywhere, a one-line note for the SOM label |
| 5 | "relative power" at results.tex:327 | Methods (per-frequency maximum over contacts) against an inline unit-share reading | Two readings; the atlas colourbar matches Methods. Not changed |
| 6 | "87-100% of frequencies" at results.tex:328, 333 | no tracked source (no dominance field in t8_summary.json) | Source or cut |
| 7 | Claim rewrites: results.tex:131-132, 333-334, 398 | `docs/receipts/lansa_claim_proposals_2026-11-28.md` | Two alternatives each; not applied |
| 8 | r_ab 0.32-0.47 attributed to B = 1.41 and 21 ms | results.tex:177-178 | The record `t1_kd_n4000_selection.json` has winner 1.41, but the worker reported no B = 1.41 run; authors say which record stands |
| 9 | CSD values at lines 494-510, 1-150 Hz spectra at 328, "1 s rasters" at 360, 0.828 at 431, "highest of 59" at 478, "2 s discarded" at 357 and 438 | p2 receipt OPEN rows | No output on disk for several; wording needs a record |
| 10 | Unasked contrasts and hedges | methods.tex:78 ("would oscillate"), :125 ("would not"); discussion.tex:33-34; introduction.tex:16, :18; supplement.tex:15-16 | Counterfactual and predictive "would" is Hamm's wording; the supplement contrast removes a stated number if cut |
| 11 | Per-cell map not described in Methods | Fig S3 uses it; methods.tex has no description | Add a sentence, once Hamm confirms the wording |
| 12 | refs.bib:103 "branch dev"; refs.bib:111 "[CHECK]" | refs.bib | Needs a stable record (commit or tag) for the repository and for JaxFNE 0.5.8 |
| 13 | Handoff O1 to O5 | `docs/laminar_motif/HANDOFF_LANSA_MANUSCRIPT_2026-11-28.md` | Owner items, not touched |
| 14 | Effect intervals for T8 (C3) | t8_summary.json has per-seed values | The interval method needs a ruling; E1 and E1b use 95% t-intervals |
| 15 | Parentheses in running text (about 140 in results.tex) | results.tex | Dedicated pass |
| 16 | Full-draft fresh review (M5) | none this cycle | Scope needs Hamm; the critic here reviews the plan and the report only |
| 17 | `dev` and `main` | origin | `dev` at `303cf0c` carries a "WIP (tier-0 pending)" commit (`20ff5e3`) and a gate-blocker note (`793f8f4`); `main` needs the SHA Hamm names |

## Not done

- Fig S1 PNG regeneration (item 2 above).
- Rescore by the rubric item set.
- M2 recheck of claims against verdicts.
- Full trace of discussion, methods, supplement and tables for M3.
- `project_check.py` run on this branch.
- Any push. The branch is not pushed yet; the critic review comes first.

## Control stack

- `docs/OPEN.md`: rows OPEN-71 (handoff owner items O1 to O5) and OPEN-72 (this cycle's owner questions, items 1 to 12
  above).
- `docs/laminar_motif/PLAN_LANSA_SCORE_2026-11-28.md`: the plan (v2) and the critic's round-1 note.
