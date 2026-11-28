# Trace: results.tex lines 319-518, numeric tokens against source

Dispatcher note (2026-11-28, after the agy review): the "2 s discarded" rows (357, 438) are checkable: the T8 verdict files record `discard_s` 2.0 (for example `results/laminar_e2/t8_dflat_n4000_s1_T8_verdict.json:8`). The "highest of 59" at 478 is produced by `scripts/e2_depth_placement.py:52-54, 63-64`. Rows are not rewritten.

numeric tokens found: 459; rows: 459

Verdicts: PASS 442; DEFECT 0; UNKNOWN 17.

Scope: paper/jomission_lansa/sections/results.tex lines 319-518 at clone aa868ca (/home/hamm/workspace/dev/lansa-lane-A1b). Text was not edited. Every token of the cleaned line (digits and number words) has one row; comment tails (after an unescaped %) and label/record/file-path spans are not counted (listed below). Coverage was checked by script: the token list of each line equals its row list.

Source legend (paths relative to the clone root):
- T8 = paper/jomission_lansa/data/t8_summary.json (runs.<cond>[seed], comparisons.<cond>.<metric>)
- MG = paper/jomission_lansa/data/mid_gamma.json (runs.<tag>['mid [-0.2,0]'], observed)
- RC = paper/jomission_lansa/data/readout_capacity.json; RCL = readout_capacity_loao.json
- RJ = paper/jomission_lansa/data/readout_joint.json; RJG = readout_joint_grid.json; RJC = readout_joint_check.json
- RS = paper/jomission_lansa/data/readout_sensitivity.json
- DPL = results/laminar_e2/depth_placement.json; VER = results/laminar_e2/<tag>_verdict.json
- PS = results/viz/paper_w5/probe_summary.json; PROBE = results/viz/paper_w5/<tag>_probe_geometry.json
- DET = results/viz/t8/t8_<cond>_n4000_s1_T8_details.json; PW3 = results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json
- RUNREC = results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8.json (g_columns)
- Code constants: scripts/e2_csd.py (SIGMA_E, H, DISCARD_S, BAND, PLACEMENT, percentile); Methods = paper/jomission_lansa/sections/methods.tex (threshold 0.6 line 170, p=(k+1)/(n+1) line 323, bound 2*SD/sqrt(3) line 308)
- PROV = docs/receipts/lansa_audit_2026-11-25_provisional.md (D19, D23: CSD and frequency-fraction items with no record)

Controls (required):
- line 335: 0.23 | MG runs[ref seeds 1-3] 'mid [-0.2,0]' min | 0.230683 | PASS
- line 335: 0.26 | MG runs[ref seeds 1-3] 'mid [-0.2,0]' max | 0.264003 | PASS
- line 335: 0.04 | T8 runs[controls] mid_gamma min | 0.0352605 | PASS
- line 335: 0.23 | T8 runs[controls] mid_gamma max | 0.225529 | PASS
- Cross-source: MG reference 'mid [-0.2,0]' equals T8 ref mid_gamma for seeds 1-3 (see consistency).

