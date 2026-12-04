# Seal: Test 1, independent-spike floor of the gamma map (lineage `null_poisson`), 2026-12-04

## Authority

- **Owner order in chat 2026-12-04 (Hamm):** "Seal Test 1". Earlier the same day: "Authorize pipeline qualification using the full-spike rerun. Prepare the seal after qualification."
- **Qualification.** PASS Q0–Q5 (`docs/receipts/qual_null_poisson_2026-12-04.md`, a6ef04b). It closes the draft's open known-answer item: the run's own full spikes through the null pipeline reproduce `g_nS`.
- **Source text.** `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md` Test 1. This seal fixes the details the draft left open. Changes from the draft:
  - A "below the floor" label is added. The draft's p is two-sided, and its rule would call a significant negative z "above".
  - The seed changes from the draft's `default_rng(20261205)` for test 1 to `SeedSequence(20261205)` spawned per run.
  - Known-answer checks K1–K6 are added.
- **Review.** An independent reviewer returned REVISE in session on 2026-12-04, with four majors and six minors. This text answers all of them, and a second review precedes the commit.
- **Execution is not authorized by this seal.** It needs Hamm's explicit go, and the lineage must be named as a task: `next_authorized_task` is SCI-LANSA-GEOM-R2.
- This text is committed and pushed before any run of this lineage.

## Class

- This is a retrospective sensitivity analysis of saved runs, not prospective confirmation.
- Every sealed verdict, criterion and result file stays unchanged. Results are reported beside them as additive records.
- There is no new simulation. The only model calls are `cs.construct` and `cs.lfp_weights`, with no integration.
- No omission data is used. Outputs stay out of Pages.

## Question and estimand

**Question.** Within the model's readout, do the stored runs' gamma-map outcomes differ from what independent spiking at the same block rates gives through the same readout?

