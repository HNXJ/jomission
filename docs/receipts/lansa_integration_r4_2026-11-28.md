# LANSA integration r4: seven rulings, 2026-11-28

Branch `_temp_lansa_score_2026-11-28`. Base `fb58ca3` (pushed). `origin/dev` is `5ccf779`, already an ancestor of the branch through `ed387a3`; no new `dev` commits to merge. `dev` and `main` were not advanced. Rubric UNKNOWN, cap 89. The gates section below is as of r4; the gates of record for the candidate are in `lansa_integration_r5_2026-11-28.md` (SHA-bound).

## Ruling outcomes

| # | Ruling | Action | Evidence |
|---|---|---|---|
| 1 | `main@baeda24`: authorization unverified; investigate; no reset | Audited, not reset. Pusher not recoverable from this machine; the seal handoff claims owner approval, but the same handoff and the score-cycle receipt say the SHA for `main` is still open. Ruleset `main protection` bypassed by an admin bypass actor. No release or publication found. | `docs/receipts/lansa_main_authorization_2026-11-28.md` |
| 2 | `f8af488` on `dev` and `main`: accept provisionally; do not revert; reconcile against the integration review | Accepted provisionally. Full manuscript acceptance is not established: the independent review (step 5) is pending. | this receipt, "Independent review" |
| 3 | T1/T8 authority: do not generalize; qualify until the scope is established | Authority sentence qualified in `scripts/e2_paper_block.py` (`_notes`), the sw record's `_details.json` and its `tables/..._details.tex`. Numbers unchanged. The 2026-11-25 ruling names the sw records as the T1 reference level and says "T8 records were not checked and are not covered"; whether this T8-tagged run falls under that is left open. | `docs/AUTHORITY_RULING_2026-11-25_JAXFNE059.md` §2, §3 |
| 4 | RWS: qualify now; 6 ms and 1.65 as model parameters, origin unresolved | `methods.tex:108`: "We checked … against the text of that paper" replaced by "model parameters … we did not check them against the text of that paper; their origin … is unresolved". Generator and table: "origin not verified". `scripts/e2_motif_figure.py:49` comment changed the same way. The form attribution to Mazzoni2015 is kept as "attributed to". | `methods.tex:108`; `tables/..._details.tex` lines 175–176 |
| 5 | SST labels: label-only; keep `SOM` keys; keep committed PNGs until equivalence is shown | Display strings changed in `scripts/e2_paper_block.py` (19 edits; `DISP = {"SOM": "SST"}` for drawn names and legend; keys unchanged). Regenerated the sw record's `_details.json` and `tables/..._details.tex`. Every numeric value is identical. Committed PNGs kept. Equivalence not established (table below). | diff of JSON numbers (identical); 40 changed tex lines |
| 6 | "Highest of the 59": keep removed | Kept removed. The code's `select()` takes the maximum; the 59 rows are not stored. Not restored. | `results.tex:478`, `discussion.tex:49` |
| 7 | OPEN-73: accept the qualified claim within the verified scope; keep requested mode and dirty-tree qualifiers; broader assertions open | `methods.tex` lines 62 and 301 say "requested", note the dirty tree, and mark the four control arms UNKNOWN. OPEN-73 closed for the verified comparison; residual in OPEN-75. | `docs/OPEN.md` OPEN-73 and OPEN-75 |

## PNG equivalence (ruling 5)

Committed V0 and block PNGs (`results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_*.png`) against fresh renders, old labels (scripts at `2575673`, HEAD-equivalent output):

| Font environment | V0 pixels differing (of 3,628,800) | Block pixels differing (of 4,341,600) | Exact? |
|---|---|---|---|
| DejaVu Sans (only font matplotlib finds here) | 230,148 | 115,728 | no |
| Liberation Sans (`font.sans-serif` overridden) | 129,329 | 83,844 | no |
| Nimbus Sans (overridden) | 136,735 | 85,250 | no |

Controls: a repeat render is byte-identical; the pre-November-23 scripts render byte-identical output to HEAD; the same matplotlib 3.10.9 as the committed PNGs still differs. Overlay of the differing pixels on the committed V0 figure (`scratchpad/open74/diff_V0_overlay.png`): the differences are in text only (labels, numbers, footers); circles, arrows and frames are not marked. Arial and Helvetica are not available to matplotlib here, so the original font environment (likely the original Mac host) is not reproduced. Equivalence is **not established**; no PNG was replaced; the SST label change is not yet visible in any committed figure.

## Gates on the working tree

| Check | Result |
|---|---|
| `latexmk -pdf -interaction=nonstopmode -outdir=<scratch>/build-r4 main.tex` | rc 0; `^!` 0; undefined 0; LaTeX and package warnings 0; 37 pages |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` | 268 OK; one entry updated on purpose: `results/viz/paper_w3/..._details.json` |
| `python3 scripts/check_confirmed_runs.py` | OK (confirmed setting identified; text scoped) |
| `results.tex` line 480 md5 | `40e9cfb5a966eaca45af211f0538abc3`, unchanged; 518 lines |
| "SOM" and "domina" in `sections/*.tex` | 0 and 0 |
| Tests covering the changed scripts (`test_details_md_to_tex.py`, `test_e2_paper_block.py`, `test_e2_motif_p_ge.py`), `PYTHONPATH` at the repo | 11 passed |
| `project_check.py` | see the next section |

## Project check and independent review

- `project_check.py`: not re-run in this pass (environment blocker recorded before: the editable install resolves to a scratch copy; three tier-0 failures pre-existing at f8af488).
- Independent non-writer review of the complete integrated manuscript and artifacts: pending.

## Still open (owner)

1. `main` at `baeda24`: authorized or not (`lansa_main_authorization_2026-11-28.md`).
2. Scope of the 2026-11-25 ruling for the T8-tagged sw record (ruling 3).
3. Whether to keep "we checked" removed as now, or record a check against the primary source.
4. Font environment for regenerating the committed PNGs (ruling 5); until then the figures show SOM while the text and tables show SST.
5. OPEN-75 items.
6. The rubric stays UNKNOWN, cap 89, until M2–M5 are checked.

## Not regenerated

The other `results/viz/t8/*_details.json` files come from the same generator; they still show SOM and the old authority and RWS wording until regenerated. Not regenerated in this pass.
