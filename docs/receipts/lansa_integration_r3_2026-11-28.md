# LANSA integration r3: merge origin/dev, T8 import, verification, 2026-11-28

Branch `_temp_lansa_score_2026-11-28`. Commits: `465149d` (OPEN-73 import), `ed387a3` (merge of `origin/dev` and reconciliation). Pushed; remote equals local `ed387a3` (`git ls-remote`). `dev` is `5ccf779` and `main` is `baeda24`; this pass advanced neither. Rubric score stays UNKNOWN (cap 89): M2 to M5 are not checked.

## Rulings and status

| Ruling | Status | Evidence |
|---|---|---|
| Controlled reconciliation, not regeneration | Done for the merge; OPEN-74 partly pending | `ed387a3`; no generator or record was regenerated in this pass |
| OPEN-73: import, then verify | Done (import and check). Claim acceptance left to the owner | see the OPEN-73 section below |
| Merge origin/dev into the temp branch after inspecting 62bb69a, c0ee089, baeda24 | Done. Merge automatic, no conflicts | see Merge below |
| Remove "highest of the 59" unless established | Removed: dev's wording kept. The code establishes it (see below); the owner may restore it | `results.tex:478`, `discussion.tex:49` |
| Retain the sigma range supported by the readout records | Retained, checked | see Sigma range below |
| Advance dev only after all mandatory gates pass | Not done: M2 to M5 open, project_check fails for environment reasons (see Gates) | |

## Inspection of origin/dev (before the merge)

| Commit | Content | Check |
|---|---|---|
| 62bb69a | Discussion line 46 and results lines 128, 478: sigma sentence and depth sentence | sigma numbers and 0.720 checked against records (below) |
| c0ee089 | Plan and score-cycle receipt, text only: disclosure of commit order; the dev SHA is superseded | no number or claim changed |
| baeda24 | Merge with the other lanes (20 files vs 62bb69a, mostly lanes outside LANSA) and one manual repair in `discussion.tex:49` that drops "highest of the 59" | the manual hunk is the only paper hunk that differs from both parents |

## Sigma range (62bb69a claim)

`paper/jomission_lansa/data/readout_sensitivity.json`: 12 runs, `sigma` keys 0.10, 0.15, 0.20, 0.25.

| sigma | min mid-depth gamma | max | text |
|---|---|---|---|
| 0.10 | 0.1048 | 0.1905 | "0.10-0.19" |
| 0.25 | 0.4445 | 0.6201 | "0.44-0.62" |

Observed mid-depth gamma (`observed_mid_gamma`) 0.8480, text "0.85". Status: observed.

## Depth placement (0.720 and "59 of 1,330")

`results/laminar_e2/depth_placement.json`, tag `sw_n4000_dens_k1_kd1_sst15_s1_T8` (commit 5992eb7, unsealed):
`n_placements` 1330; `n_r_ab_and_r_gm_ge_0p6` 59; `selected` r_proto 0.71969 at depths (-0.25, -0.05, 0.20).

`scripts/e2_depth_placement.py` `select()` returns the maximum r_proto over the placements with `r_ab >= R_MIN` and `r_gm >= R_MIN` (`R_MIN = 0.6`, `scripts/e2_scorer.py:38`); the count uses the same condition. So "highest of the 59" is the code's rule. The record does not store the 59 rows, so the maximum was not re-derived from rows. `best.r_proto` over all 1,330 placements is 0.7244, a placement that fails one threshold.

Decision: dev's wording is kept ("0.720 at the selected depths, out of 1,330 placements, 59 of which met both band thresholds"). The superlative can be restored with this citation if the owner rules that the code's rule is enough.

## OPEN-73: T8 reference evidence

