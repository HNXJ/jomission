# Receipt: Test 1 `null_poisson`, independent-spike floor of the gamma map (2026-12-04, US Central)

Seal `docs/laminar_motif/SEAL_NULL_POISSON.md` (5d15bf7) governs. A retrospective sensitivity analysis: every sealed
verdict stays unchanged, and the labels below sit beside them as additive records. No omission data; not for Pages.

## Authority and provenance

- Owner orders in chat: "Execute Test 1" (2026-12-04); "Proceed with the null experiment after PROJECT_CHECK_PASS,
  remote SHA verification and confirmation that the sealed execution inputs remain unchanged" (2026-12-04).
- Gate: `scripts/project_check.py` PROJECT_CHECK_PASS at a6c3af7 (tree clean, tier-0 269 passed); `git ls-remote
  origin dev` = a6c3af7a3844f2f4188c7b009df5a8317ec5d002 before the run.
- Inputs confirmed before the run: 5 scorer files equal their blobs at 5d15bf7; 21 npz equal the seal SHA-256; 21
  run records and verdicts equal their blobs at 5d15bf7; prep weights `weights_351f6048.npz` SHA-256
  f7e6b29d…a87f5 and `weights_41beee6a.npz` 0fcefd97…f5c0a2a0 equal their prep reports. The prep that produced them
  ran from committed code 6a1ece0 with float64 W and weight hashing, the only prep that qualifies (owner,
  2026-12-04).
- Run: `python -u scripts/lansa_nulls_poisson.py nulls <work>` on vlix (CPU, 11 workers, BLAS threads 1),
  2026-12-05T00:39:07Z to 00:49:03Z, rc 0. `summary.json`: `git_head` a6c3af7, `git_dirty` false, `code_blob`
  9002eb0c (= `git hash-object scripts/lansa_nulls_poisson.py`), B 500, seed SeedSequence(20261205),
  `post_run_inputs_unchanged` true.

## Known-answer checks (all PASS; any failure would have been a STOP)

| check | result |
|---|---|
| K1 stored verdicts reproduced (21 runs) | max abs diff ≤ 4.3e-14 (T8B and controls 0.0) |
| K2 engine blobs, edges, prep weights hash | true |
| K3 mean null block totals within 4.5 SE of λ | 21 of 21 |
| K4 80 Hz modulation, depth 0.5, 20 draws | modulated mean 0.3500 > threshold 0.3387 (null mean 0.3266, SD 0.0181) |
| K5 seed sensitivity | mid gamma draw 1: 0.3592 (sealed seed) vs 0.3220 (alternate seed) |
| K6 run 4 W, W64, tau, rev equal under 351f6048 and 41beee6 | true |

Diagnostic (demoted from STOP by owner ruling 2026-12-04, "Demote to diagnostic"):
`run4_draw1_equals_K5_sealed_draw1` = true.

## Result

Holm per outcome over 21 runs (crossing: over the m = 7 runs with a true observed call). With B = 500 the minimum p is
0.0020, so the smallest Holm-adjusted p is 0.0419 for continuous outcomes and 0.0140 for crossing. Holm step-down
labels runs with larger raw p once smaller ones are rejected: raw p of labelled runs spans 0.0020–0.0399 (largest:
e2x wpeM1p25 mid-depth gamma, p 0.0399, Holm 0.0439; in the reference family, t8b_ref s2 mid-depth gamma, p 0.022).
All 7 crossing labels and all 6 reference r_gm labels have p ≤ 0.004. The seal's Power paragraph (line 171), "a run
reaches a label at m = 21 only with zero null exceedances", is a derived error; it fixes no criterion, and the labels
follow the sealed Holm rule.

| outcome | all 21 runs | reference family (runs 1–6: T8 and T8B s1–3) |
|---|---|---|
| r_ab | above 12, below 9 | above 6 |
| r_gm | below 14, not distinguished 6, above 1 | below 6 |
| mid-depth gamma | below 21 | below 6 |
| crossing_2se | above 7, untested 14 | above 5, untested 1 (T8 s2, observed false) |

