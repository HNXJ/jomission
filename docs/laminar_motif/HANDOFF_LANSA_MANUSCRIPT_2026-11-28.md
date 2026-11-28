# LANSA manuscript handover, 2026-11-28

From: the LANSA manuscript session (jxm-dev). To: main-jxm.

## Where the state lives

- Repo: `HNXJ/jomission` on GitHub. Branch `_temp_lansa_draft_v1_defects`. Last manuscript commit before this note: `70b6211`. This note is the handover point; its commit is the newest on the branch.
- Manuscript: `paper/jomission_lansa/` (build from `main.tex` with latexmk).
- Manifest: `paper/jomission_lansa/data/sources_sha256.txt`, 268 lines.
- Provenance record for the sample run: `paper/jomission_lansa/data/PROVENANCE_sw_n4000_dens_k1_kd1_sst15_s1_T8.md`.
- Storage: 27 E1b count arrays and the sample `.npz` are stored with Git LFS. Run `git lfs pull` after a clone.
- Session scratch (not durable, do not rely on it): the session scratchpad holds evidence files, review packets and reproduction folders. Everything the manuscript depends on is in the branch or in the provenance record.
- Parent working tree `/mnt/d/cowork/jomission`: holds other agents' uncommitted changes. Do not stage, restore or commit there. Its checkpoint branch `_temp_checkpoint_2026-11-11` still tracks the rejected RWS JSON (blob `e3a7b697`). The fix exists only on this branch.

## Done

- RWS constants: Mazzoni et al. 2015 gives τ_AMPA = 6 ms and α = 1.65 for its RWS proxy (Eq. 4; α is the average of the per-depth WS optima). Checked by two independent reads of the PMC full text. Methods line 110 and the table rows match.
- Conflicting details JSON: candidate A (`9b4f66ec…`) restored at the manifest path. The 536c401 producer and the 21b2697 producer were re-run and reproduce A and C byte for byte. Rejected bytes stay in git history.
- Storage: 27 E1b count arrays and the sample `.npz` in LFS. A fresh clone with `git lfs pull` gives 268 OK on the manifest.
- Record-tracking claims in the supplement caption and Methods rewritten to the git check. Counts 267 → 268 in three places (methods.tex:54, methods.tex:331, supplement.tex:139).
- Data-availability paragraph (backmatter.tex:2) rewritten to the fresh-clone result. Owner confirmed the wording and the branch as storage location (2026-11-28).
- Reviews: e4e6a8a and bff6f62 REVISE, both majors fixed in 8a15d51; re-review of 8a15d51 found no majors; minor M1 fixed in 70b6211.

## Checks to rerun before any push

```bash
# in a fresh clone of the branch
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch -b _temp_lansa_draft_v1_defects git@github.com:HNXJ/jomission.git
cd jomission && git lfs pull
sha256sum -c paper/jomission_lansa/data/sources_sha256.txt | awk -F': ' '{print $NF}' | sort | uniq -c   # expect 268 OK
cd paper/jomission_lansa && latexmk -pdf -interaction=nonstopmode -outdir=/tmp/build main.tex            # expect 0 errors, 0 undefined
cd ../.. && python scripts/check_confirmed_runs.py                                                       # expect rc 0
```

`python scripts/project_check.py` (AGENTS.md startup gate) was run on 2026-11-28 in an isolated venv with jaxfne 0.5.8 and this clone installed editable. Six of seven checks pass. The tier-0 suite has one failure, `tests/test_harness_guards.py::test_results_coverage_registered`, which passes on `dev` at `ec21df7`. See the seal status below.

## Open, owner-held

| ID | Item |
|---|---|
| O1 | The producer at 21b2697 writes JSON `b57ef68d…`, not the manifest JSON `9b4f66ec…`. The notes line differs: the manifest record predates the 2026-11-24 owner ruling on the JaxFNE minimum version. Keep A, or update the manifest and table to C. |
| O2 | The sample `.npz` was not regenerated. Regeneration needs JaxFNE 0.5.9 and runner `5992eb7`. The original run host was a Mac. |
| O3 | Stable archive, DOI and access terms for the repository files. The branch is temporary and can be deleted. |
| O4 | `backmatter.tex` `[MISSING]` markers: LANSA acquisition, jomission release archive and DOI, acknowledgements, author contributions (CRediT), competing interests, funding, AI-tools statement. |
| O5 | `results.tex:480` source comment calls `depth_placement.json` untracked. It is tracked (R9). |