- Imported in `465149d`: `t8_ref_n4000_s{1,2,3}_T8.{json,log,npz}`, `lfs_n4000_s{2,3}_T8.npz`. npz via LFS (`.gitattributes`); `.gitignore` ignores `*.npz`, so the five are force-added as the existing `sw` npz was.
- Hashes equal the cowork originals (checked after copy).
- Byte identity: `t8_ref` s1 = `sw_n4000_dens_k1_kd1_sst15_s1_T8.npz` (sha256 b46bffb7...); s2 = `lfs_n4000_s2_T8.npz` (6761f9f8...); s3 = `lfs_n4000_s3_T8.npz` (be030b16...).
- The two runs are separate executions, not a copy: wall time `simulate` 279 s (t8_ref s2) against 1518 s (lfs s2); the event record's jaxfne file is a different install path; the event record has `git_dirty` true.
- The records' `edge_delivery` is `event` for `t8_ref`. jomission `2afef4da` `scripts/run_e2_stack.py:122` writes `os.environ.get("JAXFNE_EDGE_DELIVERY") or "default"`, so the field is the requested mode, not the realized one. JaxFNE 351f6048 `jaxfne/_model_simulate.py:99-103` raises if event delivery is requested on any route other than the serial simulate route, so an unrealized event run fails rather than falling back.
- Clean clone: `git clone` of the temp branch, `git lfs pull`, then `scripts/e2_t8_engine_check.py OUT data`: 22 of 22 equal for each of seeds 1, 2, 3; rc 0; output identical (`jq -S`) to `paper/jomission_lansa/data/t8_engine_check.json`.
- Not established: the realized route (not stored); the four T8 control arms' delivery (UNKNOWN); a second run of the event arms (one cowork run per arm).
- Methods: lines 62 and 301 cite the records in `results/laminar_e2` instead of the cowork tree; the claim is kept, qualified as requested mode and guarded by JaxFNE. Owner decision: accept or reject (OPEN-73 row).

## Merge

`git merge --no-ff origin/dev` (5ccf779): automatic, no conflicts in any file. Dev's paper changes since the merge base f8af488 are 2 lines in discussion and 3 in results (62bb69a and the baeda24 repair; 5 insertions and 5 deletions in all), so dev already contained the round-1 paper edits of f8af488. f8af488 is an ancestor of both `origin/dev` and `origin/main`. Round 1 (`docs/receipts/lansa_disposition_2026-11-28.md`) said not to merge into dev; that is not something this pass can undo.

## Gates on `ed387a3`

