# LANSA score cycle disposition, 2026-11-28

Superseded in part by `docs/receipts/lansa_integration_r2_2026-11-28.md` (rulings of round 2: T8 provenance, dominance wording, regeneration stop).

Base: `ddaca3c` on `_temp_lansa_score_2026-11-28`. Changes are uncommitted until the commit named in the state file. Not
merged into `dev` or `main`. Rubric score stays UNKNOWN, capped at 89 (M2, M3, M4, M5 not re-verified).

## Rulings and what was done

| # | Ruling | Action | Evidence | Status |
|---|---|---|---|---|
| 1 | Methods JaxFNE sentence: remove the mixed 0.5.8/0.5.9 reference; state version and delivery per family, with receipt provenance; no cross-version equivalence | Software paragraph (`sections/methods.tex`, after the Tables S1–S4 sentence) rewritten by family, citing `docs/receipts/lansa_jaxfne_families_2026-11-28.md`. Earlier counts (98 event records, 51 in the cowork tree, 32 commits, commit `351f6048`) removed: not reproduced in this checkout. Owner-stated "exploratory" classification for T8, weight and sweep runs kept. | family receipt; `tally_jaxfne.py` (scratch) over 134 records | Applied. T8 delivery conflict open (below). |
| 2 | Fig S1 `kd: agent choice` → "in-degree k_d: agent-selected", provided the selection record supports it | Not applied. | `results/laminar_e2/depth_placement.json` records a placement search (`select_on` = the reference run), not a k_d choice. The reference's k_d = 1 is not selected by any record here; the T1 axis-1 search selected B = 1.41. Label `agent choice` kept (`scripts/e2_paper_block.py:38, 415`). | Held: the ruling's condition is not met. Owner to decide the wording. |
| 3 | Selection run: exact tag from `depth_placement.json`; verify SHA and configuration before citing | Tag `sw_n4000_dens_k1_kd1_sst15_s1_T8` added at `results.tex:478` and `discussion.tex:49`, with "commit `5992eb7`, unsealed". | `select_on` in `depth_placement.json`; record `results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8.json`: `git_sha` 5992eb7 (exists in repo), `T_s` 8.0, `seed` 1, N 4000, dens 1, k 1, kd 1, sst 15, dt 0.1 ms, JaxFNE 0.5.9 side install, no delivery field, `experiment` "E2 stack, first pass (unsealed; owner rulings 2026-11-09)". | Applied. Abstract and Introduction keep the generic "selection run". |
| 4 | SST for the cell class throughout; SOM kept only for source terminology | `SOM` → `SST` in `abstract`, `introduction`, `methods`, `results`, `supplement`, `discussion` (100 word replacements and one phrase, "somatostatin, or SOM, cells" → "somatostatin (SST) cells"). `refs.bib` titles kept (source titles). `\cite`/`\ref`/`\label` keys untouched. | `grep -c SOM sections/*.tex` = 0 after edit | Applied in prose. Open: `tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex` (generated, `scripts/e2_paper_block.py`) and the figure rasters from ~21 generator scripts still say SOM; not regenerated. |
| 5 | Unsourced 87–100%: remove the numerical claim; do not replace it with another range | `results.tex:328`: "at 87–100% of frequencies", "at 100%", "69–89% of frequencies" removed; the sentence now reads "the larger share of relative power", "the superficial unit did", "dominated by S". | Spectra and fraction-of-frequencies output not on disk (report item 9). | Applied. The qualitative dominance claims stay unverified. `results.tex:330` "dominated at all frequencies in both" also removed on review (same claim class as the 100%). |

## Gate, this branch (after the final edit)

| Check | Command | Result |
|---|---|---|
| Build | `latexmk -pdf -interaction=nonstopmode -outdir=<scratch>/build-r2 main.tex` in `paper/jomission_lansa` | rc 0; `^!` lines 0; undefined 0; LaTeX/Package warnings 0; 37 pages |
| Source hashes | `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` from repo root | 268 OK, 0 not OK |
| Confirmed runs | `python3 scripts/check_confirmed_runs.py` | rc 0; "OK: confirmed setting identified from its run records and the text is scoped to it" |
| `results.tex` line 480 | `sed -n '480p' ... \| md5sum` | `40e9cfb5a966eaca45af211f0538abc3` (unchanged) |
| Trace receipts | not edited | the 35 literal-constant rows and ~44–45 tag-only matches are not promoted |
| `project_check.py` | not run | needs the venv; required before a push to `dev` |

## Open for the owner (ask, one at a time)

1. **T8 delivery.** `methods.tex` 299–303 says the T8 reference used event delivery at 0.5.9; its record has no delivery
   field, and the repo's readers treat that as dense. Which is right? Confirm from the run log, or correct the text.
2. **Fig S1 label.** Ruling 2 condition not met. Keep `agent choice`, or name the record that selects k_d = 1?
3. **Generated table and figures.** Regenerate `sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex` and the SST figure labels, or leave?
4. **Dominance claims.** `results.tex:328` ("the larger share", "dominated by S") has no output on disk. Keep qualitative, or remove?
5. **Removed counts.** The 98, 51, 32 and `351f6048` figures came from the cowork tree, which is not in this checkout. Restore only with that tree's receipt.

## Not done

- No merge into `dev` or `main`. `main` and `dev` were at `8e16c84` on the last remote check (`git ls-remote`); not re-checked after the push.
- No change to frozen scoring criteria, the rubric file, or owner-held results text beyond the rulings above.
- Independent review of the final diff: first pass REVISE (1 major: `results.tex:330`; 4 minor: the commit claim for E0/E1, the `default` records, the inferred absent-means-dense wording, and the receipt path in the Methods body). All fixed on this branch. Focused re-review of the changed lines: ACCEPT, zero majors (reviewer agent, read-only). The reviewer re-ran latexmk and `sha256sum -c`; the dispatcher ran `check_confirmed_runs.py` (rc 0) and the line-480 md5.
