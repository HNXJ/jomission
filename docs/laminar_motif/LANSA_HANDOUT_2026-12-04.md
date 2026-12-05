# LANSA manuscript handout (2026-12-04)

For the next session on the LANSA manuscript campaign (PREE+GDSS over the checklist). State is verified at
`dev` 028aa11 (pushed; `git ls-remote origin refs/heads/dev` = 028aa113…).

## Where things are

- Canonical checkout: `/mnt/d/repos/_jomission_clone_2` (`dev`). `/mnt/d/repos/jomission` is a different checkout
  (`_temp_e1b`); do not work there.
- Python: `/home/hamm/.venvs/jomission058/bin/python` (JaxFNE 0.5.8).
- Manuscript: `paper/jomission_lansa/` (main.tex, sections/*.tex). Plan and claim ids: `main.md`. Rubric:
  `quality_rubric.md` (M1-M5). Ledger: `CHECKLIST.md` (156 rows; Priority table lists every open S row).
- Owner items: `docs/laminar_motif/LANSA_OWNER_ITEMS_TRIAGE_2026-12-04.md` (O1-O21).
- Untracked `results/laminar_e2/t8a_*`, `t8b_*` files in the clone are not from this campaign; leave them.

## Owner orders in force (Hamm, 2026-12-04)

- Continue autonomous PREE+GDSS over the remaining scientific-defect (S) rows. Priority order: mechanistic
  consistency, quantitative provenance, mathematical correctness, literature grounding.
- Use Neon (agy `gemini-4-neon-high` via delegate-cli) and Sonnet (reviewer subagent) for independent review. Resolve
  shared defects once and propagate them to every affected row.
- Complete M3 coverage. The checklist mean is distinct from the authoritative rubric score; never report one as the
  other.
- Do not penalize legitimate scientific uncertainty. Do not require new simulations just to close a row.
- Abstract stays at or under 271 words (now 271). O7 is ruled: INCONCLUSIVE is retained, and the abstract sentence
  "Source attribution remains inconclusive; coherence is not excluded." is Hamm's wording; do not change it.
- Test 1 integration, O1 and O4 are accepted. Keep the limitation "a missing fast mode at M is not excluded".
- Standing: no publication, `main` push, release, altered acceptance or unapproved lineage execution. Scientific seals
  and consequential claim changes are Hamm's. Seal before running; no retuning; omission firewall.
- Manuscript rules: nothing untestable; at most one hedge; no repetition; methods in Methods; no cross-references.

## Done this session (commits on dev, all pushed)

| commit | rows closed | content |
|---|---|---|
| a6e7c25, a5eb2cf, f3595f6 | d-002, d-013, d-014, d-094, d-095, d-155, d-156 | O7 ruling; E1 counts provenance (receipt `docs/receipts/e1_counts_reread_2026-12-04.md`: 16/16 SHA OK, D22 rerun text-equal, E1b gate 3 15/15); excess-only E1 verdict recomputed with `scripts/e1_excess_only_verdict.py` (INCONCLUSIVE either reading, c3 undefined); E1b Methods paragraph split into three ≤300 words; Table 1 caption "bound" corrected to "Monte Carlo estimate"; supplement C35 |
| 83ae247, b2fa31e, 028aa11 | d-050, d-053, d-054, d-109, d-123 | O10: spectral-shift null names its search (0.725, 70, diagonal spectra of the selection run vs 0.720, 59, full cross-spectra); O13: 0.852 = rank-one grid, 0.853 = 48-start Nelder-Mead |

Reviews:
- a6e7c25 and 83ae247 each had Neon and Sonnet reviews (ACCEPT-WITH-FIXES).
- The a5eb2cf fixes were verified by Sonnet (8/8 PASS).
- The b2fa31e fixes are small wording changes taken from the 83ae247 reviews and were not re-reviewed (open item 1).

Evidence at 028aa11:
- M1 clean detached build at b2fa31e: 53 pages, SHA-256 a9a05aa0…ba622679, 0 errors, 0 warnings, 0 undefined,
  0 overfull, 11 underfull.
- `project_check --offline --no-tests` PROJECT_CHECK_PASS.
- tier-0: 269 passed.

Checklist: S 34, E 52, none 70; pending 86, done 70; mean 80.42 (checklist mean, not the rubric score).

## Open items for the next session

1. Have a non-writer reviewer read `git diff 83ae247 b2fa31e` (results.tex:500, methods.tex:408, CHECKLIST d-049/d-123).
2. Work the Priority table in `CHECKLIST.md` top down by score, skipping rows that need Hamm or a new simulation.
   Rows next in line that need no simulation:
   - d-043/d-042 (O6): count arm-outcome differences against `results/laminar_e2/t8b_summary.json` and name the set;
     needs d-038 (O15) first.
   - d-038 (O15): label T8 vs T8B values at results.tex ~327 and ~376; take host and JaxFNE commit from the run records.
   - d-143/d-083/d-145 (O12): the Q header is the PORT_SPEC weight in nS. Q = weight × τ (nS·ms) per methods.tex:84.
     Fix in `scripts/details_md_to_tex.py`, not by hand.
   - d-049 (O5): r_gamma naming in text, Table 7 and Methods.
   - d-063: relative-deficit inference repeated from Results in the Discussion.
   - d-004/d-006/d-061/d-073 (O19): "per abstract" claims about Mulvey 2024; the full text must be read.
3. These rows wait on Hamm or a sealed simulation; do not close them by editing:
   - d-012/d-015/d-093 (O20: E0 control on the sealed raster; the text label "pipeline only; controls not run" is
     allowed now);
   - Test 2-5 rows (d-045, d-097, d-102, d-027-d-029);
   - d-121 family (T8 control-arm records);
   - d-125/d-099 (density `.mat` access).
4. These were found but not fixed:
   - `paper/jomission_lansa/data/code_provenance.tsv` row ids diverge from supplement Table S7. For example, tsv C34
     is `e2_ladder_rule.py` but S7 C34 is `t8_paired_intervals.py`, and tsv C46 is `t8_paired_intervals.py`.
   - The E1 Methods paragraph (methods.tex:141-147, d-094) is 362 words. No row condition limits it; only d-095 had
     a 300-word limit.

## Procedure that worked

- Edit, then update the checklist with a JSON spec through a ck_update script. The copy in the old scratchpad is
  ephemeral; if it is gone, edit CHECKLIST.md by hand. The counts block must reconcile: the dispositions sum to the
  row count, and the mean is taken over the table scores.
- Commit exact paths, then run the quick gate.
- Run Neon and Sonnet reviews in parallel, using one packet that lists the sources to recompute from.
- Apply the verified findings.
- Do the M1 clean build in a detached worktree (`git worktree add --detach /mnt/d/repos/__jomission_clone_2_m1 <sha>`,
  `latexmk -pdf`, then count errors, overfull boxes and the SHA), and record it in the CHECKLIST header.
- Run the gate and tier-0, push `dev`, and confirm with ls-remote.
- Hooks block heredocs, `python -c`, `sed -i` and `--help`. Write scripts and commit messages to files.