| Check | Result |
|---|---|
| `latexmk -pdf -interaction=nonstopmode -outdir=<scratch>/build-m1 main.tex` in `paper/jomission_lansa` | rc 0; `^!` 0; undefined 0; LaTeX and package warnings 0; 37 pages |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` from repo root | 268 OK (no entry changed in this pass) |
| `python3 scripts/check_confirmed_runs.py` | rc 0 |
| `results.tex` line 480 md5 | `40e9cfb5a966eaca45af211f0538abc3`, unchanged; 518 lines |
| "SOM" and "domina" in `sections/*.tex` | 0 and 0 |
| Engine check from a clean clone | 22/22 per seed; identical to the committed file |
| `project_check.py` | not re-run at `ed387a3` in this pass (see the final section) |

Line 480 carries the comment "depth_placement.json (untracked, exploratory)". The file is tracked on dev and on this branch. The line is owner-held (md5 fixed), so it is left unchanged; OPEN-71 O5 already records it.

## Findings for the owner

| # | Finding | Evidence | Action |
|---|---|---|---|
| F1 | `origin/main` moved from `8e16c84` to `baeda24` in the same fetch that moved `origin/dev` to `5ccf779`. Local reflog: `origin/main` at 17:46:06 2026-11-28 | `git reflog show origin/main` | owner: was this push to main authorized? Not verified here |
| F2 | f8af488 (round-1 paper rewrites) is an ancestor of `origin/dev` and `origin/main` | `git merge-base --is-ancestor` | owner: accept the content on dev and main, or revert it |
| F3 | The seal commit `5ccf779` is docs only (`docs/HANDOFF_2026-11-28.md`, `HANDOFF_CURRENT.md`, `receipts/seal_2026-11-28.md`); the seal note (relayed in chat) says its reviewer checked the handout's SHAs; not re-verified here, and it did not cover the LANSA science on dev | `git show --stat 5ccf779` | none |
| F4 | The "highest of the 59" superlative is the code's rule; the 59 rows are not stored | above | owner: restore or keep removed |

## OPEN-74: facts (no label, table or PNG changed)

| Question | Result | Evidence | Status |
|---|---|---|---|
| Authority sentence | Generator (`scripts/e2_paper_block.py:270-271`) and the manuscript table (`paper/jomission_lansa/tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex:184`) read: "Owner ruling 2026-11-24: 0.5.8 is the minimum admissible version; this run is outside E0 and E1b and is not covered by that ruling." The committed details JSON (`results/viz/paper_w3/..._details.json:79`) keeps the older "PLAN_LANSA_E2.md section 0 and OPEN-37" wording; no tracked script writes it. The sentence matches the 2026-11-24 ruling text. The 2026-11-25 ruling (`docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md` §2, §3) admits the `sw_n4000_dens_k1_kd1_sst15_*` records as the T1 reference level (0.5.9) and says "T8 records were not checked and are not covered by this ruling". The sw record is T8-tagged. | observed (quotes); conflict between the two rulings | owner |
| RWS delay 6 ms, alpha 1.65 | Constants at `scripts/e2_motif_figure.py:49`, commented "Mazzoni et al. 2015". Bib key `Mazzoni2015` (`refs.bib:53`). The repo holds no primary text. The generator says "origin not verified" (`e2_paper_block.py:233-234`); the table and JSON say "Mazzoni et al. 2015". `methods.tex:108` says "We checked the delay and the GABA coefficient against the text of that paper, which gives 6 ms and 1.65". No record of that check is in the repo. | observed; sources disagree | owner |
| PNG pixel differences | Renders are deterministic (two runs byte-identical). The committed V0 and block PNGs differ from a fresh render in 230,148 of 3,628,800 and 115,728 of 4,341,600 pixels, spread across the figure. The details JSON numbers are identical; three text lines differ. Ruled out: code drift (scripts at `2575673`, before the PNG commit, render byte-identical output to HEAD); matplotlib version (3.10.9 in the committed PNG and in the fresh render, still different). Likely cause: fonts. The generator asks for Arial, then Helvetica, then DejaVu Sans; matplotlib 3.10.9 on this host finds only DejaVu Sans. The committed PNGs were made on the original host (OPEN-71 O2), where Arial may exist. Inferred, not checked on that host. | observed; inferred (font) | owner |
| SOM display labels | Text-only literals in `e2_paper_block.py`: lines 172, 173, 174, 179, 181, 202, 205, 208, 225, 273, 324, 413, 417. Key-driven or branch sites (POPS legend 534-535; font branch 382; rule-name lookup 297-298) are not text-only. Record keys (`*_e_som`, `"SOM"` in JSON) stay. Other generators are out of scope (ruling). Committed tables still show SOM. | observed | owner |

Regeneration here would change every text glyph (DejaVu), so the ruling's "do not replace PNGs merely to update text" applies; no regeneration was done.

## Still open

- OPEN-74 decisions (owner): (a) whether the 2026-11-25 ruling covers the sw T8-tagged reference; (b) the RWS attribution and the methods.tex:108 check claim; (c) the host or font for regenerating the PNGs; (d) the scope of the SST label change.
- project_check at the candidate SHA: environment failure before this pass (editable install resolves to a scratch copy; three tier-0 failures: `test_jomission_import_resolves_to_this_checkout`, two `test_dashboard_build` tests, pre-existing at f8af488).
- Independent non-writer review of the complete integration diff: not started.
## Rubric

UNKNOWN, cap 89. M2 to M5 are not checked.