## Known open items from the round-11 review (owner decisions unless noted)

- Abstract: "without shifting single bands" against the r_ab and r_gm sign changes in results.tex (owner).
- Abstract length: 262 words against 250 (owner).
- Abstract: "placed alpha-beta at 0.32-0.47" without metric or seed set (owner).
- K2 not run. The +0.095 erratum is pending. Seal status conflict open.
- JaxFNE `[CHECK]` in refs.bib. Smoke-run rate conflict with `docs/laminar_motif/FINDINGS_2026-11-10.md:166`.
- Run label in `scripts/run_e2_stack.py:119`. Methods 42-43 0.5.8/0.5.9 wording.
- About 140 parentheses in running text in results.tex (separate pass).
- `supplement.tex:52` S peak frequencies 8, 31, 43 Hz; check against R4 record.
- `results.tex:327` "relative power".
- Minor: results.tex:131 "does not depend on sigma" against the tab:sigma range; abstract.tex:2 and discussion.tex:53 "0.19-0.31" without kernel width; "selection run" undefined; results.tex:333 "deep dominance at all low frequencies" against 87-100%; results.tex:333-334 unhedged mechanism; introduction.tex:47-48 against discussion.tex:95-96; results.tex:21-22 garbled clause; discussion.tex:74-75 comma splice; theta = 90 degrees with no outcome in Results; Methods scorer paragraph lacks multitaper detail; discussion.tex:49-50 confound evidence cites only offsets where r_proto did not rise; results.tex:275 "lowered r_gm to 0.50" against 0.54; results.tex:398 "any inter-unit coherence" against cross terms of 0-12%; supplement ladder caption does not say the per-cell map is not the scored quantity; whether Methods describes the per-cell (divided) map (rounds 8-10 rated it minor).

## Rules that still apply

- Do not edit owner-held wording or decisions (O1 to O4) without the owner.
- Commit exact paths. Push only `_temp_*` branches; never `main`. No force push.
- Hedge only with "consistent with" (house ruling 2026-11-12). No parentheses in running manuscript text.

## Seal status (2026-11-28)

Target, Hamm 2026-11-28: a perfect seal leaves three branches, `main` == `dev`, `gh-pages` if it exists, and nothing else. Every other branch is merged into `dev` and deleted.

- Now: `dev` == `main` == `ec21df7` on GitHub. `gh-pages` is not on the remote.
- LANSA branch `aa868ca`: 27 commits ahead of `dev`, 0 behind. A fast-forward to `dev` is clean.
- Blocker for `dev`: 198 tracked result JSONs are neither in `manifests/sealed_artifacts.json` nor named in `manifests/lineage_registry.json`. 175 are under `results/laminar_e2`, 23 under `results/viz`. The rule is `jomission/harness/validate.py`, function `results_coverage`. The tier-0 test passes on `dev` and fails on this branch. Owner decision: register the files, change the rule, or keep the records off the tracked tree. An agent does not weaken the gate.
- Other remote branches, none merged into `dev`, with their unique commits: `_temp_apply_skills` 1, `_temp_checkpoint_2026-11-11` 3, `_temp_jomission_v2_crosswalk` 2, `_temp_lane_b_hygiene` 2, `_temp_lansa_r2_scored_20261126` 9, `_temp_plasticity_boat` 1, `_temp_subprojects_handoff` 6. These are other sessions' work. Each needs its own review and gates before it can merge.
- Next check, in order: the owner decision above; then the tier-0 suite run through the background suite lock; then the fast-forward of `dev` to the LANSA SHA; then `main` to the SHA Hamm names, since approvals are per SHA; then deletion of merged temporary branches.

- Tier-0 suite on 20ff5e3: 261 passed, rc 0, run in the background with the suite lock.
- Independent review of 20ff5e3 (registry change): ACCEPT. Lineages (35) and sealed artifacts unchanged. Records are not read as lineages. Minor note: the records' first_tracked_commit values are branch-specific, so a rebase would break them.
- Known weakness, recorded by the reviewer: results_coverage matches paths as substrings of the dumped registry, so the gate checks that a path is named, not that a record is intended.
- Integration: this note's commit is the LANSA tip fast-forwarded to dev. The commit 20ff5e3 subject begins WIP (it predates the suite result); it stays in history, because rewriting it would be a force push.
- After integration, main is still at ec21df7 and needs the SHA Hamm names. The other seven branches remain unmerged.
