# LANSA round 2: T8 provenance, dominance wording, integration status, 2026-11-28

Base: `f8af488` on `_temp_lansa_score_2026-11-28`. Owner decision: keep on the temporary branch; no merge into `dev`;
no integration, publication or scientific acceptance. `dev` and `main` are not touched.

## Owner rulings and what was done

| # | Ruling | Action | Status |
|---|---|---|---|
| 1 | T8 delivery (OPEN-73): recover run log or independent evidence; missing field is not proof of dense; do not assert event | The reference event runs are named by their own records (`t8_ref_n4000_s{1,2,3}_T8`, cowork tree): `edge_delivery` = `event`, JaxFNE `351f6048`. The depth-placement and Fig S1 reference (`sw_n4000_dens_k1_kd1_sst15_s1_T8`) ran at commit `5992eb7`, whose script set no delivery option. Methods and results now name each run separately, and "event" is no longer asserted for the sw record. Evidence in `docs/receipts/lansa_jaxfne_families_2026-11-28.md`. | Partly resolved. Open: the `t8_ref` and `lfs` `.npz` and `t8_ref` JSON are not in this repo; the cowork tree is an unverified WIP checkpoint; the sw build's commit is not recorded; delivery of the four T8 control arms is not recorded here. |
| 2 | Fig S1 label: keep "agent choice" | No change made. | Done. |
| 3 | Generated tables and figures: reconcile if required; preserve numbers and frozen artifacts; stop if regeneration changes scientific results | Regeneration was run in scratch (`scripts/e2_paper_block.py sw_n4000_dens_k1_kd1_sst15_s1_T8`). It changes three committed statements in `results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json` and so in `tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex`: (a) the JaxFNE authority sentence (committed: 0.5.8 named as the project authority; generator now: owner ruling 2026-11-24, 0.5.8 minimum admissible); (b) the RWS delay attribution and (c) the RWS alpha attribution (committed: "Mazzoni et al. 2015"; generator now: "origin not verified"). No number changed. The committed PNGs do not reproduce byte for byte from the same generator. | Stopped, as the ruling requires. Owner decision needed on (a)–(c). Not done: SOM to SST display labels in the generators (`e2_paper_block.py` ~30 sites; `e2_circuit_schema.py` 9; `e2_csd.py` 3; `e2_stack_figure.py` 2; `e2_band_scatter.py` 1; `e2_t8_atlas.py` 1). The generator's `"SOM"` keys are record keys and must stay; only display strings change. The T1 V3 atlases come from the jomission repo, not this one. The committed details `.tex` still says SOM. |
| 4 | Dominance wording: remove unsupported comparative claims | Removed or reworded: abstract ("moved the dominant unit" → "changed the band correlations"); introduction ("opposite effects, handing the map to the deep or the superficial unit at most frequencies" → "changes the band correlations in different ways"); discussion ("in opposite directions … handed the map" → "changed the band correlations"); results 125 ("once M dominates" → "as M's spectrum grows"); results 272 ("M's alpha-beta then dominated the column" → "exceeded D's"); results 319 subsection title (→ "Density and SST/PV changes (T8)"); results 327–328 ("the larger share", "dominated by S", "followed that unit's depth" removed); results 333 ("deep dominance at all low frequencies" removed); results 345–347 ("dominant unit" and "which property sets dominance" removed; the rates are kept with their source \rec{D8}); results caption 359 ("maximum" and "at least half … at most frequencies" removed). Kept: power-share table rows 421–423, traced PASS (`docs/receipts/lansa_trace_results_p2_2026-11-28.md` lines 207–210); results 103 (kernel definition). | Done. |
| 5 | Removed counts 98 / 51 / 32: keep removed | Not restored. The 351f6048 and e0160dfc sentences removed earlier stay removed. | Done. |

## Integration requirements

| # | Requirement | Status |
|---|---|---|
| 1 | Resolve the T8 contradiction or qualify the text | Qualified and partly resolved (ruling 1). |
| 2 | Reconcile generated tables, figures, captions and terminology | Prose and captions use SST. Generated table and figures still say SOM. Blocked on owner decision (ruling 3). |
| 3 | Remove unsupported dominance claims | Done (ruling 4). |
| 4 | `project_check.py` at the final candidate SHA | Run after the candidate commit; result in the commit message and `docs/receipts/lansa_integration_r2_2026-11-28.md` (see "Gates" below). |
| 5 | Independent review of the complete integrated manuscript | Pending (see "Review" below). |
| 6 | Rubric score stays UNKNOWN until M2–M5 are checked | Kept. Cap 89. |

## Gates on this pass

| Check | Result |
|---|---|
| `latexmk -pdf -interaction=nonstopmode -outdir=<scratch>/build-r4 main.tex` in `paper/jomission_lansa` | rc 0; `^!` 0; undefined 0; LaTeX/Package warnings 0; 37 pages |
| `sha256sum -c paper/jomission_lansa/data/sources_sha256.txt` from repo root | 268 OK. Two entries updated on purpose, because the cited files changed: `paper/jomission_lansa/data/t8_engine_check.json` and `scripts/e2_t8_engine_check.py`. |
| `python3 scripts/check_confirmed_runs.py` | rc 0; "OK: confirmed setting identified from its run records and the text is scoped to it" |
| `results.tex` line 480 md5 | `40e9cfb5a966eaca45af211f0538abc3`, unchanged; `results.tex` line count unchanged (518) |
| "SOM" in `sections/*.tex` | 0 |
| "domina*" in `sections/*.tex` | 0 |
| Engine check, from the cowork inputs | rc 0; each seed 22 of 22 equal; the only change to `t8_engine_check.json` is the label (`dense_delivery` → `reference_delivery_field`, null where the field is absent) |

## Review

Full-manuscript review of `10698bb` (fresh reviewer, read-only): REVISE, 3 majors and 2 minors. Fixed in the next commit:
- major: `351f6048` had been restored in Methods (the T8 item). Removed. The T8 item now cites the run records (cowork tree).
- major: the weight-run caption in `results.tex` said "event delivery" (missed in round 2). Removed.
- major: Methods said "dense" for runs with no delivery field (the event-route comparison and the reference reruns). Now "default route".
- minor: the T8 reference event claim cited D9 (which holds only a null field). Now cites the run records, cowork tree; \rec{D9}.
- minor: the duplicated "seeds 1–3 at 8 s" sentence in the T8 results opening. Replaced by a pointer to the tables.
The reviewer's other checks passed: abstract against body numbers (0.19–0.31, 0.38→0.72, 59 of 1,330, 7 of 11, 0.32–0.47
against 0.83–0.86, 24–26 Hz); dominance wording (no untraced comparative claim left); Fig S1 label (no k_d selection
claim in the text); line 480 md5; latexmk 0 errors, 0 undefined, 0 LaTeX warnings.

Re-review of the changed lines: pending on the fix commit.
