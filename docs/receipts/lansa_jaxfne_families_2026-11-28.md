# JaxFNE version and delivery by run family, 2026-11-28

Scope: run records under `results/**/*.json` in this checkout (branch `_temp_lansa_score_2026-11-28`, base `ddaca3c`).
Counted by a read-only scratch script (`tally_jaxfne.py`, not tracked). 134 records carry `jaxfne_version`. The `*_verdict.json`
files carry no version. `results/v21b_vectors.json` does not parse and is not a run record here.

"Delivery field" is the record's `edge_delivery` value. `absent` means no field. The repo's readers treat an absent field as
dense: `scripts/e2_concept_panels.py:57` (`rec.get("edge_delivery") or "dense"`) and `scripts/e2_t8_engine_check.py:39`
(`"dense (field absent)"`). That reading is inferred from the scripts, not from JaxFNE source (no 0.5.9 source here).

| Family | Records | JaxFNE | Delivery field | Governing ruling |
|---|---|---|---|---|
| E0 seeds 1–5 (`results/laminar_e0/e0_seed*.json`) | 5 | 0.5.9, side install | absent | 2026-11-24 (E0); seal not checked here |
| E1 rho sweep (`results/laminar_e1/e1_rho*_seed*.json`) | 15 | 0.5.9 (side install checked on `e1_rho1_seed1` only) | absent | 2026-11-25 §2, E1 row |
| Ladder `lfs_n1000_s1–3`, `lfs_n2000_s1–3`, `lfs_n4000_s2–3` | 8 | 0.5.8 | absent | minimum 0.5.8 (2026-11-24) |
| T1 axis 1, `t1_kd*_n4000_s1–3_T8` (B = 0.25–2) | 18 | 0.5.8 | absent | minimum 0.5.8 |
| T1 axis 2, `t1_sst*_n4000_s1–3_T8` (SST→E decay, all units) | 18 | 0.5.8 | absent; `default` on `t1_sst30` s3 and `t1_sst42` s1–3 | minimum 0.5.8 |
| T1 axis 3, `t1_sstd*_n4000_s1–3_T8` (deep decay) | 18 | 0.5.9 | `event` | 2026-11-25 §2, T1 axis-3 row |
| T1 confirmation, `t1_confirm_*_T12` seeds 4–6 | 3 | 0.5.9 | `event` | 2026-11-25 §2, confirmation row |
| T1 reference seed 1, `sw_n4000_dens_k1_kd1_sst15_s1_T8` (also the depth-placement selection run) | 1 | 0.5.9, side install (`jaxfne-0.5.9-site` path) | no field | 2026-11-25 §2, T1 reference row |
| O38, `o38s_*` (stage 1, stage 2, two smoke) | 47 | 0.5.9 | `event` | 2026-11-25 §2, O38 rows (45 + 2 smoke) |
| Provenance record | 1 | 0.5.9 | absent | not a result family |

Totals in this checkout: 0.5.9 = 90; 0.5.8 = 44; `event` = 68 (all 0.5.9); distinct non-null `git_sha` = 20 across the 114
records that carry one, all present in this repository (`git cat-file -e`). The 20 E0 and E1 records have a null `git_sha`. T1 reference seed 1 is the only 0.5.9 reference record; seeds 2–3 are `lfs` at 0.5.8
(`2026-11-25` §3 mix).

## Not reproduced here

- The manuscript's earlier Software paragraph gave 98 event-delivery 0.5.9 records, 51 of them "in the cowork tree" at JaxFNE
  commit `351f6048`, and 32 distinct jomission commits. This checkout has 68 event-delivery 0.5.9 records and 20 distinct
  commits. The cowork tree is not here, so the earlier counts are unverified and were removed from Methods. The claim that
  `351f6048` descends from tag `v0.5.9` (`e0160dfc`) was not checked.
- `e2x_*` weight runs (`results/laminar_e2/e2x_*_verdict.json`): verdict files only, no version or delivery field. Their
  0.5.9 event-delivery statement in the earlier text is unverified here.
- Sweep runs (`sw_*`): one record in this checkout (the reference seed 1). "Most sweep runs are 0.5.9 dense" is unverified here.
- T8 controls: no run record here carries a T8 control tag; the 0.5.9 statement is unverified here.

## Conflict, not resolved

The T8 reference is described as event delivery at JaxFNE 0.5.9 in `sections/methods.tex` lines 299–303 (T8 controls item:
"2 s discarded, event delivery, JaxFNE 0.5.9: the reference") and lines 57–63 ("T8 used this route", the event route). Its
record, `sw_n4000_dens_k1_kd1_sst15_s1_T8.json` (seed 1, the reference seed here), has no `edge_delivery` field, and the
repo's readers treat that as dense. The record names `"experiment": "E2 stack, first pass (unsealed; owner rulings
2026-11-09)"`. Which is right is not known from this checkout. Owner decision: confirm the delivery mode of that run from its
run log, or correct the T8 text. The weight-run caption (`sections/results.tex` line 303, "event delivery, base B = 1.41")
has the same unverified status as the weight runs above.