Per run, observed / null mean ± SD (ddof 1), z, label:

| run | r_ab | r_gm | mid-depth gamma | crossing obs, π, label |
|---|---|---|---|---|
| t8_ref_s1 | 0.839 / -0.561 ± 0.040, +34.7, above | 0.400 / 0.486 ± 0.014, -6.0, below | 0.258 / 0.329 ± 0.017, -4.1, below | true, 0.000, above |
| t8_ref_s2 | 0.857 / -0.561 ± 0.040, +35.5, above | 0.137 / 0.479 ± 0.015, -23.1, below | 0.264 / 0.323 ± 0.017, -3.4, below | false, 0.000, untested |
| t8_ref_s3 | 0.827 / -0.566 ± 0.038, +36.6, above | 0.407 / 0.487 ± 0.015, -5.5, below | 0.231 / 0.325 ± 0.019, -5.0, below | true, 0.000, above |
| t8b_ref_s1 | 0.862 / -0.561 ± 0.039, +36.4, above | 0.330 / 0.484 ± 0.015, -10.3, below | 0.263 / 0.327 ± 0.018, -3.5, below | true, 0.000, above |
| t8b_ref_s2 | 0.861 / -0.566 ± 0.039, +36.9, above | 0.316 / 0.480 ± 0.014, -11.5, below | 0.278 / 0.319 ± 0.018, -2.3, below | true, 0.000, above |
| t8b_ref_s3 | 0.827 / -0.568 ± 0.040, +34.7, above | 0.398 / 0.491 ± 0.014, -6.7, below | 0.239 / 0.322 ± 0.018, -4.7, below | true, 0.000, above |
| t8b_dflat_s1 | 0.835 / 0.554 ± 0.112, +2.5, above | -0.820 / -0.381 ± 0.050, -8.8, below | 0.224 / 0.542 ± 0.019, -16.7, below | false, 0.012, untested |
| t8b_dflat_s2 | 0.820 / 0.560 ± 0.104, +2.5, above | -0.839 / -0.408 ± 0.052, -8.2, below | 0.163 / 0.530 ± 0.020, -18.7, below | false, 0.012, untested |
| t8b_dflat_s3 | 0.856 / 0.564 ± 0.103, +2.8, above | -0.808 / -0.387 ± 0.052, -8.1, below | 0.230 / 0.542 ± 0.020, -15.6, below | false, 0.018, untested |
| t8b_drev_s1 | 0.695 / 0.803 ± 0.024, -4.6, below | -0.852 / -0.823 ± 0.006, -5.1, below | 0.041 / 0.251 ± 0.017, -12.7, below | false, 0.060, untested |
| t8b_drev_s2 | 0.693 / 0.807 ± 0.025, -4.6, below | -0.851 / -0.820 ± 0.006, -5.1, below | 0.058 / 0.263 ± 0.017, -12.1, below | false, 0.050, untested |
| t8b_drev_s3 | 0.705 / 0.805 ± 0.025, -4.1, below | -0.852 / -0.822 ± 0.006, -5.1, below | 0.045 / 0.254 ± 0.017, -12.5, below | false, 0.084, untested |
| t8b_rflat_s1 | -0.706 / -0.582 ± 0.035, -3.6, below | 0.510 / 0.497 ± 0.014, +0.9, n.d. | 0.205 / 0.328 ± 0.020, -6.3, below | false, 0.000, untested |
| t8b_rflat_s2 | -0.717 / -0.585 ± 0.033, -4.0, below | 0.502 / 0.497 ± 0.014, +0.4, n.d. | 0.213 / 0.325 ± 0.018, -6.1, below | false, 0.000, untested |
| t8b_rflat_s3 | -0.709 / -0.576 ± 0.039, -3.4, below | 0.514 / 0.495 ± 0.013, +1.4, n.d. | 0.228 / 0.333 ± 0.019, -5.7, below | false, 0.000, untested |
| t8b_rrev_s1 | -0.739 / -0.604 ± 0.029, -4.7, below | 0.496 / 0.494 ± 0.014, +0.1, n.d. | 0.109 / 0.310 ± 0.017, -12.1, below | false, 0.000, untested |
| t8b_rrev_s2 | -0.738 / -0.609 ± 0.028, -4.6, below | 0.497 / 0.496 ± 0.013, +0.1, n.d. | 0.099 / 0.308 ± 0.017, -12.5, below | false, 0.000, untested |
| t8b_rrev_s3 | -0.740 / -0.609 ± 0.028, -4.7, below | 0.491 / 0.497 ± 0.013, -0.5, n.d. | 0.107 / 0.308 ± 0.018, -11.5, below | false, 0.000, untested |
| e2x wesM0p5 s1 | 0.553 / -0.374 ± 0.076, +12.3, above | 0.643 / 0.440 ± 0.024, +8.5, above | 0.558 / 0.673 ± 0.005, -22.8, below | false, 0.000, untested |
| e2x wpeM1p25 s1 | 0.780 / -0.554 ± 0.042, +31.5, above | 0.542 / 0.579 ± 0.011, -3.3, below | 0.377 / 0.427 ± 0.024, -2.1, below | true, 0.000, above |
| e2x wpeM1p5_wepM1p5 s1 | 0.920 / -0.512 ± 0.051, +28.1, above | 0.468 / 0.567 ± 0.011, -9.4, below | 0.254 / 0.385 ± 0.022, -6.1, below | true, 0.000, above |

