# LANSA integration r6: candidate 1472fd5, 2026-11-29

Candidate `1472fd5` on `_temp_lansa_score_2026-11-28`. Chain since r5: `cd0082a` (dashboard rebuild, OPEN-70 test pair) → `0b22ab3` (OPEN-74 wording) → `a4be0a8` (OPEN-70 row closed; dashboard rebuilt) → `1472fd5` (OPEN-70 row: current test lines; fix-branch sentence). `dev` (`5ccf779`) is an ancestor of the candidate. `main` (`baeda246`) is not advanced. Rubric UNKNOWN, cap 89. This receipt covers `1472fd5`. The commit that adds this file changes docs only, and no test or builder reads it; it is the integration head.

## Changes since r5

| Commit | File | Change |
|---|---|---|
| `cd0082a` | `docs/DASHBOARD.html` | Rebuilt by `scripts/build_dashboard.py` from `docs/OPEN.md`: 59 → 61 OPEN rows (OPEN-74 and OPEN-75 were missing). Clears `test_rebuild_is_byte_identical` and `test_open_stack_rows_shown`. No code changed. |
| `0b22ab3` | `docs/OPEN.md` | OPEN-74 display-label sentence replaced by counts from a grep on 2026-11-28: `e2_paper_block.py` keeps 19 SOM tokens, all data keys, key lookups, the `DISP` map or a docstring; 19 other scripts contain SOM tokens, and their display role is not checked. Review minor 1 of `cd0082a`. |
| `a4be0a8` | `docs/OPEN.md`, `docs/DASHBOARD.html` | OPEN-70 status open → closed. The four tests named in OPEN-70 pass at HEAD (see gates). Dashboard rebuilt (status change only). |
| `1472fd5` | `docs/OPEN.md` | OPEN-70 pointer cell: test lines corrected to the `def` lines (`test_dashboard_build.py:15,44`; `test_series_dashboard.py:138`; `test_project_memory.py:18`). The "Fixed on `_temp_open47_integrate_20261114`" sentence now states that fix was on that branch, not on origin. Review minors of `a4be0a8`. |

## Gates on 1472fd5

| Check | Result | Evidence |
|---|---|---|
| tier-0, 33 files from `manifests/test_tiers.json`, tested tree `1472fd5` | **261 passed, 0 failed**, no FAILED or ERROR lines, 5 warnings, 29.12 s; wrapper exit 0 | `/home/hamm/.cache/claude-tmp/tier0_1472fd5.log` (shared suite lock) |
| tier-0 at `a4be0a8` (OPEN-70 closure) | 261 passed, 0 failed; wrapper exit 0 | `/home/hamm/.cache/claude-tmp/tier0_a4be0a8.log` |
| tier-0 at `0b22ab3` (OPEN-74 wording) | 261 passed, 0 failed; wrapper exit 0 | `/home/hamm/.cache/claude-tmp/tier0_at_OPEN74fix.log` |
| dashboard tests (`test_dashboard_build`, `test_series_dashboard`, `test_project_memory`) at `1472fd5` | 15 passed, rc 0 | `/home/hamm/.cache/claude-tmp/dash_tests_b.log` |
| `project_check --allow-dirty` at `0b22ab3` (receipt uncommitted) | PROJECT_CHECK_PASS: tree clean, main ancestry, remote main `baeda246` contains `be0db96`, jaxfne 0.5.8, editable install in this checkout, todo, current_state, sealed artifacts, lineage registry, skills, sealed-write guard, tier-0 261 passed | `/home/hamm/.cache/claude-tmp/project_check_0b22ab3.log` |

Tier-0 history on the same 33-file list: `5b4bb4d` 3 failed, 258 passed; `aa9db5b` 2 failed, 259 passed (the OPEN-70 pair, fixed by `cd0082a`); `0b22ab3`, `a4be0a8`, `1472fd5`: 261 passed. The two added passes are the OPEN-70 pair.

The 5 warnings are pre-existing and not failures: a JAX `astype` float64→float32 notice, and a `RuntimeWarning: invalid value encountered in divide` at `jomission/tfne/o_authority.py:147`, both in `tests/test_whole_system_ei_native_state.py`.

## Independent review

Each review was a non-writer read of the named range. Verdicts and dispositions:

