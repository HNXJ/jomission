# Claim-marker audit, item 28 (P12), 2026-11-29

Tree: `dc71abf` on `_temp_lansa_score_2026-11-28`, HEAD when the checker ran. The commits from `a9bc15b` to `dc71abf` change only `docs/receipts/` and `docs/ocma_pree/`, so the audited files are as at `a9bc15b`. `8ed25f8` was `origin/dev` until `dc71abf` was pushed. Read-only audit; no claim, marker or score was changed.

Method: `git grep -n -E "UNVERIFIED|CONFLICT"` over tracked files, excluding `docs/OPEN.md` and `docs/review/UNVERIFIED_INVENTORY_2026-11-14.md`. Each hit is classed below. Each claim-marker line was checked against its source in git history (all refs), the tree, and the untracked archive named in OPEN-08.

## Result

| Measure | Value |
|---|---|
| Claim-marker lines | 7 |
| Lines whose claim a receipt verifies | 0 |
| Lines verified against an untracked copy (not in repo) | 1 (PROJECT_HANDOFF.md:34, 72 of 72 numeric cells) |
| Closing check (decisions P12) | **not met**; item 28 stays 1 |

The packet (`docs/ocma_pree/cycle1_decisions_2026-11-29.md`, P12) listed five lines. This audit adds two (rows 6 and 7).

## Claim-marker lines