| line | value as written | source path and key | value in source | verdict |
|---|---|---|---|---|
| 322 | one | wording 'one construction rule at a time': no rule-count record | no record on disk | UNKNOWN |
| 323 | one | wording 'one in-degree rule': no record | no record on disk | UNKNOWN |
| 324 | 0.79 | T8 rflat details modules S rho (0.794; M, D equal) | 0.794 | PASS |
| 324 | 2 | T8 rrev details modules S rho | 2 | PASS |
| 324 | 1 | T8 rrev details modules M rho | 1 | PASS |
| 324 | 0.25 | T8 rrev details modules D rho | 0.25 | PASS |
| 325 | 1 | T8 runs.ref tag seed (first) | 1 | PASS |
| 325 | 3 | T8 runs.ref tag seed (last) | 3 | PASS |
| 325 | 8 | T8 details run T_s (ref s1) | 8 | PASS |
| 327 | two | T8 conditions: density {dflat,drev}, SOM/PV {rflat,rrev} | 2 | PASS |
| 328 | 1 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 150 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 87 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 100 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 100 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 69 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | 89 | wording '1-150 Hz' and the frequency fractions: no per-frequency unit spectra on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D19) | no record on disk | UNKNOWN |
| 328 | one | pronoun 'whether one does': no numeric claim | no record on disk | UNKNOWN |
| 329 | 0.83 | T8 runs.ref r_ab min | 0.827433 | PASS |
| 329 | 0.86 | T8 runs.ref r_ab max | 0.85683 | PASS |
| 329 | -0.74 | T8 runs.rrev r_ab mean | -0.739386 | PASS |
| 329 | -0.72 | T8 runs.rflat r_ab mean | -0.719614 | PASS |
| 330 | 0.51 | T8 runs.rflat r_gm mean | 0.507886 | PASS |
| 330 | 0.49 | T8 runs.rrev r_gm mean | 0.492155 | PASS |
| 331 | 0.14 | T8 runs.ref r_gm min | 0.137262 | PASS |
| 331 | 0.41 | T8 runs.ref r_gm max | 0.406619 | PASS |
| 331 | -0.83 | T8 runs.dflat r_gm mean | -0.828864 | PASS |
| 331 | -0.85 | T8 runs.drev r_gm mean | -0.85188 | PASS |
| 332 | 0.21 | T8 runs.ref r_proto min | 0.21084 | PASS |
| 332 | 0.40 | T8 runs.ref r_proto max | 0.395946 | PASS |
| 332 | -0.37 | T8 runs.dflat r_proto mean | -0.367589 | PASS |
| 332 | -0.44 | T8 runs.drev r_proto mean | -0.439328 | PASS |
| 332 | 0.84 | T8 runs.dflat r_ab mean | 0.837431 | PASS |
| 333 | 0.70 | T8 runs.drev r_ab min | 0.700156 | PASS |
| 333 | 0.71 | T8 runs.drev r_ab max | 0.711785 | PASS |
| 335 | 0.23 | MG runs[ref seeds 1-3] 'mid [-0.2,0]' min | 0.230683 | PASS |
| 335 | 0.26 | MG runs[ref seeds 1-3] 'mid [-0.2,0]' max | 0.264003 | PASS |
| 335 | 0.04 | T8 runs[controls] mid_gamma min | 0.0352605 | PASS |
| 335 | 0.23 | T8 runs[controls] mid_gamma max | 0.225529 | PASS |
| 336 | 1 | T8 runs.ref crossing_2se: first crossing seed | 1 | PASS |
| 336 | 3 | T8 runs.ref crossing_2se: second crossing seed | 3 | PASS |
| 338 | three | T8 runs.ref: seeds per condition | 3 | PASS |
| 341 | 0.13 | T8 comparisons.drev.r_ab.mean | 0.133155 | PASS |
| 341 | 1.56 | T8 comparisons.rflat.r_ab.mean | 1.56055 | PASS |
| 341 | 1.58 | T8 comparisons.rrev.r_ab.mean | 1.58032 | PASS |
| 342 | 0.004 | T8 comparisons.dflat.r_ab.mean | 0.00350747 | PASS |
| 342 | three | T8 comparisons.rrev.r_gm.d: seeds with d<0 (control higher) | 3 | PASS |
| 343 | -0.1776 | T8 comparisons.rrev.r_gm.mean | -0.177629 | PASS |
| 343 | 0.1778 | Methods 2*SD/sqrt(3) of comparisons.rrev.r_gm.sd | 0.17777 | PASS |
| 343 | three | T8 comparisons.dflat.mid_gamma.d: seeds with d>0 | 3 | PASS |
| 343 | 0.056 | T8 comparisons.dflat.mid_gamma.mean | 0.0563189 | PASS |
| 343 | 0.046 | Methods 2*SD/sqrt(3) of comparisons.dflat.mid_gamma.sd | 0.0462094 | PASS |
| 343 | 3 | seed label of third d (seed 3) | 3 | PASS |
| 343 | 0.013 | T8 comparisons.dflat.mid_gamma.d[2] | 0.0129478 | PASS |
| 345 | one | pronoun 'the one with the highest E rate': no numeric claim | no record on disk | UNKNOWN |
| 345 | 0.45 | T8 runs.drev rates_E_hz.D min | 0.451541 | PASS |
| 345 | 0.51 | T8 runs.drev rates_E_hz.D max | 0.508672 | PASS |
| 346 | 1.05 | T8 runs.drev rates_E_hz.S min | 1.04764 | PASS |
| 346 | 1.11 | T8 runs.drev rates_E_hz.S max | 1.11366 | PASS |
| 346 | 0.38 | T8 runs.rflat+rrev rates_E_hz.S min | 0.380899 | PASS |
| 346 | 0.47 | T8 runs.rflat+rrev rates_E_hz.S max | 0.470124 | PASS |
| 347 | three | T8 details modules: 3 units | 3 | PASS |
| 357 | 1 | T8 runs.ref tag seed (first) | 1 | PASS |
| 357 | 3 | T8 runs.ref tag seed (last) | 3 | PASS |
| 357 | 8 | T8 details T_s (ref s1) | 8 | PASS |
| 357 | 2 | VER sw_n4000 verdict discard_s (ref s1; control runs carry no discard field) | 2 | PASS |
| 357 | four | count of modified conditions (dflat, drev, rflat, rrev) | 4 | PASS |
| 358 | 11 | RCL n_folds | 11 | PASS |
| 360 | 1 | wording '1 s rasters': no raster-window value on disk | no record on disk | UNKNOWN |
| 371 | 0.84 | T8 runs.ref r_ab mean (3 seeds) | 0.840938 | PASS |
| 371 | 0.31 | T8 runs.ref r_gm mean (3 seeds) | 0.314526 | PASS |
| 371 | 0.33 | T8 runs.ref r_proto mean (3 seeds) | 0.32775 | PASS |
| 371 | 0.25 | T8 runs.ref mid_gamma mean (3 seeds) | 0.250852 | PASS |
| 371 | 2 | T8 runs.ref crossing_2se count | 2 | PASS |
| 371 | 3 | T8 runs: seeds per condition | 3 | PASS |
| 372 | 0.84 | T8 runs.dflat r_ab mean (3 seeds) | 0.837431 | PASS |
| 372 | -0.83 | T8 runs.dflat r_gm mean (3 seeds) | -0.828864 | PASS |
| 372 | -0.37 | T8 runs.dflat r_proto mean (3 seeds) | -0.367589 | PASS |
| 372 | 0.19 | T8 runs.dflat mid_gamma mean (3 seeds) | 0.194533 | PASS |
| 372 | 0 | T8 runs.dflat crossing_2se count | 0 | PASS |
| 372 | 3 | T8 runs: seeds per condition | 3 | PASS |
| 373 | 0.71 | T8 runs.drev r_ab mean (3 seeds) | 0.707783 | PASS |
| 373 | -0.85 | T8 runs.drev r_gm mean (3 seeds) | -0.85188 | PASS |
| 373 | -0.44 | T8 runs.drev r_proto mean (3 seeds) | -0.439328 | PASS |
| 373 | 0.04 | T8 runs.drev mid_gamma mean (3 seeds) | 0.043513 | PASS |
| 373 | 0 | T8 runs.drev crossing_2se count | 0 | PASS |
| 373 | 3 | T8 runs: seeds per condition | 3 | PASS |
| 374 | -0.72 | T8 runs.rflat r_ab mean (3 seeds) | -0.719614 | PASS |
| 374 | 0.51 | T8 runs.rflat r_gm mean (3 seeds) | 0.507886 | PASS |
| 374 | 0.17 | T8 runs.rflat r_proto mean (3 seeds) | 0.173727 | PASS |
| 374 | 0.21 | T8 runs.rflat mid_gamma mean (3 seeds) | 0.210989 | PASS |
| 374 | 0 | T8 runs.rflat crossing_2se count | 0 | PASS |
| 374 | 3 | T8 runs: seeds per condition | 3 | PASS |
| 375 | -0.74 | T8 runs.rrev r_ab mean (3 seeds) | -0.739386 | PASS |
| 375 | 0.49 | T8 runs.rrev r_gm mean (3 seeds) | 0.492155 | PASS |
| 375 | 0.15 | T8 runs.rrev r_proto mean (3 seeds) | 0.145653 | PASS |
| 375 | 0.09 | T8 runs.rrev mid_gamma mean (3 seeds) | 0.0926887 | PASS |
| 375 | 0 | T8 runs.rrev crossing_2se count | 0 | PASS |
| 375 | 3 | T8 runs: seeds per condition | 3 | PASS |
| 378 | 1 | T8 runs.ref tag seed (first) | 1 | PASS |
| 378 | 3 | T8 runs.ref tag seed (last) | 3 | PASS |
| 378 | 8 | T8 details T_s (ref s1) | 8 | PASS |
| 379 | 50 | PW3 details analysis band gamma lo | 50 | PASS |
| 379 | 150 | PW3 details analysis band gamma hi | 150 | PASS |
| 379 | -0.2 | MG observed key 'mid [-0.2,0]' lower bound | -0.2 | PASS |
| 379 | 0 | MG observed key 'mid [-0.2,0]' upper bound | 0 | PASS |
| 379 | 0.85 | MG observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 382 | four | count of control conditions | 4 | PASS |
| 389 | three | RC sigma 0.15 maxr_full share length (3 sources) | 3 | PASS |
| 393 | 0.615 | RC sigma 0.15 single_M | 0.614582 | PASS |
| 393 | three | RC sigma 0.15 maxr_full share length (3 sources) | 3 | PASS |
| 394 | one | RC sigma 0.15 maxr_full eig_over_trace: count > 0.5 (rank one) | 1 | PASS |
| 395 | 50 | PW3 details analysis band gamma lo | 50 | PASS |
| 395 | 150 | PW3 details analysis band gamma hi | 150 | PASS |
| 395 | 0.853 | RC sigma 0.15 maxr_full.r | 0.853117 | PASS |
| 395 | 0.15 | RC sigma key | 0.15 | PASS |
| 396 | 0.657 | RC sigma 0.15 maxr_auto.r | 0.657221 | PASS |
| 396 | 58 | RC sigma 0.15 maxr_auto.share[S] x100 | 58.36 | PASS |
| 396 | 42 | RC sigma 0.15 maxr_auto.share[M] x100 | 41.64 | PASS |
| 396 | 0.20 | RC sigma key | 0.2 | PASS |
| 396 | 0.98 | RC sigma 0.20 maxr_full.r | 0.981461 | PASS |
| 397 | 0.84 | RC sigma 0.20 maxr_auto.r | 0.844065 | PASS |
| 397 | ten | RCL areas - 1 (training areas) | 10 | PASS |
| 397 | 0.62 | RCL sigma 0.15 auto_test_r mean | 0.624375 | PASS |
| 397 | 0.09 | RCL sigma 0.15 auto_test_r sd | 0.0875458 | PASS |
| 397 | 11 | RCL n_folds (held-out areas) | 11 | PASS |
| 397 | 0.15 | RCL sigma key | 0.15 | PASS |
| 397 | 4 | RCL sigma 0.15 auto folds test_r < 0.6 (count) | 4 | PASS |
| 397 | 11 | RCL n_folds (of 11) | 11 | PASS |
| 397 | 0.6 | Methods r_gm >= 0.6 threshold | 0.6 | PASS |
| 397 | 0.6 | Methods r_gm >= 0.6 threshold | 0.6 | PASS |
| 397 | 0.6 | Methods r_gm >= 0.6 threshold | 0.6 | PASS |
| 397 | 7 | RCL sigma 0.15 auto folds test_r >= 0.6 (count) | 7 | PASS |
| 397 | 11 | RCL n_folds (of 11) | 11 | PASS |
| 398 | 0.14 | RS runs r_gm sigma 0.15 min (12 runs) | 0.137262 | PASS |
| 398 | 0.51 | RS runs r_gm sigma 0.15 max (12 runs) | 0.505626 | PASS |
| 398 | twelve | RS count of runs | 12 | PASS |
| 399 | three | RC maxr_full share length (3 sources) | 3 | PASS |
| 402 | -0.2 | MG observed key 'mid [-0.2,0]' lower bound | -0.2 | PASS |
| 402 | 0 | MG observed key 'mid [-0.2,0]' upper bound | 0 | PASS |
| 402 | one | wording 'at one frequency': no per-frequency record | no record on disk | UNKNOWN |
| 402 | 0.853 | RC sigma 0.15 ceiling_mid.mid | 0.852779 | PASS |
| 403 | 0.15 | RC sigma key | 0.15 | PASS |
| 403 | 0.848 | MG observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 404 | 1.00 | RC sigma 0.15 ceiling_mid.coh_SM (abs) | 0.999999 | PASS |
| 404 | -0.98 | RC sigma 0.15 ceiling_mid.coh_SD (negative) | -0.976397 | PASS |
| 404 | 0.20 | RC sigma key | 0.2 | PASS |
| 404 | 0.13 | RC sigma 0.20 ceiling_mid.coh_SD | 0.125096 | PASS |
| 405 | 0.845 | RJ joint 0.15 map_mid_full.r | 0.845151 | PASS |
| 406 | 0.828 | RJ joint 0.15 map_mid_full.mid | 0.828049 | PASS |
| 406 | 0.02 | RJ eps | 0.02 | PASS |
| 406 | 46 | RJ joint 0.15 map_mid_full.share[0] x100 | 46.32 | PASS |
| 406 | 49 | RJ joint 0.15 map_mid_full.share[1] x100 | 48.68 | PASS |
| 406 | 5 | RJ joint 0.15 map_mid_full.share[2] x100 | 5 | PASS |
| 407 | 0.665 | RJG sigma 0.15 auto_mid_max | 0.664968 | PASS |
| 407 | 0.946 | RC y_mid (band-mean profile observed) | 0.945934 | PASS |
| 408 | 0.15 | RC sigma key | 0.15 | PASS |
| 409 | one | RJC sigma 0.15 key 'rank_one_grid' (label) | 1 | PASS |
| 409 | 0.0005 | bound: max |r_grid - r_opt| over sigma 0.15 and 0.20 (RJC rank_one_grid vs RJ map_mid_full) | max abs diff 0.000147048 | PASS |
| 411 | 63 | circuit ref+T1 power share S min x100 | 62.6 | PASS |
| 411 | 78 | circuit ref+T1 power share S max x100 | 78.42 | PASS |
| 411 | 50 | PW3 details analysis band gamma lo | 50 | PASS |
| 411 | 150 | PW3 details analysis band gamma hi | 150 | PASS |
| 411 | 17 | circuit ref+T1 power share M min x100 | 16.54 | PASS |
| 411 | 19 | circuit ref+T1 power share M max x100 | 19.01 | PASS |
| 411 | 46 | RJ joint 0.15 map_mid_full.share[S] x100 | 46.32 | PASS |
| 411 | 49 | RJ joint 0.15 map_mid_full.share[M] x100 | 48.68 | PASS |
| 412 | -0.06 | circuit ref+T1 real coherence min (recoh SM, SD, MD) | -0.0630593 | PASS |
| 412 | 0.27 | circuit ref+T1 real coherence max (recoh SM, SD, MD) | 0.268584 | PASS |
| 412 | 1 | RJ joint 0.15 map_mid_full.coh_SM (abs) | 1 | PASS |
| 419 | 1 | RJ circuit reference tag seed s1 | 1 | PASS |
| 419 | 3 | RJ circuit reference tag seed s3 | 3 | PASS |
| 419 | 4 | RJ circuit t1_winner_fresh tag seed s4 | 4 | PASS |
| 419 | 6 | RJ circuit t1_winner_fresh tag seed s6 | 6 | PASS |
| 421 | 0.63 | RJ circuit reference share[S] min | 0.626 | PASS |
| 421 | 0.71 | RJ circuit reference share[S] max | 0.7103 | PASS |
| 421 | 0.74 | RJ circuit t1_winner_fresh share[S] min | 0.7397 | PASS |
| 421 | 0.78 | RJ circuit t1_winner_fresh share[S] max | 0.7842 | PASS |
| 421 | 0.46 | RJ joint 0.15 map_mid_full.share[S] | 0.4632 | PASS |
| 422 | 0.18 | RJ circuit reference share[M] min | 0.182 | PASS |
| 422 | 0.19 | RJ circuit reference share[M] max | 0.1901 | PASS |
| 422 | 0.17 | RJ circuit t1_winner_fresh share[M] min | 0.1654 | PASS |
| 422 | 0.19 | RJ circuit t1_winner_fresh share[M] max | 0.1851 | PASS |
| 422 | 0.49 | RJ joint 0.15 map_mid_full.share[M] | 0.4868 | PASS |
| 423 | 0.11 | RJ circuit reference share[D] min | 0.1077 | PASS |
| 423 | 0.18 | RJ circuit reference share[D] max | 0.1839 | PASS |
| 423 | 0.05 | RJ circuit t1_winner_fresh share[D] min | 0.0504 | PASS |
| 423 | 0.08 | RJ circuit t1_winner_fresh share[D] max | 0.0819 | PASS |
| 423 | 0.05 | RJ joint 0.15 map_mid_full.share[D] | 0.05 | PASS |
| 424 | 0.22 | RJ circuit reference coh_SM min | 0.216956 | PASS |
| 424 | 0.25 | RJ circuit reference coh_SM max | 0.246532 | PASS |
| 424 | 0.18 | RJ circuit t1_winner_fresh coh_SM min | 0.176313 | PASS |
| 424 | 1 | RJ joint 0.15 map_mid_full.coh_SM (abs) | 1 | PASS |
| 425 | 0.21 | RJ circuit reference coh_SD min | 0.211435 | PASS |
| 425 | 0.26 | RJ circuit reference coh_SD max | 0.259582 | PASS |
| 425 | 0.16 | RJ circuit t1_winner_fresh coh_SD min | 0.15683 | PASS |
| 425 | 0.18 | RJ circuit t1_winner_fresh coh_SD max | 0.183667 | PASS |
| 425 | 1 | RJ joint 0.15 map_mid_full.coh_SD (abs) | 1 | PASS |
| 426 | 0.26 | RJ circuit reference coh_MD min | 0.255756 | PASS |
| 426 | 0.29 | RJ circuit reference coh_MD max | 0.28529 | PASS |
| 426 | 0.20 | RJ circuit t1_winner_fresh coh_MD min | 0.1993 | PASS |
| 426 | 0.34 | RJ circuit t1_winner_fresh coh_MD max | 0.33543 | PASS |
| 426 | 1 | RJ joint 0.15 map_mid_full.coh_MD (abs) | 1 | PASS |
| 427 | -0.06 | RJ circuit reference recoh_SM min | -0.0630593 | PASS |
| 427 | 0.08 | RJ circuit reference recoh_SM max | 0.0755938 | PASS |
| 427 | -0.03 | RJ circuit t1_winner_fresh recoh_SM min | -0.0348524 | PASS |
| 427 | 0.02 | RJ circuit t1_winner_fresh recoh_SM max | 0.0242116 | PASS |
| 427 | 1 | RJ joint 0.15 map_mid_full.coh_SM (real) | 1 | PASS |
| 428 | -0.01 | RJ circuit reference recoh_SD min | -0.0140757 | PASS |
| 428 | 0.02 | RJ circuit reference recoh_SD max | 0.0207846 | PASS |
| 428 | -0.01 | RJ circuit t1_winner_fresh recoh_SD min | -0.00604383 | PASS |
| 428 | 0.04 | RJ circuit t1_winner_fresh recoh_SD max | 0.0404488 | PASS |
| 428 | -1 | RJ joint 0.15 map_mid_full.coh_SD (real) | -1 | PASS |
| 429 | 0.10 | RJ circuit reference recoh_MD min | 0.0990443 | PASS |
| 429 | 0.19 | RJ circuit reference recoh_MD max | 0.19418 | PASS |
| 429 | 0.08 | RJ circuit t1_winner_fresh recoh_MD min | 0.0753255 | PASS |
| 429 | 0.27 | RJ circuit t1_winner_fresh recoh_MD max | 0.268584 | PASS |
| 429 | -1 | RJ joint 0.15 map_mid_full.coh_MD (real) | -1 | PASS |
| 430 | 0.32 | RJ circuit reference r_y min | 0.324381 | PASS |
| 430 | 0.48 | RJ circuit reference r_y max | 0.480584 | PASS |
| 430 | 0.48 | RJ circuit t1_winner_fresh r_y min | 0.483744 | PASS |
| 430 | 0.51 | RJ circuit t1_winner_fresh r_y max | 0.511447 | PASS |
| 430 | 0.845 | RJ joint 0.15 map_mid_full.r | 0.845151 | PASS |
| 431 | 0.21 | RJ circuit reference mid_profile min | 0.211494 | PASS |
| 431 | 0.24 | RJ circuit reference mid_profile max | 0.239428 | PASS |
| 431 | 0.18 | RJ circuit t1_winner_fresh mid_profile min | 0.180954 | PASS |
| 431 | 0.21 | RJ circuit t1_winner_fresh mid_profile max | 0.21315 | PASS |
| 431 | 0.828 | RJ joint 0.15 map_mid_full.mid (one covariance; see OPEN) | 0.828049 | PASS |
| 432 | 0.14 | RJ circuit reference r_gm min | 0.137262 | PASS |
| 432 | 0.41 | RJ circuit reference r_gm max | 0.406619 | PASS |
| 432 | 0.46 | RJ circuit t1_winner_fresh r_gm min | 0.463796 | PASS |
| 432 | 0.50 | RJ circuit t1_winner_fresh r_gm max | 0.497888 | PASS |
| 432 | 0.845 | RJ joint 0.15 map_mid_full.r (r_gm = r_gamma, one covariance) | 0.845151 | PASS |
| 433 | 0.23 | RJ circuit reference mid_map min | 0.230683 | PASS |
| 433 | 0.26 | RJ circuit reference mid_map max | 0.264003 | PASS |
| 433 | 0.19 | RJ circuit t1_winner_fresh mid_map min | 0.185582 | PASS |
| 433 | 0.23 | RJ circuit t1_winner_fresh mid_map max | 0.228734 | PASS |
| 433 | 0.828 | RJ joint 0.15 map_mid_full.mid | 0.828049 | PASS |
| 434 | 0.21 | RJ circuit reference r_proto min | 0.21084 | PASS |
| 434 | 0.40 | RJ circuit reference r_proto max | 0.395946 | PASS |
| 434 | 0.37 | RJ circuit t1_winner_fresh r_proto min | 0.365178 | PASS |
| 434 | 0.38 | RJ circuit t1_winner_fresh r_proto max | 0.377228 | PASS |
| 437 | 50 | PW3 details analysis band gamma lo | 50 | PASS |
| 437 | 150 | PW3 details analysis band gamma hi | 150 | PASS |
| 437 | 0.15 | RJ/RC sigma key | 0.15 | PASS |
| 438 | 2 | VER discard_s of the 6 circuit verdicts (all equal) | 2 | PASS |
| 442 | one | RJ joint 0.15 map_mid_full.eig_over_trace: count > 0.5 (one covariance) | 1 | PASS |
| 442 | 0.02 | RJ eps | 0.02 | PASS |
| 442 | 0.848 | MG observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 443 | one | RJ joint 0.15 map_mid_full.eig_over_trace: count > 0.5 (one covariance) | 1 | PASS |
| 444 | 0.848 | MG observed 'mid [-0.2,0]' | 0.848049 | PASS |
| 444 | 0.946 | RC y_mid (band-mean profile observed) | 0.945934 | PASS |
| 448 | 11 | RCL areas count | 11 | PASS |
| 449 | 10 | RCL areas - 1 (training areas) | 10 | PASS |
| 449 | eleventh | RCL areas count (held-out 11th) | 11 | PASS |
| 450 | 0.81 | RCL sigma 0.15 full_test_r.mean | 0.809454 | PASS |
| 450 | 0.05 | RCL sigma 0.15 full_test_r.sd | 0.0509383 | PASS |
| 450 | 11 | RCL n_folds (SD over n) | 11 | PASS |
| 450 | 11 | RCL sigma 0.15 full folds test_r >= 0.6 (count) | 11 | PASS |
| 450 | 11 | RCL n_folds (of 11) | 11 | PASS |
| 450 | 0.6 | Methods r_gm >= 0.6 threshold | 0.6 | PASS |
| 451 | 0.62 | RCL sigma 0.15 auto_test_r.mean | 0.624375 | PASS |
| 451 | 0.09 | RCL sigma 0.15 auto_test_r.sd | 0.0875458 | PASS |
| 451 | 7 | RCL sigma 0.15 auto folds test_r >= 0.6 (count) | 7 | PASS |
| 451 | 11 | RCL n_folds | 11 | PASS |
| 451 | 0.15 | RCL sigma key | 0.15 | PASS |
| 452 | 10 | RCL areas - 1 (training areas) | 10 | PASS |
| 453 | 0.93 | RCL sigma 0.15 template_r.mean | 0.93325 | PASS |
| 453 | 0.06 | RCL sigma 0.15 template_r.sd | 0.0570916 | PASS |
| 453 | three | RC maxr_full share length (3 sources) | 3 | PASS |
| 454 | 9 | derived: two folds share n_areas - 2 training areas | 9 | PASS |
| 454 | 10 | RCL areas - 1 (training areas per fold) | 10 | PASS |
| 461 | 0.6 | Methods r_gm >= 0.6 threshold | 0.6 | PASS |
| 461 | 0.6 | Methods r_ab >= 0.6 threshold (auto column) | 0.6 | PASS |
| 463 | 0.10 | RCL sigma key 0.10 | 0.1 | PASS |
| 463 | 0.469 | RCL sigma 0.10 full_train_r.mean | 0.468999 | PASS |
| 463 | 0.45 | RCL sigma 0.10 full_test_r.mean | 0.449867 | PASS |
| 463 | 0.09 | RCL sigma 0.10 full_test_r.sd | 0.0932158 | PASS |
| 463 | 0 | RCL sigma 0.10 full folds test_r >= 0.6 (count) | 0 | PASS |
| 463 | 11 | RCL n_folds | 11 | PASS |
| 463 | 0.446 | RCL sigma 0.10 auto_train_r.mean | 0.445677 | PASS |
| 463 | 0.43 | RCL sigma 0.10 auto_test_r.mean | 0.427143 | PASS |
| 463 | 0.10 | RCL sigma 0.10 auto_test_r.sd | 0.0972567 | PASS |
| 463 | 0 | RCL sigma 0.10 auto folds test_r >= 0.6 (count) | 0 | PASS |
| 463 | 11 | RCL n_folds | 11 | PASS |
| 464 | 0.15 | RCL sigma key 0.15 | 0.15 | PASS |
| 464 | 0.853 | RCL sigma 0.15 full_train_r.mean | 0.853015 | PASS |
| 464 | 0.81 | RCL sigma 0.15 full_test_r.mean | 0.809454 | PASS |
| 464 | 0.05 | RCL sigma 0.15 full_test_r.sd | 0.0509383 | PASS |
| 464 | 11 | RCL sigma 0.15 full folds test_r >= 0.6 (count) | 11 | PASS |
| 464 | 11 | RCL n_folds | 11 | PASS |
| 464 | 0.657 | RCL sigma 0.15 auto_train_r.mean | 0.657258 | PASS |
| 464 | 0.62 | RCL sigma 0.15 auto_test_r.mean | 0.624375 | PASS |
| 464 | 0.09 | RCL sigma 0.15 auto_test_r.sd | 0.0875458 | PASS |
| 464 | 7 | RCL sigma 0.15 auto folds test_r >= 0.6 (count) | 7 | PASS |
| 464 | 11 | RCL n_folds | 11 | PASS |
| 465 | 0.20 | RCL sigma key 0.20 | 0.2 | PASS |
| 465 | 0.981 | RCL sigma 0.20 full_train_r.mean | 0.981294 | PASS |
| 465 | 0.92 | RCL sigma 0.20 full_test_r.mean | 0.924755 | PASS |
| 465 | 0.04 | RCL sigma 0.20 full_test_r.sd | 0.0445975 | PASS |
| 465 | 11 | RCL sigma 0.20 full folds test_r >= 0.6 (count) | 11 | PASS |
| 465 | 11 | RCL n_folds | 11 | PASS |
| 465 | 0.844 | RCL sigma 0.20 auto_train_r.mean | 0.843958 | PASS |
| 465 | 0.80 | RCL sigma 0.20 auto_test_r.mean | 0.797241 | PASS |
| 465 | 0.07 | RCL sigma 0.20 auto_test_r.sd | 0.0721403 | PASS |
| 465 | 11 | RCL sigma 0.20 auto folds test_r >= 0.6 (count) | 11 | PASS |
| 465 | 11 | RCL n_folds | 11 | PASS |
| 466 | 0.25 | RCL sigma key 0.25 | 0.25 | PASS |
| 466 | 0.993 | RCL sigma 0.25 full_train_r.mean | 0.993286 | PASS |
| 466 | 0.93 | RCL sigma 0.25 full_test_r.mean | 0.93285 | PASS |
| 466 | 0.05 | RCL sigma 0.25 full_test_r.sd | 0.0482149 | PASS |
| 466 | 11 | RCL sigma 0.25 full folds test_r >= 0.6 (count) | 11 | PASS |
| 466 | 11 | RCL n_folds | 11 | PASS |
| 466 | 0.936 | RCL sigma 0.25 auto_train_r.mean | 0.935514 | PASS |
| 466 | 0.88 | RCL sigma 0.25 auto_test_r.mean | 0.880923 | PASS |
| 466 | 0.06 | RCL sigma 0.25 auto_test_r.sd | 0.0615677 | PASS |
| 466 | 11 | RCL sigma 0.25 auto folds test_r >= 0.6 (count) | 11 | PASS |
| 466 | 11 | RCL n_folds | 11 | PASS |
| 469 | 50 | PW3 details analysis band gamma lo | 50 | PASS |
| 469 | 150 | PW3 details analysis band gamma hi | 150 | PASS |
| 470 | 10 | RCL areas - 1 (training areas) | 10 | PASS |
| 471 | 11 | RCL n_folds | 11 | PASS |
| 471 | 10 | RCL areas - 1 (baseline training areas) | 10 | PASS |
| 472 | 0.93 | RCL sigma 0.15 template_r.mean | 0.93325 | PASS |
| 472 | 0.06 | RCL sigma 0.15 template_r.sd | 0.0570916 | PASS |
| 472 | 9 | derived: folds share n_areas - 2 training areas | 9 | PASS |
| 472 | 10 | RCL areas - 1 (training areas) | 10 | PASS |
| 477 | 1,330 | DPL sweep sw n_placements | 1330 | PASS |
| 478 | 0.38 | DPL sweep sw own.r_proto | 0.376464 | PASS |
| 478 | 0.720 | DPL sweep sw selected r_proto (selected[0]) | 0.719686 | PASS |
| 478 | 59 | DPL sweep sw n_r_ab_and_r_gm_ge_0p6 | 59 | PASS |
| 478 | 1,330 | DPL sweep sw n_placements | 1330 | PASS |
| 478 | -0.25 | DPL sweep sw selected depths[S] | -0.25 | PASS |
| 478 | -0.05 | DPL sweep sw selected depths[M] | -0.05 | PASS |
| 479 | 0.20 | DPL sweep sw selected depths[D] | 0.2 | PASS |
| 479 | 0.64 | DPL held_out r_gm min (8 runs) | 0.644545 | PASS |
| 479 | 0.84 | DPL held_out r_gm max (8 runs) | 0.84148 | PASS |
| 479 | 8 | DPL held_out run count | 8 | PASS |
| 479 | 0.6 | Methods r_ab >= 0.6 threshold | 0.6 | PASS |
| 479 | one | DPL held_out runs with r_ab >= 0.6 (count) | 1 | PASS |
| 482 | 0.725 | DPL shift_null.diag_real[0][0] (unshifted best r_proto) | 0.724926 | PASS |
| 482 | 70 | DPL shift_null.diag_real[1] (passing placements) | 70 | PASS |
| 482 | 1,330 | DPL sweep sw n_placements | 1330 | PASS |
| 482 | 20 | DPL shift_null.n | 20 | PASS |
| 482 | 12 | DPL shift_null draws with null r | 12 | PASS |
| 482 | 0.725 | DPL shift_null.diag_real[0][0] (cut value) | 0.724926 | PASS |
| 482 | 8 | DPL shift_null draws with non-null r | 8 | PASS |
| 482 | 3 | DPL shift_null draws with r > diag best | 3 | PASS |
| 482 | 0.725 | DPL shift_null.diag_real[0][0] (cut value) | 0.724926 | PASS |
| 482 | 3 | p numerator k (draws exceeding) | 3 | PASS |
| 482 | 1 | Methods p = (k+1)/(n+1): +1 | 1 | PASS |
| 482 | 20 | DPL shift_null.n (denominator n) | 20 | PASS |
| 482 | 1 | Methods p = (k+1)/(n+1): +1 | 1 | PASS |
| 482 | 0.19 | derived p = (k+1)/(n+1) from shift_null | 0.190476 | PASS |
| 482 | 20 | DPL shift_null.n (weak test, n draws) | 20 | PASS |
| 482 | four | DPL shift_null draws with passing placements > 70 (count) | 4 | PASS |
| 482 | 207 | DPL shift_null max passing placements | 207 | PASS |
| 482 | 70 | DPL shift_null.diag_real[1] (observed passing count) | 70 | PASS |
| 482 | 0.740 | DPL perm_null.SDM[0] (S-D-M) | 0.740053 | PASS |
| 482 | 0.692 | DPL perm_null.DSM[0] (D-S-M) | 0.692318 | PASS |
| 482 | three | DPL perm_null: MSD, MDS, DMS with no placement (count) | 3 | PASS |
| 483 | 0.19 | derived p = (k+1)/(n+1) = 4/21 from shift_null | 0.190476 | PASS |
| 489 | 30 | PS theta key 30 | 30 | PASS |
| 489 | 0 | PS offset key 0 | 0 | PASS |
| 489 | 0.25 | PS offset key 0.25 | 0.25 | PASS |
| 489 | 0.62 | PS M_arc.mean theta 30 offset 0 N 1000 | 0.620976 | PASS |
| 489 | 1.03 | PS M_arc.mean theta 30 offset 0 N 2000 | 1.03213 | PASS |
| 489 | 1.29 | PS M_arc.mean theta 30 offset 0 N 4000 | 1.28516 | PASS |
| 489 | 1000 | PS key N | 1000 | PASS |
| 489 | 2000 | PS key N | 2000 | PASS |
| 489 | 4000 | PS key N | 4000 | PASS |
| 489 | 0.55 | PS M_arc.mean theta 0 offset 0 N 1000 | 0.554957 | PASS |
| 489 | 0.90 | PS M_arc.mean theta 0 offset 0 N 2000 | 0.898274 | PASS |
| 489 | 1.10 | PS M_arc.mean theta 0 offset 0 N 4000 | 1.10284 | PASS |
| 490 | 0 | PS theta key 0 | 0 | PASS |
| 490 | 1000 | PS key N | 1000 | PASS |
| 490 | 2000 | PS key N | 2000 | PASS |
| 490 | 0.17 | PS M_arc.sd min (N 1000, 2000; theta 0, 30; offset 0) | 0.173307 | PASS |
| 490 | 0.21 | PS M_arc.sd max (N 1000, 2000; theta 0, 30; offset 0) | 0.213949 | PASS |
| 490 | 4000 | PS key N | 4000 | PASS |
| 490 | 0.5 | PS offset key 0.5 | 0.5 | PASS |
| 490 | 0.5 | PS offset key 0.5 | 0.5 | PASS |
| 490 | 60 | PS theta key 60 | 60 | PASS |
| 490 | 0.430 | PROBE r_proto mean (3 runs) theta 60 offset 0.5 N 1000 | 0.429828 | PASS |
| 490 | 0.480 | PROBE r_proto mean theta 60 offset 0.5 N 2000 | 0.479566 | PASS |
| 490 | 0.491 | PROBE r_proto mean theta 60 offset 0.5 N 4000 | 0.491212 | PASS |
| 490 | 1000 | PS key N | 1000 | PASS |
| 490 | 2000 | PS key N | 2000 | PASS |
| 490 | 4000 | PS key N | 4000 | PASS |
| 490 | 0.334 | PROBE r_proto mean theta 0 offset 0.5 N 1000 | 0.334071 | PASS |
| 490 | 0.387 | PROBE r_proto mean theta 0 offset 0.5 N 2000 | 0.386739 | PASS |
| 490 | 0.328 | PROBE r_proto mean theta 0 offset 0.5 N 4000 | 0.32775 | PASS |
| 490 | 0 | PS theta key 0 | 0 | PASS |
| 490 | 0 | PS offset key 0 | 0 | PASS |
| 490 | 30 | PS theta key 30 | 30 | PASS |
| 490 | 0 | PS theta key 0 | 0 | PASS |
| 490 | 0.183 | PROBE r_proto mean theta 30 offset 0 N 1000 | 0.182668 | PASS |
| 490 | 0.334 | PROBE r_proto mean theta 0 offset 0 N 1000 | 0.334071 | PASS |
| 490 | 1000 | PS key N | 1000 | PASS |
| 490 | 0.261 | PROBE r_proto mean theta 30 offset 0 N 2000 | 0.261052 | PASS |
| 490 | 0.387 | PROBE r_proto mean theta 0 offset 0 N 2000 | 0.386739 | PASS |
| 490 | 2000 | PS key N | 2000 | PASS |
| 490 | 0.217 | PROBE r_proto mean theta 30 offset 0 N 4000 | 0.216627 | PASS |
| 490 | 0.328 | PROBE r_proto mean theta 0 offset 0 N 4000 | 0.32775 | PASS |
| 490 | 4000 | PS key N | 4000 | PASS |
| 490 | 60 | PS theta key 60 | 60 | PASS |
| 490 | 0.311 | PROBE r_proto mean theta 60 offset 0 N 1000 | 0.310872 | PASS |
| 490 | 0.357 | PROBE r_proto mean theta 60 offset 0 N 2000 | 0.356932 | PASS |
| 490 | 0.223 | PROBE r_proto mean theta 60 offset 0 N 4000 | 0.223106 | PASS |
| 490 | 0 | PS theta key 0 | 0 | PASS |
| 490 | 30 | PS theta key 30 | 30 | PASS |
| 491 | 0 | PS offset key 0 | 0 | PASS |
| 491 | 0.25 | PS offset key 0.25 | 0.25 | PASS |
| 491 | 30 | PS theta key 30 | 30 | PASS |
| 491 | 60 | PS theta key 60 | 60 | PASS |
| 491 | 0.25 | PS offset key 0.25 | 0.25 | PASS |
| 491 | 0 | PS offset key 0 | 0 | PASS |
| 492 | 4000 | PS key N | 4000 | PASS |
| 492 | 0.5 | PS offset key 0.5 | 0.5 | PASS |
| 492 | 0.405 | PS delta_r.mean theta 0 offset 0.5 N 4000 | 0.405083 | PASS |
| 492 | 0.219 | PS delta_r.mean theta 30 offset 0.5 N 4000 | 0.219287 | PASS |
| 493 | 0.168 | PS delta_r.mean theta 60 offset 0.5 N 4000 | 0.168053 | PASS |
| 493 | 0 | PS theta key 0 | 0 | PASS |
| 493 | 30 | PS theta key 30 | 30 | PASS |
| 493 | 60 | PS theta key 60 | 60 | PASS |
| 493 | 4000 | PS key N | 4000 | PASS |
| 493 | 0 | PS offset key 0 | 0 | PASS |
| 493 | 0 | PS theta key 0 | 0 | PASS |
| 493 | 30 | PS theta key 30 | 30 | PASS |
| 493 | 0 | PS theta key 0 | 0 | PASS |
| 493 | 30 | PS theta key 30 | 30 | PASS |
| 493 | 0.5 | PS offset key 0.5 | 0.5 | PASS |
| 493 | +0.10 | PROBE r_ctrl mean theta 30 offset 0.5 at N 1000, 2000, 4000 (all three must round to 0.10) | 0.0995107, 0.0995107, 0.0995107 | PASS |
| 493 | 30 | PS theta key 30 | 30 | PASS |
| 493 | 0 | PS theta key 0 | 0 | PASS |
| 493 | 21 | PROBE n_bins_covered theta 0 offset 0 (all 9 runs) | 21 | PASS |
| 493 | 17 | PROBE n_bins_covered theta 30 offset 0 (all 9 runs) | 17 | PASS |
| 493 | 11 | PROBE n_bins_covered theta 60 offset 0 (all 9 runs) | 11 | PASS |
| 493 | 0 | PS theta key 0 | 0 | PASS |
| 493 | 30 | PS theta key 30 | 30 | PASS |
| 493 | 60 | PS theta key 60 | 60 | PASS |
| 494 | 0.979 | UNKNOWN: CSD corr_consistency; no CSD JSON or npz output on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D23) | no record on disk | UNKNOWN |
| 494 | 4000 | PS key N (CSD run N) | 4000 | PASS |
| 494 | 108 | UNKNOWN: alpha-trough count; no CSD JSON or npz output on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D23) | no record on disk | UNKNOWN |
| 494 | nine | RUNREC g_columns: 3 units x 3 receptors | 9 | PASS |
| 495 | 9 | UNKNOWN: CSD numerical rank; no CSD JSON or npz output on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D23) | no record on disk | UNKNOWN |
| 495 | 9 | RUNREC g_columns count (denominator) | 9 | PASS |
| 502 | 1 | T8 runs.ref tag seed (first) | 1 | PASS |
| 502 | 3 | T8 runs.ref tag seed (last) | 3 | PASS |
| 509 | 1 | CSD figure run tag: sw_n4000 ..._s1_T8 (seed 1) | 1 | PASS |
| 509 | 2 | scripts/e2_csd.py DISCARD_S | 2 | PASS |
| 510 | 108 | UNKNOWN: alpha-trough count; no CSD JSON or npz output on disk (docs/receipts/lansa_audit_2026-11-25_provisional.md D23) | no record on disk | UNKNOWN |
| 510 | 10 | scripts/e2_csd.py BAND[0] | 10 | PASS |
| 510 | 30 | scripts/e2_csd.py BAND[1] | 30 | PASS |
| 513 | 0.15 | scripts/e2_csd.py PLACEMENT gaba_sst offset (magnitude) | 0.15 | PASS |
| 513 | 0.10 | scripts/e2_csd.py PLACEMENT ampa second offset (magnitude) | 0.1 | PASS |
| 514 | 0.3 | scripts/e2_csd.py SIGMA_E (ASSUMED) | 0.3 | PASS |
| 514 | 0.05 | scripts/e2_csd.py H (ASSUMED) | 0.05 | PASS |
| 516 | 99 | scripts/e2_csd.py nanpercentile(abs(field), 99) | 99 | PASS |

