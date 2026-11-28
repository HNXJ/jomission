# LANSA manuscript: score cycle plan (v2, after critic review R1), 2026-11-28

Scope: `paper/jomission_lansa/` on `_temp_lansa_draft_v1_defects`, baseline `aa868ca`. Goal: raise the score under
`paper/jomission_lansa/quality_rubric.md`. The rubric, its weights and its gates do not change here.

## Excluded (owner-held or not agent work this cycle)

- `abstract.tex`, all of it: wording, the E1 sentence, length (262 against 250), "placed alpha-beta at 0.32-0.47" with
  no metric or seed set, and the `"selection run"` term at `abstract.tex:2`.
- Handoff O1 to O5 (`docs/laminar_motif/HANDOFF_LANSA_MANUSCRIPT_2026-11-28.md`). `results.tex:480` (O5) is untouched.
- `tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex`: generated, "do not edit by hand"; its `"agent choice"` label
  (24 hits) and its notes line (O1) are owner items.
- `refs.bib:103` (`branch dev`) and `refs.bib:111` (`[CHECK]`, no record for JaxFNE 0.5.8): owner, needs a citable record.
- Claim strength. Rewrites of `results.tex:131-132` ("does not depend on sigma"), `results.tex:333-334` ("all low
  frequencies", unhedged mechanism), `results.tex:398` ("any inter-unit coherence"), `discussion.tex:49-50` (offset 0.5
  omitted): proposals only, in a receipt file; Hamm decides the wording.
- `results.tex:487-494` (theta = 90 degrees with no outcome): needs a result, not an edit.
- SST and SOM naming (see the table): one term, Hamm's ruling.
- The stage-10 lock, the C1 to C7 rulings.

## Baseline (observed at aa868ca, 2026-11-28)

| Gate | State | Evidence |
|---|---|---|
| M1 build | PASS on the final pass: 0 errors, 0 undefined references or citations, 0 LaTeX warnings, 37 pages | `latexmk -pdf` rc 0 in a scratch outdir. In `main.log` of the final pass the only "warning" substring is `infwarerr` (an info line). Earlier passes print undefined references as normal multi-pass output |
| M2 claims within verdicts | UNKNOWN | not rechecked at aa868ca |
| M3 every number traced | UNKNOWN | last trace (1057 rows) at d289583 is stale; this cycle traces `results.tex` only |
| M4 cited sources hashed | PASS | `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt`: 268 OK, after `git lfs pull` |
| M5 fresh skeptical review | UNKNOWN | the round-11 review is not in the repo; the critic in this cycle reviews the plan and the report, not the full draft |