| # | Line | Marker and claim | Source searched | Result | Status |
|---|---|---|---|---|---|
| 1 | `docs/PROJECT_HANDOFF.md:4` | UNVERIFIED: publication readiness 42/100 | `git log --all -S "42/100"`; `git grep -i "publication readiness"` | String introduced in `0ff2118`. No scorer and no criteria in any tracked file | UNVERIFIED stands |
| 2 | `docs/PROJECT_HANDOFF.md:34` | UNVERIFIED: `results/phase_c_recurrent_gain_sweep_results.json` not in repo | `git log --all`: no history. Archive copy at `/mnt/e/archive/unsaved_2026-10-26/E_jomission/untracked/results/phase_c_recurrent_gain_sweep_results.json`, sha256 `5915f5d9e04d8175957bfa1448add0b468c25183d4e76a8dbe71c36198a8af17` | Table rows 1.0 to 32.0 match the archive JSON on 72 of 72 numeric cells (6 rows × 12 numeric columns; the Stability column is text and is not compared; the checker also asserts the table's g_R set equals the JSON keys) (`docs/receipts/check_phase_c_handoff_table.py`, `CHECKED cells=72 rows=6 mismatches=0`) | Not in repo. Verified against the untracked copy only. Owner: import the copy, or accept it as the receipt |
| 3 | `docs/FACTOR_ISOLATION_SEMANTIC.md:76` | UNVERIFIED: `external_drive_examples.npz` under `results/rf_rate_factorial/` | `.npz` is gitignored (`.gitignore:20`). No `external_drive_examples.npz` in the tree, in history, or on disk (`/mnt/d/jomission`, `/mnt/e`, `/home/hamm/workspace`). Six other `.npz` files are tracked (Git LFS, `results/laminar_e2/`), so the ignore rule does not cover every `.npz`. The rf JSON files exist only in `21b2697` (WIP), which is on `origin/_temp_checkpoint_2026-11-11` and not in `HEAD` | UNVERIFIED stands. The marker's "not in repo" is true for `HEAD` but not for that remote branch | UNVERIFIED stands. The marker wording needs a correction (owner) |
| 4 | `docs/PLASTICITY_RATE_INTERVENTION_DESIGN.md:170` | CONFLICT: x100 H std 0.006 | Tracked files: no H-std value 0.006 or 0.0103 as H std. Archive JSON, by field name: none. The value 0.0103 in `plasticity_100s_extension_results.json` and `plasticity_30s_bridge_results.json` is a VIP→E `mean_w0` weight, not an H std | No source for either value | CONFLICT stands |
| 5 | `docs/PLASTICITY_RATE_INTERVENTION_DESIGN.md:228` | CONFLICT: x100 0.0103; x1 0.024 | As row 4 | No source for either value | CONFLICT stands. The note cites lines 168 and 226; the lines are now 170 and 228 (stale cross-references) |
| 6 | `docs/subprojects/fixation-sailor/REVIEW.md:13` | UNVERIFIED: source SHA the V0 regression ran on | The boat `HANDOFF.md` status "Not run or not examined" | No receipt gives the SHA | UNVERIFIED stands |
| 7 | `_temp_plasticity_boat/artifacts/programme/design/plans/plasticity_boat/HANDOFF.md:55` | UNVERIFIED: V0 "exact on 0.5.9" as a version claim | `V0_source_0.5.9.log` states no version; the cited SHA has no receipt | No receipt | UNVERIFIED stands. Outside the OPEN-08 docs; found by this audit |

## Lines not counted as claim markers (classed, each shown)

| Class | Lines | Why not a claim marker |
|---|---|---|
| Header rule (OPEN-08 ruling text) | `docs/FACTOR_ISOLATION_SEMANTIC.md:3`, `docs/PLASTICITY_RATE_INTERVENTION_DESIGN.md:3`, `docs/PROJECT_HANDOFF.md:99` | States the rule; makes no claim |
| Scoring note | `checklist-score.md:53` | Self-report of item 28's score |
| Receipted by inventory | `docs/review/REVIEW_2026-11-14_jaxfne_interface.md:14` | UNVERIFIED status; the 37 candidates are in `docs/review/UNVERIFIED_INVENTORY_2026-11-14.md` (receipt) |
| Area-label status (pending named read) | `docs/laminar_motif/data/open38/AREA_LABEL_TABLE_PARTIAL_2026-11-16.md:22,24`; `COMPOSITION_F001_2026-11-16.md:4`; `SOURCE_MANIFEST.md:106` | CONFLICT is a status on the area label 7A, not a number. It stays until the atlas is read. Owner-visible; not a claim count |
| Code identifiers | `docs/tfne/00_TFNE_ALGEBRA_SPEC.md` (7), `01_SYNTHETIC_CONFORMANCE.md` (4), `04_SOURCE_MIGRATION.md` (1) | `E_*_CONFLICT` error codes |
| Class name | `manifests/harness/inventory.json:15,135` | Class `CONFLICTING` |
| This cycle's packets | `docs/ocma_pree/*` | Quote the markers |

## Other findings

- **rf_rate_factorial, row 3.** Its JSON was committed once (`21b2697`, WIP "cowork checkpoint before reboot"). `HEAD` has none of it (`git ls-tree -r HEAD results/rf_rate_factorial` gives 0 entries).
- **H std, rows 4 and 5.** No source in repo or archive. The one coincident value (0.0103) is a weight.
- **Publication score, row 1.** No scorer in repo, so the 42/100 has no reproducible basis.
- **Stale cross-references, rows 4 and 5.** Lines 168 and 226 in the notes are now 170 and 228.

## Owner choices (P12, per line)

Recommendations; the owner decides.

| Row | Recommendation | Reason |
|---|---|---|
| 1 | A: remove | No source in any ref |
| 2 | Import the archive JSON into `results/` (new tracked file, sha above), or accept the untracked copy as the receipt | 72 of 72 cells match |
| 3 | Correct the marker to "rf JSON in `21b2697` only; npz absent"; then A or B | The "not in repo" wording is inaccurate for that remote branch |
| 4, 5 | A: remove both (or both values with the CONFLICT) | No source for either value |
| 6, 7 | B: keep the marker under the OPEN-08 rule | Status is honest; the reason is recorded |

## Open items for the next JaxFNE release

| ID | Item | Evidence |
|---|---|---|
| JXF-1 | Fixation sailor / boat engine API. `SailorConfig`, `sailor_step`, `sailor_decode` are absent at release tags `v0.5.8` (`11957afa`) and `v0.5.9` (`e0160dfc`). They exist on branch `_temp_crazy_sailor_m0m1_b` (tip `2c24df29`, contains `fdb19c9a`, `jaxfne/paradigm.py`). The only tag containing `fdb19c9a` is `archive/solmind-0510-plans-20261120`. The next release must tag them or the boat stays on a branch | `docs/subprojects/fixation-sailor/REVIEW.md:13`; `git -C /mnt/e/repos/jaxfne grep -l SailorConfig v0.5.9 --` (no output) |
| JXF-2 | OPEN-13, todo row `JAXFNE-058-PROMOTION`, is BLOCKED by OPEN-04 (resealed registry entries). Its tier-1 run on 0.5.8 failed (2 failed: `test_v21b_seal_consistent`, `test_isi_rule_sealed`; UnicodeDecodeError on sealed `results/v21b_vectors.json`), so it is not accepted. The same two failures are recorded on 0.4.25 | `docs/OPEN.md:41`; `results/jaxfne_058_migration.json` `tier_receipts.tier1_non_simulating` |
| JXF-3 | Item 46 wording (P21): `pyproject.toml:18` pins `jaxfne==0.5.8`, while rulings 2026-11-24 and 2026-11-25 admit 0.5.9 for named families. Moving the pin is an owner decision on item 46, not a JaxFNE release item | `pyproject.toml:18`; `docs/ocma_pree/cycle1_decisions_2026-11-29.md` |
| JXF-4 | Item 42, per-key comparison with the 0.4.25 baseline, not run. Tag `v0.4.25` (`d76c0088`) exists in `/mnt/e/repos/jaxfne`; no venv under `~/.venvs` has jaxfne 0.4.25 installed. Commit `d3eaa4f` (jomission) is present in this clone (checked 2026-11-29; lane C row 42 says it is not present, which is superseded). An environment step (install the tag into a venv), not a release item | `docs/ocma_pree/cycle1_lane_c_results_2026-11-29.md` row 42 (superseded on `d3eaa4f`) |

## Commands

```
git grep -n -E "UNVERIFIED|CONFLICT" -- ':!docs/OPEN.md' ':!docs/review/UNVERIFIED_INVENTORY_2026-11-14.md'
git log --all -S "42/100" --oneline
git ls-tree -r --name-only HEAD results/rf_rate_factorial | wc -l
git log --all --oneline -- results/rf_rate_factorial
python3 -I docs/receipts/check_phase_c_handoff_table.py
```