**Continuous outcome Y, per run.**
- z = (Y_obs − mean Y_null) / SD Y_null, with ddof 1.
- Two-sided p = (1 + #{|Y_null − mean| ≥ |Y_obs − mean|}) / (1 + B).

**crossing_2se (boolean), per run.**
- The null crossing probability π = #{null crossing true} / B is reported.
- If the observed call is true, the one-sided p = (1 + #{null crossing true}) / (1 + B).
- If the observed call is false, π is reported and no test is run.

## Outcomes

| outcome | definition (unchanged code) |
|---|---|
| r_ab, r_gm | `e2_scorer.band_r` on `rp_map`, image bands 10–30 and 50–150 Hz, as in `e2_scorer.verdict` |
| mid-depth gamma | `e2_mid_gamma.band_means(...)["mid [-0.2,0]"]`: gamma 50–150 Hz over contacts −0.2 to 0 of the scored map R |
| crossing_2se | `e2_motif_figure.score(...)["crossing_2se"]` on the sum-over-cells row at the figure bands, stored as `crossing_2se` in `<tag>_verdict.json` |

## Inputs: 21 distinct runs

The draft listed 25 npz files. Byte comparison finds 4 duplicate pairs:
- lfs s2 = t8_ref s2
- lfs s3 = t8_ref s3
- sw s1 = t8_ref s1
- t8a_port_ref s1 = t8b_ref s1

Each distinct npz counts once. The representative is the record with JaxFNE 0.5.9 and event delivery. A duplicate is listed for provenance only.

Because the duplicates are byte-identical, the engine their own records name (0.5.8 for lfs s2–3 and sw s1) does not enter.

| # | representative | npz SHA-256 | also equal to |
|---|---|---|---|
| 1 | t8_ref_n4000_s1_T8 | b46bffb77e27048159681077cd8dd605781b038faae3d29f3a7a7fd43e83b152 | sw_n4000_dens_k1_kd1_sst15_s1_T8 |
| 2 | t8_ref_n4000_s2_T8 | 6761f9f894dfc6a27c0b975ec0a0529405c61d654e616f92195e887694b507c0 | lfs_n4000_s2_T8 |
| 3 | t8_ref_n4000_s3_T8 | be030b165ccc133ff7fcf9c60bbabd4cfb353e7bec0a50150ae4d7ce3cf37039 | lfs_n4000_s3_T8 |
| 4 | t8b_ref_n4000_s1_T8 | fcad6c7e5a77c4992c2d86db0febad76d9493fa24d245a05aa76466ed6681836 | t8a_port_ref_n4000_s1_T8 |
| 5 | t8b_ref_n4000_s2_T8 | 7a0440e170bb8fa09d3a0a6c77c1fade8ed0c6f7f99ba10068060edaf59e92d2 | |
| 6 | t8b_ref_n4000_s3_T8 | 2a158d0f80effc6e1c568246d0d57feabbd7803f82bcdfbd3d15f4b35fcf6bd6 | |
| 7 | t8b_dflat_n4000_s1_T8 | 0e3cb18c0401ab0508b17e4e00e9c8fa500ac52c6274e009c1189a44e4cd5a84 | |
| 8 | t8b_dflat_n4000_s2_T8 | 474c933f476078b17060ed5dfd4dddec327941a957ff0ed506b4e57596fec7fb | |
| 9 | t8b_dflat_n4000_s3_T8 | b9f014fb4a5c6022f71cbaf886f11d58ce62d4f12ec31e320ed76b9b88437170 | |
| 10 | t8b_drev_n4000_s1_T8 | c6da6012f56ef86c044f55c2467ec007153725d2b716ca631802b72a152f18fd | |
| 11 | t8b_drev_n4000_s2_T8 | 3155341ea26a2e2b8c8cfb7d846f1b6752166da67f67c6ecd41a8dc538744ca8 | |
| 12 | t8b_drev_n4000_s3_T8 | 5b0bbde2624b6cb274e3432e63adaf840e8f1c69e381002dec3333fb87f67528 | |
| 13 | t8b_rflat_n4000_s1_T8 | 314eb6a33c527a192f56ecf2823d31706dbaacff3f206a159e32acf416e33753 | |
| 14 | t8b_rflat_n4000_s2_T8 | 6ad14a2996b8d5c6168066175d96bdd1862e2d876066afa8bff7b13db5a933fe | |
| 15 | t8b_rflat_n4000_s3_T8 | fa552394ba4d51e217b4c43316c6262b7f7c2c1ae2f87c3c52ed3f33b5769614 | |
| 16 | t8b_rrev_n4000_s1_T8 | 79517c4f2e546dada6bd87023550efab53ecb8c36b4abfe751b33cad0260343e | |
| 17 | t8b_rrev_n4000_s2_T8 | 3e295fab7f74be93471cabbf9a01a892ec7b3c32b1744df4b0b7488eb10fe7ce | |
| 18 | t8b_rrev_n4000_s3_T8 | aae7f6ab56b3bf53f7cb6dca36aeb8ecc6c702e8c97712db9e56a608b34260c9 | |
| 19 | e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8 | 18913696469592b9b88f0bc190671e64e522da0a5eb4b3873c45f5f5bc36b10e | |
| 20 | e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8 | fcbda0f35870c9fd5a068987b759ce96f7366cd99f9e7f0a77c56255755fec44 | |
| 21 | e2x_weeM1p68_wesS0p5_wpeM1p5_wepM1p5_kd1p41_n4000_s1_T8 | 07f518b99b11bdf3c60f32235063d0db65dba6a4b38c11a3e62b53bbe2119f2b | |

**File locations**
- npz and records: runs 1–18 are in `results/laminar_e2/`, and runs 19–21 are in `paper/jomission_lansa/data/weight_runs/`.
- Stored verdicts: all 21 `<tag>_verdict.json` files are in `results/laminar_e2/`.

**Tracking.**
- The npz for runs 1–3 and 19–21 are tracked. The npz for runs 4–18 are untracked, so their hashes above are binding.
- All 21 records and all 21 `<tag>_verdict.json` are tracked. K1 and K2 use their blobs at this seal's commit.

**Engine named by the records**
- All 21 records have `jaxfne_version` 0.5.9 and `edge_delivery` event.
- Runs 1–3 and 19–21 give `jaxfne_git_sha` 351f6048c2f80b32dcaf27d47e59c3c22507eef6.
- Runs 4–18 have `jaxfne_git_sha` null. They name 351f6048 only through the `jaxfne_file` path of a site directory, `~/.cache/claude-tmp/jaxfne_site_351f6048`, which is mutable.

**Dirty-tree records.** Runs 1–3 and 21 have git-dirty records. That is stored provenance and stays unchanged here.

## Engine and readout weights

**Qualification vs this lineage.** The qualification ran under JaxFNE 0.5.10 (41beee6). Its rerun of run 4 reproduced run 4's npz byte for byte (Q1). Q4 then showed that W from that build, applied to the full spikes, reproduces `g_nS`. This lineage builds W under 351f6048, the engine the records name.

**K6 (run 4).**
- Check: W, τ and reversal built under 351f6048 must equal, element for element, those built under 41beee6 for the qualified run.
- Pass: exact equality. Both builds run the same `lfp_weights` code on the same edges, so equality is expected (inferred, not yet run). A mismatch is a STOP, not a tolerance change.
- Effect: this ties the 351f6048 readout to the Q4-verified one.

**Runs other than 4 (ASSUMED).** No stored data ties W to `g_nS` for any run but run 4: the npz keep 300 rasters per block, not full spikes. For these runs, correctness of W rests on two things:
- K2 edge equality;
- the same `lfp_weights` code that K6 verifies on run 4.

This is a stated limit.

## Procedure, per run

1. **Inputs.** Load the npz and its record. The npz SHA-256 must equal the table, else STOP.
2. **Rebuild the model.**
   - Engine: `JAXFNE_SITE` is a fresh `git archive 351f6048 jaxfne` site. Its file count and blobs must equal `git ls-tree -r 351f6048 jaxfne`.
   - Call `cs.construct` with the arguments `run_e2_stack.main` uses, taken from the record's layout, seed and modifiers.
   - `cs.edge_table` must equal the record's `edges`, else STOP (Q3 of the qualification).
   - W, τ and reversal come from `cs.lfp_weights`.
3. **Rates.**
   - For each block k (unit × E/PV/SOM, in `block_keys` order): r_k = Σ_{t ≥ 2 s} counts[t, k] / (N_k · 6 s).
   - N_k comes from the record's `sizes`.
4. **Null draws, b = 1..B, B = 500.**
   - For each block, at each 0.1 ms step of the full 8 s, draw n ~ Poisson(N_k r_k dt). Assign each of the n spikes to a cell drawn uniformly, with replacement, from the block.
   - By superposition, this is exactly N_k independent homogeneous Poisson processes at rate r_k. Two spikes may fall on one cell in one step.
   - X[t] = Σ over that step's spikes of W[cell].
   - g is the 2 ms-delayed exponential filter with per-column τ, the recursion qualified in Q4 (`scripts/lansa_nulls_qual.py:g_from`).
   - The 0–2 s draws only fill the filter state, because scoring discards 2 s.
5. **Scoring.**
   - Score g exactly as the stored `g_nS` is scored: `rws` (V_ref −65 mV, α 1.65, delay 6 ms), 2 s discard, 1 ms bins, `cross_spectra` (1 s windows), `rp_map`, `band_r`, `e2_motif_figure.score`, `e2_mid_gamma.band_means`.
   - All scoring writes go to a scratch directory, never to an input directory.
6. **RNG.**
   - Run i (table order, 0-based) uses one generator, `default_rng(SeedSequence(20261205).spawn(21)[i])`.
   - Draws b = 1..B are taken in sequence from it. Within a draw, blocks are taken in `block_keys` order and steps in time order.

**Excluded, as stated limits:**
- the external Poisson drive, which is not in `g_nS` for the stored runs either;
- per-cell rate heterogeneity;
- rate nonstationarity.

## Known-answer checks (any failure is a STOP)

**Order.**
- K1, K2, K5 and K6 run before any null draw.
- K3 and K4 then run on run 4.
- The other 20 runs start only after both pass. K3 then repeats for each run.

| id | check | pass |
|---|---|---|
| K1 | Scoring path | For all 21 runs, the null code's scoring path is fed the stored `g_nS`. It must reproduce `<tag>_verdict.json` r_ab, r_gm and r_proto to 1e-9, and crossing_2se exactly. It must also reproduce mid-depth gamma to 1e-9. The reference is `e2_mid_gamma.band_means(rp_map(...))` on `e2_scorer.unit_spectra` of the same npz, which is read from a scratch copy for runs 19–21, since `e2_mid_gamma.main` reads only `results/laminar_e2`. |
| K2 | Engine and edges | The engine site blobs equal 351f6048. The edge tables equal the records for all 21 runs. |
| K3 | Rate match | Per run and block, let λ_k = N_k r_k · 8 s and let m̄_k be the mean spike total over B draws. Pass if \|m̄_k − λ_k\| ≤ 4.5 √(λ_k / B) (analytic Poisson SE). Over 189 checks, the chance of a false STOP is ≤ 189 · 6.8e-6 ≈ 1.3e-3 (derived). |
| K4 | Positive control | Run 4 only, 20 draws. All M E cells are modulated in phase at 80 Hz, inside the 50–150 Hz gamma band: rate r(t) = r(1 + 0.5 sin 2π·80t), sampled as Poisson(N r(t) dt) per step. The generator is `SeedSequence(20261205).spawn(22)[21]`. Pass: the mean of the 20 modulated mid-depth gamma values exceeds the run-4 null mean + 3 SD_null / √20. Fail means the floor test is insensitive to a planted gamma source. |
| K5 | Seed sensitivity | Draw 1 on run 4 from `default_rng(SeedSequence(20261206).spawn(21)[3])` must differ in mid-depth gamma from draw 1 under the sealed seed. |
| K6 | Readout weights | As in "Engine and readout weights". |

## Decision (a sensitivity result; sealed verdicts unchanged)

**Multiplicity.** Holm, family-wise α 0.05 per outcome, applied:
- across the 21 distinct runs for each continuous outcome (r_ab, r_gm, mid-depth gamma);
- for crossing_2se, across the m runs whose observed call is true. m depends on the data and is reported.

**Labels for continuous outcomes.**
- "above the independent-spike floor": Holm-adjusted p < 0.05 and z > 0;
- "below the floor": Holm-adjusted p < 0.05 and z < 0;
- otherwise, "not distinguished from the floor".

**Labels for crossing_2se.**
- "above the floor": Holm-adjusted p < 0.05 with the observed call true;
- "not distinguished": the observed call true and the Holm-adjusted p ≥ 0.05;
- "untested": the observed call false.
- No "below" label exists for this outcome.

**Power (derived).** With B = 500, the minimum p is 1/501 = 0.0020. Holm over 21 runs needs p ≤ 0.05/21 = 0.0024 for the smallest p. A run reaches a label at m = 21 only with zero null exceedances.

**Reporting.**
- Each label is reported beside the run's sealed verdict, which stays unchanged.
- The summary gives the count of runs per label for each outcome, with the reference family (runs 1–6) reported separately.

## Stop states

- Any STOP above: an input hash mismatch, an engine or edge mismatch, or a failure of K1–K6.
- NaN in any primary statistic, or SD_null = 0.
- A change after this seal's commit to any scorer file: `e2_scorer.py`, `e2_motif_figure.py`, `e2_mid_gamma.py`, `caminos_stack.py` or `lansa_nulls_qual.py`.
- Any input npz, record or verdict file that differs in bytes after the run. `e2_scorer.verdict` writes `<tag>_verdict.json` into its results directory, so the null code never calls it on an input directory.

A STOP reports and waits. No criterion changes after a result exists.

## Code and outputs

**Code.**
- `scripts/lansa_nulls_poisson.py` is written after this seal.
- Before execution, a non-writer reviews it against this text.
- The result records that file's blob.

**Outputs.** These are registered additively after review:
- `results/lansa_nulls/poisson/<run>.json`: config, hashes, null summaries and per-draw outcome arrays;
- `results/lansa_nulls/poisson/summary.json`;
- a receipt in `docs/receipts/`.

**Cost (derived).** 21 runs × 500 draws. Each draw makes about 10^6 spike assignments and one scoring pass. At most 11 workers run, with BLAS threads at 1.

## Visualization contract

`NOT_A_MODEL_LINEAGE`: this lineage builds no model dynamics. It rebuilds stored connectivity for the readout weights only, and simulates nothing.

The receipt includes a null-distribution figure per outcome: observed value against the null histogram, for the reference family.
