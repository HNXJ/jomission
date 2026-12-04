# Receipt: Test 1 null pipeline qualification (2026-12-04)

Procedure: `docs/laminar_motif/QUAL_NULL_POISSON_2026-12-04.md`, fixed at b4fca31 before the run and amended at 85cf1b8 before `check` (Q0 tightened; no criterion loosened). Both are on `_temp_lansa_nulls_qual`.

**PASS (Q0–Q5).** No Poisson null was run and no verdict changed. Test 1 is not sealed. The seal is the next step and needs Hamm's authorization.

| id | result | evidence |
|---|---|---|
| Q0 | pass | Site `~/.cache/claude-tmp/jaxfne_site_41beee6` rebuilt by `git archive 41beee6 jaxfne`: 208 files, 0 blob mismatches against `git ls-tree -r 41beee6 jaxfne` (shell, before the run). `SOURCE.txt` equals the record's `jaxfne_source`; the check process loaded the same site. |
| Q1 | pass | The qualification npz SHA-256 is `fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836`, equal to t8b_ref s1 and eph1_off s1. |
| Q2 | pass | Per-block sums of the full spikes (80000 × 14251) equal `counts`; spikes at the sampled cells equal all 9 rasters. |
| Q3 | pass | `cs.edge_table` from an independent construct equals the record's `edges` (33 rules). |
| Q4 | pass | Max relative error of g from the full spikes vs the npz `g_nS` over t ≥ 2 s: 6.1e-8 (threshold 1e-5). |
| Q5 | pass | The same with seed-2 W: 1.35e-2 (must exceed 1e-3). |

## Run

- Clean clone at b4fca31 (`git_dirty` false); vlix CPU; jomission058; BLAS threads 1.
- `JAXFNE_SITE=…/jaxfne_site_41beee6 JAXFNE_EDGE_DELIVERY=event python scripts/lansa_nulls_qual.py run`. JaxFNE 0.5.10, edge delivery event.
- Timing: construct 8.4 s, simulate 145.3 s.
- `check` ran at 85cf1b8.

## Files

The npz files are untracked and are referenced by their hashes.

| file | SHA-256 |
|---|---|
| `results/lansa_nulls/qual/qual_t8bref_s1_T8.npz` | fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836 |
| `results/lansa_nulls/qual/qual_full_spikes.npz` | c0f5a42aa9485c2f030437c47c781cfb2d2475d2c2abf9877ebc3b3fbe1347c4 |
| `results/lansa_nulls/qual/qual_t8bref_s1_T8.json` | e718f86c1d7f7929a515cdcebde497b99a4d63b3b1d29b42a528bcfaa065bd7e |
| `results/lansa_nulls/qual/qual_report.json` | a0f7d32162c42e065c2b81922da4d4e2b04b7a963ad0d841abbf02bbd74466dd |

## Scope

- Q4 qualifies the spike-to-g recursion given the runner's `lfp_weights`; it does not test `lfp_weights` itself.
- Q1 binds the qualification to t8b_ref s1 only. For the other 24 inputs, the seal must reuse the Q3 edge check per run under each run's own engine version (0.5.8, 0.5.9 or 0.5.10).
