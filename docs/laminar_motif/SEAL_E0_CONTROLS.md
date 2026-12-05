# Seal: E0 Sealed-Raster Controls (additive receipt, lineage `e0_controls`), 2026-12-04

## Authority
- **Owner order in chat 2026-12-04 (Hamm):** "D2: Complete the missing E0 sealed-raster controls as an additive receipt."
- **Seal reference:** `docs/laminar_motif/E0_SEAL.md` Gate 4 (converter known-answer check and rate-matched Poisson null).
- **Class:** Additive verification receipt on the sealed E0 counts and their count-validated reconstructed full spike rasters. Original `results/laminar_e0/e0_result.json` stays unchanged.

## Inputs (SHA-256 locked to `docs/laminar_motif/open51_a1/output_files.sha256`)
- Sealed E0 count arrays (`/mnt/f/repo_salvage_2026-11-10/jomission/E_repos__wt_jomission-handoff.loose/results/laminar_e0/`):
  - `e0_seed1_counts.npy`: `ac5a4415af817472262c57bc272657770927ed4ff1382b93c7ff94d2de3966a7`
  - `e0_seed2_counts.npy`: `f7d2a3b1a68c87ccefa19b374f79de6988053b7c981710d09119661392ac14ae`
  - `e0_seed3_counts.npy`: `e2b70bdc99ed611e2d732d8fb94a0c40978649f6550a57cfc7821af2bac95e9b`
  - `e0_seed4_counts.npy`: `9158654942bd56eec654072a26859d24e0409c56783872c0f2a517afdb249be3`
  - `e0_seed5_counts.npy`: `5549416ecd38032215409bc359573558c0bad98537b269dcf12a3d4814e97ff2`
- Count-validated reconstructed full spike rasters (`/mnt/d/tmp/_temp_o51_a1/`):
  - `R1/e0_seed1_raster.npz`: `4d1ec920dac0d7b6e4e6c565e4ab8004b5b076db9aaf46e894a5e6519c7dd28d`
  - `R3_s2/e0_seed2_raster.npz`: `8e7c83fc00d52b9f87cf74c06263dc965fb5bf82ae3541f324d2ec552274f37b`
  - `R3_s3/e0_seed3_raster.npz`: `f5d197afa88402709ef47271b40de157fb2fa004a74a6d13dcb96c3c9f1bb00f`
  - `R3_s4/e0_seed4_raster.npz`: `437145ac689f7920c429314860e280334940760a9fb09e07ec2d01222a84ccc9`
  - `R3_s5/e0_seed5_raster.npz`: `29d98b0cf26863b41144d2b67964f20e8a7250e5e1ca4d01204b7ecc346172f9`
- Unchanged code: `jomission.laminar.caminos_e0.spikes_to_counts`, `jomission.laminar.caminos_analysis.analyze_run`.

## Checks (all 5 seeds; failure = STOP)
- **K1 (Converter check on full sealed E0 rasters):** `caminos_e0.spikes_to_counts(raster, SIZES)` equals `e0_seed{s}_counts.npy` element-for-element (`np.array_equal`) for all `s in 1..5`.
- **K2 (Estimand reproduction):** `caminos_analysis.analyze_run(counts, 1e-4, SIZES)` matches `results/laminar_e0/e0_seed{s}.json` (`peak_freq_E_Hz`, `lag_PV_SOM_ms`, `rates_Hz`, `oscillates`) to `< 1e-12` for all `s in 1..5`.
- **K3 (Rate-matched Poisson null on sealed E0 rates):** For each seed `s in 1..5`, generate `B = 500` independent Poisson count arrays `[120000, 3]` at that seed's exact post-discard E, PV, SOM rates (`SeedSequence(2026120402)` spawned per seed) and score with `caminos_analysis.analyze_run`. Verify 0 of `5 * 500 = 2500` null draws oscillate (`oscillates == False`), and verify two distinct RNG seeds alter the generated null counts.
- **Outputs:** `results/laminar_e0/e0_controls_2026-12-04.json` and `docs/receipts/e0_controls_2026-12-04.md`.
