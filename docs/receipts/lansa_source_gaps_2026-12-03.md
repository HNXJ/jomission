# LANSA source gaps and figure fonts (2026-12-03)

Closes or narrows the source gaps of `paper/jomission_lansa/evidence/keeper_receipt_2026-12-01.md` (Source gaps)
and finding m6 of `paper/jomission_lansa/evidence/m5_review_2026-12-03.md`. Checks by two Claude worker subagents in
a shared clone at f5371b3 (lfs_rule, B1, window) and read-only at e4318d8 (fonts); results re-read by the dispatcher.

| gap | status | evidence |
|---|---|---|
| Mazzoni 2015 delay 6 ms and coefficient 1.65 | resolved for the constants; GABA sign conflict open | `docs/receipts/mazzoni_rws_sign_2026-12-03.md` |
| lfs_rule.json (R4) from motif JSONs only in WIP 21b2697 | resolved: regenerates byte for byte | below |
| B1 command for the clean fresh-seed values | partial: generators identified, full rerun needs gitignored arrays | below |
| 1 s window (now `methods.tex:208`) | resolved: the model scorer's window | `scripts/e2_scorer.py:57`, `mf.cross_spectra(x, 1000.0, 1000)`: 1000 samples at 1 kHz after 1 ms binning (`:50`) and the 2 s discard (`:49`); also `scripts/e2_motif_figure.py:220`. Check: an 8 s run leaves 5.994 s, 5 windows, a 12 s run 9.994 s, 9 windows, as `n_windows` 5 (`lfs_n4000_s2`) and 9 (T1 s4) in the verdicts. The manuscript states no LANSA window. |

## lfs_rule.json

Inputs (`scripts/e2_ladder_rule.py:6-9, 34-35`): `<TAG>_verdict.json` (`r_proto`) and `<TAG>_motif.json`
(`sum_over_cells.peak_hz_unit`), N 1000, 2000, 4000, seeds 1-3. The nine missing motif JSONs were restored with
`git show 21b2697:results/laminar_e2/<file>`; `python scripts/e2_ladder_rule.py` (rc 0) rewrote the tracked file;
`cmp` against f5371b3's blob rc 0. SHA-256 of lfs_rule.json:
`d3bd67753aa59855dc75dce1b6a299852edfc6600d5771c069a4f866de814558`.

| tag | motif.json SHA-256 (from 21b2697) | verdict.json SHA-256 |
|---|---|---|
| lfs_n1000_s1 | 90e0abc4f0720cd99973f66ec17515cbdceaac762a6aa30ef27d71847686e6f8 | d6e5d39eef5ef5723cee80280bddaa714b321382a74db52e4c78e4fc49e13693 |
| lfs_n1000_s2 | b9ddea1dc2204d44f8209d45bc888b3fc908ea1d9e082824a34af91c0d73d8ec | 834607a33812bfbae4057fb686b91a139da4baade4d26a14f0bd24628ac6ec71 |
| lfs_n1000_s3 | 159b1f72f808c58c18c1c5a5cc8359694db43f1678eef3de05e827dee5e1fcda | 67888f7619f23d063bf3a9d78b40cb3356d4d6455622e89172fc0b7d36516067 |
| lfs_n2000_s1 | eea4067d3165a603a675b2d43c8942e0cfedf2b26f24706487cc82587f58fabd | 283973ac98b740bca9fca5c8fdc3d56401bb45f5764ad5d45d9828c2ab0f839d |
| lfs_n2000_s2 | 1392d69999ebcb16a39e176e00f6d156056ff45de12d95fe9aacf157202d3b0c | a77ed954ac9f5df0160b9063a790b35c697c7c3d19c722b5ca4c73712178a375 |
| lfs_n2000_s3 | a853f8e436273512dabfbac24234ce261ead24700ee1f4caa6b5ec80ff88cdd9 | f4e29f4a2ebceae4f0b805f04d3b9f54c46c715ce82d9029028d8c5bc5dfb9be |
| lfs_n4000_s2 | 3774ea4f7cbdda6a31b6c91f2473511ea50fd172733fb2e8b60e48705ecc2b4d | e4647d4db855287b91e99c4ac57c4b78c3955752150fa41beb1e6d0b0b4b3c5c |
| lfs_n4000_s3 | 446db7d7dd14c00ff56e43df3a80ba8658188312eb8c4f4c54e2db1958ee71cf | d371f59ec49ede58bb21655df02a4b5a02ce077d313cd773b9479d6b5dfca35f |
| sw_n4000_dens_k1_kd1_sst15_s1_T8 | 2b3e291788ec658490d27d67b69b4cc14c314940bde75aaad7b291c2e6022b21 | 54bf85cad8591c5c8feaf949450b7511d493aaffd9d371a1b3d4720427296332 |

## B1 (clean fresh-seed values)

`paper/jomission_lansa/data/{mid_gamma,readout_sensitivity,readout_joint}_clean_01891ac.json` enter in one commit,
80e43ec. Generators: `scripts/e2_mid_gamma.py OUT TAG...`, `scripts/e2_readout_sensitivity.py OUT TAG...`,
`scripts/e2_readout_joint.py OUT`, unchanged since 01891ac (`git diff --quiet`, rc 0); tag order in each JSON gives
the argv order (INFERRED). The clean T1 `.npz` arrays they read are gitignored and on the run host only
(`results/laminar_e2_confirm_rerun_01891ac/PROVENANCE.md`; `run_confirm_chain.sh:17`), so the clean values were not
regenerated. On the tags whose arrays are present (sw s1, lfs_n4000 s2, s3), both scripts reproduce the tracked
values: mid gamma 9 of 9 equal, readout sensitivity 89 of 89 leaves equal. readout_joint not run (needs the clean T1
arrays). Status: command identified, output reproduction unverified for the clean seeds.

## Figure fonts (m6)

Text width 489.10 pt = 6.768 in (`main.log`). Printed pt = declared pt × printed width / figsize width.

| figure | script (font, figsize) | figsize w (in) | printed w (in) | min printed pt | element |
|---|---|---|---|---|---|
| 1E | `scripts/e2_circuit_schema.py:40,81` | 6.768 | 6.768 | 6.0 | panel D x-label, E legend |
| 2 | `scripts/e2_paper_block.py:72,81,610` | 7.2 | 6.768 | 6.03 | bottom note |
| 5D | `scripts/e2_concept_panels.py:32,85` | 6.768 | 6.768 | 6.5 | panel C legend, title; D settings |
| 6 | `scripts/e2_t8_atlas.py:42-45` | 6.8 | 6.768 | 5.97 | ticks, colorbar ticks |
| S4 | `scripts/e2_t1_atlas.py:50-54` | 6.092 | 6.091 (was 5.753) | 6.0 (was 5.67) | ticks, colorbar ticks |

Fixed: Fig S4 printed at 0.85 linewidth while its script sizes it for 0.90 (`e2_t1_atlas.py:53-54`); now 0.90, with
the panel gaps cut to fit the page (build: 0 warnings, 0 overfull, 52 pages). Not changed: every figure has text
below 7 pt and Fig 6 sits at 5.97 pt; raising sizes needs regenerated PNGs, and the committed PNGs do not reproduce
byte for byte on this host (font fallback; `backmatter.tex`), so that is a figure-regeneration task, not a text edit.
Sizes are declared, not rendered glyph extents.