1. Agent `ab591541776d83c52` on `5ccf779..cd0082a`: VERDICT ACCEPT, 0 majors, 2 minors. Scope: `scripts/e2_paper_block.py`, `scripts/e2_t8_engine_check.py`, `scripts/e2_motif_figure.py`, `manifests/lineage_registry.json` (3 records, no verdict or seal fields, `first_tracked_commit` 465149d confirmed), `.gitattributes` and the LFS pointers, `cd0082a`, six receipt claims. Minor 1 (OPEN-74 "~30 sites" partly stale) → fixed `0b22ab3`. Minor 2 (duplicate LFS objects) → recorded below.
2. Agent `aa9386bc97da79c06` on the `0b22ab3` delta and this receipt's draft: VERDICT ACCEPT, 0 majors. Its seven grep counts and six blob IDs matched. Minor 1 (OPEN-70 row still `open`) → fixed `a4be0a8`. Minor 2 (`baeda24` abbreviation) → fixed here (`baeda246`, verified against `git ls-remote origin refs/heads/main`).
3. Agent `aade23571bfa0d15a` on `a4be0a8`: VERDICT ACCEPT, 0 majors. Minor 1 (stale test line numbers in the OPEN-70 pointer cell) and minor 2 (the "Fixed on" sentence beside the close) → fixed `1472fd5`.
4. Agent `a1aa2050f43a38f4e` on `1472fd5`: VERDICT ACCEPT, 0 majors. The corrected line numbers match the `def` lines; the fix-branch name is absent from origin (`git ls-remote origin 'refs/heads/_temp_open47*'` empty). One note, not a finding: the OPEN-70 prefix uses past tense ("failed on dev base d1b5d27"), consistent with the closed status.

The writer checked the same items: tier-0 counts and log lines, dashboard counts (59 → 61), the registry claim (`be1634b` adds 12 lines: three records), and the no-reader claim below.

No test or builder reads `docs/receipts/lansa_*`. The only mention is `scripts/e2_motif_figure.py:49`, a comment citing the r3 receipt.

## Minor 2 (LFS): duplicate LFS objects

Verified on `1472fd5` (`git rev-parse HEAD:<path>` and the LFS `oid sha256` lines):

| File | Blob | LFS oid (first 16 hex) | Same as |
|---|---|---|---|
| `results/laminar_e2/lfs_n4000_s2_T8.npz` | 5deedcef | 6761f9f894dfc6a2 | `t8_ref_n4000_s2_T8.npz` |
| `results/laminar_e2/t8_ref_n4000_s2_T8.npz` | 5deedcef | 6761f9f894dfc6a2 | — |
| `results/laminar_e2/lfs_n4000_s3_T8.npz` | 3725f677 | be030b165ccc133f | `t8_ref_n4000_s3_T8.npz` |
| `results/laminar_e2/t8_ref_n4000_s3_T8.npz` | 3725f677 | be030b165ccc133f | — |
| `results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8.npz` | 3ccc8b60 | b46bffb77e270481 | `t8_ref_n4000_s1_T8.npz` |
| `results/laminar_e2/t8_ref_n4000_s1_T8.npz` | 3ccc8b60 | b46bffb77e270481 | — |

Disposition: the three pairs are byte-identical LFS objects in the repository. They are recorded here and not changed. The `OPEN-73` row names the `lfs_n4000_s{2,3}_T8.npz` files.

## Open (carried, not changed by this receipt)

1. OPEN-70 closed (`a4be0a8`, pointer fixed `1472fd5`): all four named tests pass at HEAD.
2. Owner confirmation of the three registry records in `be1634b` (records only; each is `{path, first_tracked_commit}`).
3. `main` at `baeda246`: preserved provisionally; authorization unresolved (`lansa_main_authorization_2026-11-28.md`).
4. Committed PNGs still show SOM; font equivalence not established (r4). Owner ruling keeps them.
5. Control arms' event delivery: UNKNOWN (OPEN-75).
6. O38 runs: JaxFNE commit not recorded; version 0.5.9 and event delivery recorded.

## Integration

Gates for `1472fd5` are green: tier-0 261 passed, 0 failed; dashboard tests 15 passed; four independent reviews ACCEPT with every minor dispositioned. The fast-forward of `dev` (`5ccf779` → the commit that adds this receipt) is made on the basis of these gates. `main` is not touched.
