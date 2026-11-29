# JaxFNE version and delivery by run family, 2026-11-28

Scope: run records under `results/**/*.json` in this checkout (branch `_temp_lansa_score_2026-11-28`). Counted by a
read-only scratch script (`tally_jaxfne.py`, not tracked). 134 records carry `jaxfne_version`. The `*_verdict.json`
files carry no version. `results/v21b_vectors.json` does not parse and is not a run record here.

"Delivery field" is the record's `edge_delivery` value. `absent` means no field. No field is not evidence of a delivery
mode (owner ruling, round 2). Delivery is stated only where a field names it, or where the run's own commit shows the
option was not requested (see the T8 section).

| Family | Records | JaxFNE | Delivery field | Governing ruling |
|---|---|---|---|---|
| E0 seeds 1–5 (`results/laminar_e0/e0_seed*.json`) | 5 | 0.5.9, side install; `jaxfne_git_sha` and `git_sha` null | absent | 2026-11-24 (E0); seal not checked here |
| E1 rho sweep (`results/laminar_e1/e1_rho*_seed*.json`) | 15 | 0.5.9, side install (checked on `e1_rho1_seed1`, `jaxfne_file` path); `git_sha` null | absent | 2026-11-25 §2, E1 row |
| Ladder `lfs_n1000_s1–3`, `lfs_n2000_s1–3`, `lfs_n4000_s2–3` | 8 | 0.5.8 | absent | minimum 0.5.8 (2026-11-24) |
| T1 axis 1, `t1_kd*_n4000_s1–3_T8` (B = 0.25–2) | 18 | 0.5.8 | absent | minimum 0.5.8 |
| T1 axis 2, `t1_sst*_n4000_s1–3_T8` (SST→E decay, all units) | 18 | 0.5.8 | absent; `default` on `t1_sst30` s3 and `t1_sst42` s1–3 | minimum 0.5.8 |
| T1 axis 3, `t1_sstd*_n4000_s1–3_T8` (deep decay) | 18 | 0.5.9 | `event` | 2026-11-25 §2, T1 axis-3 row |
| T1 confirmation, `t1_confirm_*_T12` seeds 4–6 | 3 | 0.5.9 | `event` | 2026-11-25 §2, confirmation row |
| T1 reference seed 1, `sw_n4000_dens_k1_kd1_sst15_s1_T8` (also the depth-placement selection run) | 1 | 0.5.9, side install (`jaxfne-0.5.9-site` path); `jaxfne_git_sha` absent | absent | 2026-11-25 §2, T1 reference row |
| O38, `o38s_*` (stage 1, stage 2, two smoke) | 47 | 0.5.9 | `event` | 2026-11-25 §2, O38 rows (45 + 2 smoke) |
| Provenance record | 1 | 0.5.9 | absent | not a result family |

Totals in this checkout: 0.5.9 = 90; 0.5.8 = 44; `event` = 68 (all 0.5.9). Distinct non-null `git_sha` = 20 across the
114 records that carry one; all present in this repository (`git cat-file -e`). The 20 E0 and E1 records have a null
`git_sha`.

## Not in this checkout, or not recorded here

- The T8 reference event runs `t8_ref_n4000_s{1,2,3}_T8.{json,log,npz}` and the ladder `lfs_n4000_s{2,3}_T8.npz` files
  are tracked in this checkout since `465149d` (`.npz` via Git LFS). Their source tree is the cowork tree
  (`/mnt/d/cowork/jomission/results/laminar_e2`, git HEAD `21b2697`, a WIP checkpoint marked unverified).
- The manuscript's earlier Software paragraph gave 98 event-delivery 0.5.9 records, 51 of them "in the cowork tree" at
  JaxFNE commit `351f6048`, and 32 distinct jomission commits. This checkout has 68 event-delivery 0.5.9 records and 20
  distinct commits. Those counts were removed from Methods and are not restored.
- `e2x_*` weight runs: verdict files only, no version or delivery field. Their delivery is not recorded here.
- Sweep runs (`sw_*`): one record in this checkout (the reference seed 1). "Most sweep runs are 0.5.9 dense" is
  unverified here.
- T8 control arms (density flat and permuted, SST/PV flat and reversed): no run record here; delivery not recorded here.

## T8 delivery, resolved in part (round 2)

Two different runs were both called "the reference" in the T8 text.

1. **The T8 reference event runs** (`t8_ref_n4000_s{1,2,3}_T8`, cowork tree). Their records name the delivery:
   `edge_delivery` = `event`, `jaxfne_git_sha` = `351f6048c2f80b32dcaf27d47e59c3c22507eef6`, `jaxfne_version` = `0.5.9`,
   jomission `git_sha` = `2afef4da71b385277b9a404b3e91d7817b37c1da`. The engine check
   (`paper/jomission_lansa/data/t8_engine_check.json`, `scripts/e2_t8_engine_check.py`) compares them with the reference
   comparator for each seed. All 22 saved arrays are bitwise equal for each seed (`n_equal` 22 of 22; `differing` empty).
2. **The depth-placement and Fig S1 reference** (`sw_n4000_dens_k1_kd1_sst15_s1_T8`). Its record has no delivery field
   and no `jaxfne_git_sha`. Its jomission commit `5992eb7` (2026-11-09) ran `scripts/run_e2_stack.py`, which then set no
   runtime or delivery option (checked: `git show 5992eb7:scripts/run_e2_stack.py` has no `RuntimeConfig`). The
   delivery option was added in `1bef838` (2026-11-10) as an opt-in environment variable. So this run did not request
   the event option. It ran on the JaxFNE default route of its build.

JaxFNE history (`/mnt/d/repos/jaxfne`):
- Tag `v0.5.9` is the annotated tag object `e621eff7`; the commit it tags is `e0160dfc` (`git rev-parse v0.5.9^{commit}`). At that commit there is no `edge_delivery` option, and
  `RuntimeConfig.recurrent_backend` defaults to `"dense"` (`jaxfne/_runtime_config.py:82`). The tagged commit's version string is `0.5.9`.
- `edge_delivery` was first added in `74c31ce2` (2026-11-09) and is still defined at `351f6048` with default
  `"all_edges"` and values `"all_edges"` or `"event"` (`jaxfne/_runtime_config.py:85`).
- No commit sets the default to `"event"` (`git log -G'edge_delivery: str = "event"'` is empty).
- The tagged commit `e0160dfc` is an ancestor of `351f6048`. Methods names the tagged commit as `e0160dfc`.

Residual gap: the sw record's JaxFNE build (`jaxfne-0.5.9-site` on the Mac) has no recorded commit. Whether that build
is the tag or a later commit is not verified. Either way the default is not the event option, because no commit sets
event as default.

Conclusion for the manuscript: the T8 reference event runs used event delivery (their records). The depth-placement and
Fig S1 reference run used the default route (no option requested at its commit). Its equality with the event runs is
the engine check. The Methods and results text now names each run separately.
