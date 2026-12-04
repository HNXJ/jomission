# Qualification of the Test 1 (NULL-POISSON) pipeline (2026-12-04)

Authority: Hamm, 2026-12-04: "Authorize pipeline qualification using the full-spike rerun. Prepare the seal after qualification." This document fixes the procedure and pass criteria before the run. It qualifies the pipeline only. It runs no Poisson null, scores no null and changes no sealed verdict. The Test 1 seal (`SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md`) follows only if every check passes.

## Question

Can conductances g = expfilter(delay(spikes · W)) rebuilt from spikes, outside the runner, reproduce a run's stored `g_nS`? W comes from `cs.lfp_weights` after an independent `cs.construct`. The stored npz keeps only 300 sampled cells per block, so a run that saves the full spike matrix is needed.

## Run (one)

- **Configuration.** The EPH-1 off arm at seed 1: layout `e2_3unit_n4000_dens_k1_kd1_sst15`, 8 s, dt 0.1 ms, `JAXFNE_EDGE_DELIVERY=event`, no `EPH1_SF`, interpreter `~/.venvs/jomission058/bin/python`, BLAS threads 1, run alone.
- **Engine.** `JAXFNE_SITE=~/.cache/claude-tmp/jaxfne_site_41beee6`, rebuilt as recorded in `docs/receipts/eph1_engine_parity_2026-12-02.md`: `git archive 41beee6 jaxfne` (208 files, equal to `git ls-tree -r 41beee6 jaxfne`). Its `SOURCE.txt` line must equal the `jaxfne_source` of `eph1_off_n4000_s1_T8.json`.
- **Code.** `scripts/lansa_nulls_qual.py run` calls `run_e2_stack.main` unchanged, with two differences:
  - `OUT` is redirected to `results/lansa_nulls/qual/`, so nothing in `results/laminar_e2` is written.
  - The spike array passed to `jax.block_until_ready` is saved as packed bits (`qual_full_spikes.npz`).

## Checks (all must pass)

| id | check | pass |
|---|---|---|
| Q0 | engine site | 208 files under `jaxfne/`, equal to `git ls-tree -r 41beee6 jaxfne` by path and blob (checked by shell when the site is built; recorded in the receipt); `SOURCE.txt` line non-empty, naming 41beee6, equal to the record's; the `check` process (run with the same `JAXFNE_SITE`) loads that same site |
| Q1 | rerun fidelity | the qualification npz SHA-256 equals `fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836` (t8b_ref s1 = eph1_off s1) |
| Q2 | full spikes match the run | per-block sums of the saved spikes equal `counts` in the npz exactly; the saved spikes at the sampled cells equal the npz rasters exactly |
| Q3 | independent construct | `scripts/lansa_nulls_qual.py check` (separate process) rebuilds the model; `cs.edge_table` equals the record's `edges` |
| Q4 | independent g | g from the saved spikes and the rebuilt W, filtered by the check script's own recursion (2 ms delay, per-column τ), matches the npz `g_nS` with max relative error ≤ 1e-5 per column over t ≥ 2 s |
| Q5 | known negative | g from the same spikes with W rebuilt at seed 2 fails Q4 (max relative error > 1e-3) |

Scope of Q4: W comes from `cs.lfp_weights`, and the delay and step from `caminos_e0`, the same code as the runner. Only the spike-to-g recursion is written separately. Q4 therefore qualifies the null's spike-to-g path given the runner's W definition. It does not test `lfp_weights` itself.

Amendment, before `check` ran (reviewer minors, 2026-12-04): Q0 is tightened as above. No criterion was loosened.

## Stop states

- Any check fails: STOP. The failure is reported, and Test 1 is not sealed.
- Q1 fails but Q2–Q5 pass: STOP and report. The rerun is not bitwise, so the qualification does not bind to the stored runs.

## Outputs

`results/lansa_nulls/qual/`:
- the runner's npz and json (tag `qual_t8bref_s1_T8`);
- `qual_full_spikes.npz` (untracked; SHA-256 recorded);
- `qual_report.json` with Q0–Q5, the git SHA and the engine source line.

The outputs stay out of Pages. No omission data.