DEFECT rows (text vs source, both values):
- none

Not counted in N (LaTeX labels, record IDs, figure paths; all listed with line):
- line 323: \rec{S7}
- line 327: \ref{fig:t8}
- line 328: \ref{tab:t8}
- line 340: \rec{D8}
- line 343: \rec{D9}
- line 347: \rec{D8}
- line 355: IfFileExists path line
- line 360: \rec{R11}
- line 361: \label{fig:t8}
- line 367: \begin{tabular}{@{}
- line 383: \rec{D8}
- line 384: \label{tab:t8}
- line 394: \rec{C5}, \rec{D3}
- line 405: \rec{C7}, \rec{D5}
- line 410: \rec{C15}, \rec{D10}
- line 411: \ref{tab:circuitopt}
- line 417: \begin{tabular}{lccc}
- line 444: \rec{C7}, \rec{D5}
- line 445: \label{tab:circuitopt}
- line 449: \rec{C6}, \rec{D4}, \ref{tab:loao}
- line 459: \begin{tabular}{lcccccc}
- line 473: \rec{D4}
- line 474: \label{tab:loao}
- line 480: \rec{N1}, \S7
- line 487: \ref{fig:readout}
- line 495: \ref{fig:csd}
- line 500: IfFileExists path line
- line 503: \label{fig:readout}
- line 508: IfFileExists path line
- line 516: \rec{C18}
- line 517: \label{fig:csd}
- total spans: 38. Comment-only numbers (not rendered, excluded): line 485 '§7', line 496 '§3, §4'.

Consistency checks (evidence for the aggregation rules used above):
- MG ref 'mid [-0.2,0]' vs T8 ref mid_gamma, seeds 1-3: 0
- comparisons dflat.r_ab: d = ref - control (max abs diff): 0
- comparisons dflat.r_ab: sd = sample SD of d (abs diff): 0
- comparisons dflat.r_gm: d = ref - control (max abs diff): 0
- comparisons dflat.r_gm: sd = sample SD of d (abs diff): 2.78e-17
- comparisons dflat.r_proto: d = ref - control (max abs diff): 0
- comparisons dflat.r_proto: sd = sample SD of d (abs diff): 0
- comparisons dflat.mid_gamma: d = ref - control (max abs diff): 0
- comparisons dflat.mid_gamma: sd = sample SD of d (abs diff): 0
- comparisons drev.r_ab: d = ref - control (max abs diff): 0
- comparisons drev.r_ab: sd = sample SD of d (abs diff): 0
- comparisons drev.r_gm: d = ref - control (max abs diff): 0
- comparisons drev.r_gm: sd = sample SD of d (abs diff): 0
- comparisons drev.r_proto: d = ref - control (max abs diff): 0
- comparisons drev.r_proto: sd = sample SD of d (abs diff): 0
- comparisons drev.mid_gamma: d = ref - control (max abs diff): 0
- comparisons drev.mid_gamma: sd = sample SD of d (abs diff): 3.47e-18
- comparisons rflat.r_ab: d = ref - control (max abs diff): 0
- comparisons rflat.r_ab: sd = sample SD of d (abs diff): 0
- comparisons rflat.r_gm: d = ref - control (max abs diff): 0
- comparisons rflat.r_gm: sd = sample SD of d (abs diff): 0
- comparisons rflat.r_proto: d = ref - control (max abs diff): 0
- comparisons rflat.r_proto: sd = sample SD of d (abs diff): 0
- comparisons rflat.mid_gamma: d = ref - control (max abs diff): 0
- comparisons rflat.mid_gamma: sd = sample SD of d (abs diff): 1.73e-18
- comparisons rrev.r_ab: d = ref - control (max abs diff): 0
- comparisons rrev.r_ab: sd = sample SD of d (abs diff): 0
- comparisons rrev.r_gm: d = ref - control (max abs diff): 0
- comparisons rrev.r_gm: sd = sample SD of d (abs diff): 0
- comparisons rrev.r_proto: d = ref - control (max abs diff): 0
- comparisons rrev.r_proto: sd = sample SD of d (abs diff): 0
- comparisons rrev.mid_gamma: d = ref - control (max abs diff): 0
- comparisons rrev.mid_gamma: sd = sample SD of d (abs diff): 0
- probe_summary mean == mean of 3 per-run files, M_arc and delta_r (all N, theta 0/30/60, offsets): 2.22e-16

OPEN (not settled here; decision or source needed):
1. UNKNOWN, CSD (lines 494, 495, 510: 0.979, 108 troughs, rank 9): no CSD JSON or npz output on disk; PROV D23 records the same gap. Not recomputed (packet: no compute runs). Source needed: the run record of scripts/e2_csd.py output (corr_consistency, n_troughs_all, rank_true).
2. UNKNOWN, frequency fractions and band (line 328: 1-150 Hz, 87-100%, 100%, 69-89%): no per-frequency unit spectra on disk (PROV D19). Source needed: the per-frequency dominance table of the T8 runs.
3. UNKNOWN, line 360 '1 s rasters': no 1 s raster window found. scripts/e2_paper_block.py WINDOW_S = 2.0 is the raster window of the block (2 s after the discard), and the 1 s WIN_S in jomission/laminar/caminos_analysis.py is a Welch window, not a raster. Source needed: the V1 raster script or its record.
4. UNKNOWN, wording (lines 322, 323, 345, 402, 328 'one'): design or pronoun uses of 'one' with no numeric record. Reviewer decision: keep as wording, or reword in the text (not edited here).
5. Line 431 optimum 'mid-depth gamma, band-mean profile' = 0.828: the only key is RJ joint 0.15 map_mid_full.mid, the same value as line 433. It matches only because the caption states one covariance gives r_gm = r_gamma and mid_profile = mid_map. No separate band-mean-profile key exists for this solution. Decision: keep, or add the key.
6. Line 478 '0.720, the highest of the 59 placements': the 59-placement set is not stored in depth_placement.json, so 'highest of the 59' is not checkable. Value 0.720 = sweep.sw selected[0] (0.71969).
7. Line 480 comment says depth_placement.json is 'untracked'. git ls-files lists results/laminar_e2/depth_placement.json as tracked at aa868ca. The comment is wrong or the file is untracked elsewhere. Owner-held; not edited.
8. Lines 357, 438 '2 s discarded': only the six circuit verdicts (ref seeds 1-3, T1 seeds 4-6) carry discard_s;the twelve control T8 runs have no discard field on disk. Scope of PASS is those records.
9. Line 493 '+0.10' (control at 30 deg, offset 0.5): not tied to one N in the text; PASS requires all three N to round to 0.10 (see row values).
10. Probe aggregation (lines 489-493): the per-N values are means over the three runs named in PROBE_RUNS; the summary has n = 3 per cell, and the consistency check above confirms probe_summary equals those means.

Checks performed by the script: token coverage per line (N == M); value formatting with ROUND_HALF_UP at the text's decimal places; sign by the text's minus sign where the sign is written; word counts by value; LFS pointers: none among the JSON sources read.