Cap while M2, M3 or M5 is UNKNOWN: 89 (the M3 and M5 caps apply, per the rubric's "UNKNOWN caps at 89").

Last recorded score: 36/100 at `2cb020f` (C1 10.9, C2 6.7, C3 3.0, C4 4.0, C5 6.4, C6 1.9, C7 2.0, C8 1.1), from
reviewers' item counts. The item set was not frozen and later commits changed the text. The current score is UNKNOWN
until the end-of-cycle rescore (T6), which uses the same item check and reports coverage.

## Item status at aa868ca (checked by reading the file, not from the previous report)

| Item | Criterion | Status | Evidence |
|---|---|---|---|
| Gamma range, discussion vs results | C5 | CLOSED, no edit | `discussion.tex:4` gives 0.19-0.31 and the reference alone 0.23-0.26; `results.tex:102` gives the same reference range |
| CSD parameters, AMPA placement, trigger rule | C7 | CLOSED, no edit | `methods.tex:134-140` state sigma_e, lateral distance, offsets, band-pass and the trigger rule |
| C15 and C16 commit hashes | C4 | CLOSED, no edit | `supplement.tex:120-121` carry `(12fc805)` |
| Fig S1 cited in main text | C6 | CLOSED, no edit | `results.tex:99` cites `fig:s-reference` |
| Fig S3 cited in main text | C6 | OPEN, lane A2 | `fig:s-ladder` appears only at `supplement.tex:54` (its label) |
| Fig S1 image internal text | C6 | OPEN, lane D | viewed `results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_V0_architecture.png`: shows "(kd: agent choice)" and "sw_n4000_dens_k1_kd1_sst15_s1_T8_details.md". Generator `scripts/e2_paper_block.py:38` (AGENT label) and `:416` (filename line). Manifest line `sources_sha256.txt:131` |
| SST and SOM naming | C5, C7 | OPEN, Hamm | CSD placement says SOM (`methods.tex:134`); the model class is SST in `methods.tex:88,271-272,283-287` and `results.tex:67`. The critic proposed SST to SOM at those lines; not applied, because the model and code use SST. Recommendation for Hamm: SST for the model class everywhere, one note mapping the figure label |
| "image 10-30 Hz" and "manuscript 8-30 Hz" bands undefined | C7 | OPEN, lane C | `methods.tex:193-196` |
| JaxFNE family ruling 2026-11-25 absent from Methods | C4 | OPEN, lane C | `methods.tex:43`; the ruling's scope is in `docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md` (linked from `docs/OPEN.md` row 8) |
| Hedge "would fit" | C8 | OPEN, lane B | `discussion.tex:62` |
| Comma splice "band, These" | C8 | OPEN, lane B | `discussion.tex:25-26` |
| Garbled clause | C8 | OPEN, lane A2 | `results.tex:21-22` |
| "selection run" undefined | C5 | OPEN, lanes B and A2 | `discussion.tex:49`, `introduction.tex:46`, `results.tex:478` |
| sigma = 0.15 missing from the gamma sentence | C5 | OPEN, lane B | `discussion.tex:4`: add only if the source confirms the range is at sigma = 0.15 |
| Per-cell map not the scored quantity | C5 | OPEN, lane B | `supplement.tex:46-48` |
| Multitaper and per-cell map in Methods | C7 | OPEN, lane C | `methods.tex:149-151` |
| Relative-power term overloaded | C5 | OPEN, lane A2 | `results.tex:327` |
| Traces of every number in Results | C1 | OPEN, lanes A1a and A1b | M3 |
| Effect sizes with intervals (T8) | C3 | NOT THIS CYCLE | `t8_summary.json` has the per-seed values; the interval method needs Hamm's ruling (E1 and E1b use 95% t-intervals, `results.tex:55-68`) |
| Parentheses in running text (about 140 in `results.tex`) | C8 | NOT THIS CYCLE | house rule (handoff); a dedicated pass |
| Full-draft M5 review | M5 | NOT THIS CYCLE | scope needs Hamm |

## Lanes

Each lane owns disjoint files, works in its own clone, and does not commit. The dispatcher applies the diffs,
commits exact paths and runs the gate.

Batch 1 (parallel, 4 actors):

- **A1a** (read only, writes one receipt): trace every number in `results.tex` lines 1-318 to a source file and key.
  Output `docs/receipts/lansa_trace_results_p1_2026-11-28.md`: one row per number with location, value as written,
  source path and key, recomputed value, verdict PASS, DEFECT or UNKNOWN.
- **A1b** (read only, writes one receipt): the same for lines 319-518, which hold the T8 tables, the geometry and the CSD.
  Output `docs/receipts/lansa_trace_results_p2_2026-11-28.md`.
- **B** (`introduction.tex`, `discussion.tex`, `supplement.tex` only): the items marked lane B above.
- **C** (`methods.tex`, and `refs.bib` for reading only): the items marked lane C above, plus the family ruling.

Batch 2 (after batch 1 integrates, 2 actors):

- **A2** (`results.tex` only, not line 480): apply the DEFECT rows of A1a and A1b whose fix is mechanical and keeps the
  claim's strength; add the Fig S3 citation; fix the garbled clause at lines 21-22; define "selection run" at line 478;
  fix the relative-power term at line 327 if its meaning is in the figure or Methods; write the claim rewrites to
  `docs/receipts/lansa_claim_proposals_2026-11-28.md` and apply none of them.
- **D** (generator and one PNG): change the AGENT label and the filename line in `scripts/e2_paper_block.py`, regenerate
  only `sw_n4000_dens_k1_kd1_sst15_s1_T8_V0_architecture.png`, and update `sources_sha256.txt:131`. Stop and report
  if the generator's inputs are not tracked in the repo. Do not regenerate the tables.

## Gate (dispatcher, after each batch, in `/home/hamm/workspace/dev/jomission-lansa`)

1. `git lfs pull`, then `latexmk -pdf -interaction=nonstopmode` in `paper/jomission_lansa`. Final pass: 0 errors,
   0 undefined references or citations, 0 LaTeX warnings (the `infwarerr` info line does not count).
2. `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt`: 268 OK.
3. `python3 scripts/check_confirmed_runs.py`: rc 0 (stdlib only, no venv needed).
4. `git diff --stat`: only the lane files. `git diff` of `results.tex` line 480 must be empty.
5. `project_check.py`: not run this cycle (needs the venv; the handoff asks for it before a push). Reported as not run.

## Report, critic, push

- Report: `docs/receipts/lansa_score_cycle_2026-11-28.md`: this plan, per-lane results with their commands and
  evidence, the gate output, the trace files, the open rows, the rescore (T6) with coverage and caps.
- Critic (agy, `gemini-4-neon-high`, read mode): reviews the report and the diff. Its findings are hypotheses until
  checked. Push only after the critic reports no major finding, to `_temp_lansa_draft_v1_defects` (never `main`).

## Control stack updates

- `docs/OPEN.md`: a row for the handoff owner items O1 to O5 (cross-referencing the handoff), and a row for the
  open items in this plan that need Hamm (SST naming, claim rewrites, theta = 90, refs.bib 103 and 111, the
  `"agent choice"` tables under O1, the T8 interval ruling, the M5 scope).
- `manifests/todo.json`: unchanged. The cycle lives in the receipt and `docs/OPEN.md`.
- `paper/jomission_lansa/quality_rubric.md`: unchanged.

## Note on the critic's R1 (received 2026-11-28, 250 s, `gemini-4-neon-high`)

Accepted: prune the closed items; split Lane A into A1a, A1b and A2; move the Fig S3 citation to A2; move the
`tables/` work out of C; the C6-1 PNG as lane D; `check_confirmed_runs.py` is stdlib only; the M1 warning rule; the
claim-calibration items get proposals, not edits; the `T5` label collided with `methods.tex:293`, so the rescore is T6.
Not accepted: the SST to SOM rewrite at `methods.tex:88,271-272,283-287` and `results.tex:67` (the model class is SST);
the critic's reading that the Fig S1 PNG text is confirmed was checked by viewing the file and is confirmed.

## Disclosure: commit order (added after independent review, REVISE D1)

This plan first committed at `a68be53` (15:08). The lane edits `d4419ab` (14:40) and `3a7dcc2` (14:42), and the trace receipts `a785f7f` (14:53) and `8bdcbfd` (15:00), were committed before it. The scopes and gate criteria above were therefore written after the work they govern. The independent reviewer checked that the rubric and its gates were not changed on this branch: the rubric commit is `6f0e51c` (2026-11-19), which predates all of this work. No threshold on this branch is changed after a result that it classifies.
