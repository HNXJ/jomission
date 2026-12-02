# T1 fresh-seed confirmation, clean rerun (seeds 4-6, 12 s)

Owner decision 9415 (2026-11-30): clean rerun authorized. Protocol: `docs/laminar_motif/SEAL_T1.md`, Confirmation
(seeds 4-6, 12 s, config frozen, pass = all three seeds pass). Nothing in the configuration, thresholds or stopping
rules was changed. Originals: `results/laminar_e2/t1_confirm_kd1p41_sst15_sstd21_n4000_s{4,5,6}_T12*` (not replaced).
The original outputs that are not tracked here (`.npz`, `_motif.json`, `_similarity.json`, `.log`, `_motif.png`) are in
`/mnt/d/cowork/jomission/results/laminar_e2/`; their receipts and verdicts are byte-identical to the tracked copies.

## Code and inputs

| Item | Value |
|---|---|
| Source commit (run) | `01891acdfd7be6318736446bd4a88acce6ada52a`, clean clone per seed, `git_dirty=false` in every receipt |
| Control commit | `b0b7fb84fbe24fe2f296e7404015d8c21f18c748` (the original dirty run's base), clean clone per seed, `git_dirty=false`; folder `results/laminar_e2_confirm_control_b0b7fb8/` |
| JaxFNE | 0.5.9, commit `351f6048c2f80b32dcaf27d47e59c3c22507eef6`, side install via `JAXFNE_SITE` (a clone at that commit; the editable repo at `/mnt/e/repos/jaxfne` is at 2364fb6 and was not used) |
| Python | 3.14.4, `/home/hamm/.venvs/jaxfne/bin/python` |
| jax / jaxlib | 0.10.2 / 0.10.2 |
| numpy / scipy | 2.4.6 / 1.17.1 |
| Host | Linux 7.0.0-44-generic x86_64; Intel i9-10920X (24 threads), 184 GB RAM |
| Devices | `JAX_PLATFORMS=cpu` (receipt `jax_devices = ["cpu:0"]`, as the original) |
| Edge delivery | `JAXFNE_EDGE_DELIVERY=event` (as the original) |
| BLAS/XLA thread pins | none set; three runs ran concurrently |
| Layout | `e2_3unit_n4000_dens_k1_kd1p41_sst15_sstd21`; T = 12 s; dt = 0.1 ms; seeds 4, 5, 6 |
| Input hashes | `docs/laminar_motif/data/lansa_density_X.json` sha256 `7daccf31a2a83c887eb2e63c54c2fec58180f027a032ab6ed38ed7c04ae0708d`; `lansa_lfp_Y.json` sha256 `7b93510bf065fa654b50852904ee6a36a9757b3fff54850ef23b99957524ddcc` |
| Scoring chain | `e2_motif_figure.py <tag> 2`, `e2_motif_similarity.py <tag>`, `e2_scorer.py <tag>` (as `run_e2_scored.sh`, with the venv interpreter instead of `/usr/local/bin/python3`) |
| Driver | `run_confirm_chain.sh` (copied here; one call per seed, each in its own clone) |

Wall time per run: 288.3 to 289.5 s (three concurrent runs). Start 2026-12-01T03:55:57Z, end 04:00:55 to 04:00:56Z.

## Checks before the full runs

- Smoke (seed 4, 1 s, pinned JaxFNE, `git_dirty=false`): every structural receipt field equals the original receipt,
  including `edges` (33 keys).
- Full runs: `run_rc=0`, `chain_rc=0` for all three seeds.
- Full receipts vs original, seeds 4-6: `layout`, `units`, `depth_rel_L4`, `dt_ms`, `p_inter`, `k_inter`, `rho`,
  `sizes`, `edges`, `tau_sst_e_ms`, `modifiers`, `p_local`, `triple_drive`, `g_columns`, `g_reversal_mV`, `g_tau_ms`,
  `lfp_proxy`, `edge_delivery` are equal (`COMPARE_orig_vs_rerun.txt`; `edges` recomputed by the independent check).
- Clean control at `b0b7fb84`: its counts, LFP, conductance and block-key arrays equal the rerun's for all three seeds
  (`NPZ_COMPARE.txt`, `np.array_equal`, four arrays per seed), and its verdicts equal the rerun's. An independent check
  also found all 22 arrays per file value-equal. Zip container bytes are identical for seeds 4 to 6 (`cmp` and `sha256sum` on each `.npz` pair, checked 2026-12-01), so the match holds at byte level as well as in values.

## Result (scorer verdicts)

| Seed | pass (orig / rerun) | r_ab orig | r_ab rerun | r_gm orig | r_gm rerun | r_proto orig | r_proto rerun | crossing_2se orig / rerun |
|---|---|---|---|---|---|---|---|---|
| 4 | False / False | 0.466 | 0.251 | 0.464 | 0.470 | 0.377 | 0.342 | False / False |
| 5 | False / False | 0.354 | 0.339 | 0.480 | 0.470 | 0.365 | 0.358 | False / False |
| 6 | False / False | 0.370 | 0.243 | 0.498 | 0.494 | 0.377 | 0.354 | True / True |

- Acceptance outcome: FAIL on all three seeds in both sets. The pre-registered rule (all three seeds pass) is not met.
- Effect sizes do not reproduce. r_ab changes by −0.215, −0.015 and −0.128 (rerun minus original); r_gm and r_proto
  change by less than 0.04. The control gives the same values as the rerun. Full table: `COMPARE_orig_vs_rerun.txt`.
- Seed 5 `halves.agree` is False in the rerun and True in the original (rerun r1 0.406, r2 0.309, se_diff 0.0355;
  original r1 0.373, r2 0.358, se_diff 0.0483). Recorded here; it does not change the verdict.

## Where the original and the rerun first differ

From `LOCALISE_orig_vs_rerun.txt` (original arrays from the cowork copy, rerun arrays from this folder):

- Spike counts agree exactly up to the first differing time: 0.134 s (seed 6), 0.606 s (seed 4), 4.669 s (seed 5).
  Derived from that agreement: the spike trains start from the same drive and connectivity.
- LFP first differs at 13.6, 14.0 and 19.1 ms (seeds 4, 5, 6); conductance (g_nS) at 13.6, 13.5 and 13.5 ms. The LFP
  max abs difference is 8 to 12% of the original LFP maximum (seed 4 8.9%, seed 5 11.9%, seed 6 7.9%).
- Per-unit power and the similarity r values differ throughout (motif JSON: 304 to 313 of 390 numeric leaves).

Inference (not established): the outputs agree in the inputs and the discrete spike trains, and diverge in the
continuous quantities at the start. That points to floating-point or numerical-environment differences amplified by the
network dynamics. The original's environment was a macOS host with a JaxFNE working copy at
`/Users/hamednejat/workspace/dev/_temp_jaxfne_event/jaxfne`. Its jax/jaxlib versions, its uncommitted changes and its
`jaxfne_source` are not recorded (`jaxfne_source` is null in both sets). The cause is not identified here. A sensitivity
run that perturbs float-level numerics would test the inference; it is proposed, not run.

## Limits

- The original run's uncommitted changes are not enumerated in its records (Methods states this). They cannot be recovered.
- The original host (macOS) and the rerun host (Linux) differ; the original's jax version is not recorded.
- The fresh-seed r_ab range in the manuscript discussion (0.35 to 0.47, `discussion.tex:6-7`) matches the original
  `r_ab` field (0.354 to 0.466). The clean values are 0.24 to 0.34. Which field each manuscript sentence uses was not
  checked beyond this range. This changes reported numbers, not the verdict. Which set to report is the owner's decision.

## Files

- `t1_confirm_kd1p41_sst15_sstd21_n4000_s{4,5,6}_T12.json` (receipt), `_verdict.json`, `.log`, `_motif.json`, `_similarity.json`.
- `.npz` (counts, LFP, conductances; gitignored, present on disk) and `_motif.png` (untracked, present on disk).
- `MANIFEST.sha256`: sha256 of every file in this folder.
- `COMPARE_orig_vs_rerun.txt`, `COMPARE_orig_vs_control.txt`, `NPZ_COMPARE.txt`, `LOCALISE_orig_vs_rerun.txt`.
- Scripts (text): `run_confirm_chain.sh` (driver), `compare_confirm.py` (receipt and verdict table), `compare_npz.py`
  (array equality), `localise_orig_vs_rerun.py` (first divergence and motif/similarity diffs).