Figure (seal, Visualization contract): `results/lansa_nulls/poisson/fig_reference_nulls.png` (SHA-256 601693d4…c0bc94),
by `scripts/lansa_nulls_poisson_figure.py`: observed value against the null histogram per outcome for runs 1–6, and
null crossing fraction π against the observed call.

## Reading (evidence class marked)

- OBSERVED. In all six reference runs, r_ab lies 34.7–36.9 null SD above its floor; independent spikes through the
  same readout give r_ab −0.57 to −0.56.
- OBSERVED. In all six reference runs, r_gm (0.137–0.407) and mid-depth gamma (0.231–0.278) lie below their floors
  (r_gm null means 0.479–0.491; mid gamma 0.319–0.329). Independent spiking at the same block rates, through the
  same readout weights and filter, gives a higher gamma-map correlation and more mid-depth gamma than the simulated
  network.
- OBSERVED. Five of six reference runs have a true crossing_2se; independent spiking never crossed (π = 0.000), so
  each is above the floor.
- INFERRED. The reference's gamma-map agreement is not evidence of network gamma structure beyond what readout
  geometry and stationary block rates give. Its alpha-beta score exceeds that floor; the null excludes per-cell rate
  heterogeneity and rate nonstationarity (seal, "Excluded"), so the excess is not attributable to network dynamics
  specifically. How the manuscript states this is the owner's call (checklist d-016 and its pointers).
- One run of 21, e2x wesM0p5, has r_gm above its floor (z +8.5).

## Limits

- Power: B = 500 sets the floor of p. Labels are reported; p values below 0.0020 are not resolvable.
- K4 is a one-sided positive control (a planted upward 80 Hz source, passed with margin 0.011 over its threshold);
  no planted-deficit control exists for the "below" labels.
- Code: the reviewed code is 6a1ece0; the executed code c6a6d7e differs only by the owner-ruled demotion of one STOP
  to the diagnostic above, reviewed in the result review.
- Engine: K6 shows run 4's readout weights identical under 351f6048 and 41beee6; for the other runs that equality is
  ASSUMED (seal, "Engine and readout weights").
- T8 (s1–3) and T8B (s1–3) are both counted in the reference family as the seal defines it; their hosts and versions
  differ (manuscript O15).

## Outputs (registered additively in `manifests/sealed_artifacts.json` after the result review, in the commit after this receipt's)

Result review (independent, 2026-12-04): accept with additive correction; its four corrections are applied above.

`results/lansa_nulls/poisson/`: 21 per-run JSON, `summary.json`, `fig_reference_nulls.png`; the figure script; this
receipt.
