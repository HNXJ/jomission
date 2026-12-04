# LANSA checklist

Version: 2026-12-04 (Hamm spec, chat). One row per manuscript item. The main draft is the LaTeX in
`paper/jomission_lansa/` (main.tex, sections/*.tex) on jomission `dev` (git@github.com:hnxj/jomission.git), read at
origin/dev 5d15bf7; the paper tree there equals clone `_jomission_clone_2` HEAD ba86b69 (`git diff --quiet`, paper
and docs/laminar_motif). Rows follow source order; floats sit where their environment appears in the source.
Pass/fail quality gates stay in [quality_rubric.md](quality_rubric.md) (M1-M5).

- **score**: 0 to 100; 100 = no known defect. First pass 2026-12-04 from open owner items O1-O20
  (`docs/laminar_motif/LANSA_OWNER_ITEMS_TRIAGE_2026-12-04.md`; O8, O9, O16 applied in 1d06c5c), the pending
  analysis nulls (Test 1 sealed in `SEAL_NULL_POISSON.md`; Tests 2-5 unsealed drafts in
  `SPEC_DRAFT_LANSA_ANALYSIS_NULLS_2026-12-04.md`), open M5 findings (`evidence/m5_review_2026-12-03.md` m6, m9),
  [MISSING] text, and writing-rule scans (hedges, repetition, methods outside Methods, within-manuscript
  cross-references, paragraphs over 400 words). No row was read line by line against its source files, so every
  row is capped at 89.
- **status**: pending (an open request or a defect to fix), done (agent work complete, Hamm not yet read),
  semi-final (locked: takes only suggestions for Hamm), final (Hamm signed off). No row has Hamm's sign-off, so only
  pending and done are used.
- **subject**: under 49 visible characters; figure rows link to the image file relative to this file's location,
  `paper/jomission_lansa/CHECKLIST.md`.
- **figure and caption** are separate rows: a figure can be frozen while its caption stays open.
- **paragraph**: a blank-line-separated text block of a section file, skipping comments, headings and blocks that are
  only a float. Method rows count `\item` blocks of the Test designs list as paragraphs.

| item-id | type | section | subject | score | status |
|---|---|---|---|---|---|
| d-001 | paragraph | abstract | title and author line (affiliations MISSING) | 40 | pending |
| d-002 | paragraph | abstract | abstract (~282 words, over 250 target) | 68 | pending |
| d-003 | paragraph | intro | intro-1 laminar LFP; motif as target | 85 | done |
| d-004 | paragraph | intro | intro-2 LANSA regression ("per abstract") | 74 | pending |
| d-005 | paragraph | intro | intro-3 PV/SST and gamma; CAMINOS, AdEx | 85 | done |
| d-006 | paragraph | intro | intro-4 currents to LFP; Herrera model | 74 | pending |
| d-007 | paragraph | intro | intro-5 approach and summary of findings | 76 | pending |
| d-008 | paragraph | result | result-1 LANSA densities and motif | 85 | done |
| d-009 | paragraph | result | result-2 three-unit column as built | 82 | pending |
| d-010 | figure | result | [fig01](../../results/viz/schema/t1_kd1p41_n4000_s1_T8_schema.png) data and circuit schema | 72 | pending |
| d-011 | caption | result | fig01 caption | 80 | pending |
| d-012 | paragraph | result | result-3 E0 module check (control owed) | 68 | pending |
| d-013 | paragraph | result | result-4 E1 slope; INCONCLUSIVE at rho 4 | 68 | pending |
| d-014 | paragraph | result | result-5 E1b arms A and B (post-hoc band) | 75 | pending |
| d-015 | table | result | Table 1 E0 and E1 tests | 70 | pending |
| d-016 | paragraph | result | result-6 reference: deep ab, weak mid gamma | 70 | pending |
| d-017 | paragraph | result | result-7 relative deficit, three accounts | 58 | pending |
| d-018 | paragraph | result | result-8 kernel-width sensitivity | 72 | pending |
| d-019 | table | result | Table 2 kernel-width sensitivity | 85 | done |
| d-020 | figure | result | [fig02](../../results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_block.png) reference column block | 72 | pending |
| d-021 | caption | result | fig02 caption | 80 | pending |
| d-022 | figure | result | [fig03](../../results/viz/spectrolaminar/runs/t1_kd1p41_n4000_s1_T8.png) scorer view, T1 axis-1 winner | 80 | pending |
| d-023 | caption | result | fig03 caption | 86 | done |
| d-024 | paragraph | result | result-9 no setting reaches both r >= 0.6 | 72 | pending |
| d-025 | figure | result | [fig04](../../results/viz/paper_w7/band_scatter.png) band-correlation scatter | 85 | done |
| d-026 | caption | result | fig04 caption | 82 | pending |
| d-027 | paragraph | result | result-10 finite-size ladder | 74 | pending |
| d-028 | table | result | Table 3 finite-size ladder | 80 | pending |
| d-029 | paragraph | result | result-11 T1 search; fresh-seed FAIL | 52 | pending |
| d-030 | table | result | Table 4 T1 selected levels | 85 | done |
| d-031 | paragraph | result | result-12 middle-unit weight trade-off | 74 | pending |
| d-032 | table | result | Table 5 per-unit weight scaling | 80 | pending |
| d-033 | figure | result | [fig05a](../../results/viz/spectrolaminar/runs/e2x_weeM1p68_wesS0p5_wesM0p5_kd1p41_n4000_s1_T8.png) [fig05b](../../results/viz/spectrolaminar/runs/e2x_weeM1p68_wesS0p5_wpeM1p25_kd1p41_n4000_s1_T8.png) weight trade-off | 72 | pending |
| d-034 | caption | result | fig05 caption (~300 words) | 64 | pending |
| d-035 | paragraph | result | result-13 T8 design; delivery unknown | 74 | pending |
| d-036 | paragraph | result | result-14 T8 band-correlation shifts | 76 | pending |
| d-037 | paragraph | result | result-15 T8 paired label rule | 78 | pending |
| d-038 | paragraph | result | result-16 T8 other outcomes, t-intervals | 70 | pending |
| d-039 | paragraph | result | result-17 T8 unit rates; confounds | 80 | pending |
| d-040 | figure | result | [fig06](../../results/viz/t8/V3_t8_atlas.png) T8 density and SST/PV atlas | 70 | pending |
| d-041 | caption | result | fig06 caption | 85 | done |
| d-042 | table | result | Table 6 T8 seed means and labels | 74 | pending |
| d-043 | paragraph | result | result-18 T8B regeneration, one host | 66 | pending |
| d-044 | paragraph | result | result-19 T8B quantities defined | 78 | pending |
| d-045 | paragraph | result | result-20 T8B gain null, phi, coherence | 68 | pending |
| d-046 | paragraph | result | result-21 T8B inference: source amplitude | 78 | pending |
| d-047 | paragraph | result | result-22 what the readout can identify | 82 | pending |
| d-048 | paragraph | result | result-23 readout capacity, cross terms | 64 | pending |
| d-049 | paragraph | result | result-24 mid-depth optimum vs circuit | 68 | pending |
| d-050 | table | result | Table 7 circuit vs readout optimum | 70 | pending |
| d-051 | paragraph | result | result-25 leave-one-area-out readout | 76 | pending |
| d-052 | table | result | Table 8 leave-one-area-out | 85 | done |
| d-053 | paragraph | result | result-26 depth placement 0.72, unsealed | 66 | pending |
| d-054 | paragraph | result | result-27 spectral-shift null, p 0.19/0.44 | 66 | pending |
| d-055 | paragraph | result | result-28 probe tilt and offset; CSD check | 60 | pending |
| d-056 | figure | result | [fig07](../../results/viz/paper_w5/probe_summary.png) probe geometry summary | 85 | done |
| d-057 | caption | result | fig07 caption | 86 | done |
| d-058 | figure | result | [fig08](../../results/viz/paper_w4/sw_n4000_dens_k1_kd1_sst15_s1_T8_csd.png) forward potential and CSD | 84 | done |
| d-059 | caption | result | fig08 caption | 85 | done |
| d-060 | paragraph | discussion | disc-1 negative result restated | 58 | pending |
| d-061 | paragraph | discussion | disc-2 scope; T8 and T8B controls | 64 | pending |
| d-062 | paragraph | discussion | disc-3 marker data (Brigande, Glatigny) | 80 | pending |
| d-063 | paragraph | discussion | disc-4 module rhythms; M-unit hypothesis | 48 | pending |
| d-064 | paragraph | discussion | disc-5 dynamical hypothesis (untested) | 55 | pending |
| d-065 | paragraph | discussion | disc-6 analytic loop results restated | 50 | pending |
| d-066 | paragraph | discussion | disc-7 predictions | 74 | pending |
| d-067 | paragraph | discussion | disc-8 analytic tests | 64 | pending |
| d-068 | table | discussion | Table 9 candidate perturbations (none run) | 85 | done |
| d-069 | paragraph | discussion | disc-9 model limits; EPH-1 null | 58 | pending |
| d-070 | paragraph | discussion | disc-10 next step: rate reduction | 74 | pending |
| d-071 | paragraph | discussion | disc-11 "scientific distinction" | 62 | pending |
| d-072 | paragraph | discussion | disc-12 readout limits | 56 | pending |
| d-073 | paragraph | discussion | disc-13 limits: stationarity, markers | 70 | pending |
| d-074 | paragraph | method | method-1 model overview; SST vs SOM | 75 | pending |
| d-075 | paragraph | method | method-2 within-unit connectivity, drive | 82 | pending |
| d-076 | paragraph | method | method-3 between-unit coupling | 87 | done |
| d-077 | paragraph | method | method-4 layout modifiers, dens and kd rules | 85 | done |
| d-078 | paragraph | method | method-5 software versions | 64 | pending |
| d-079 | paragraph | method | method-6 version rulings; delivery | 60 | pending |
| d-080 | paragraph | method | method-7 device, jax, dirty-tree runs | 70 | pending |
| d-081 | paragraph | method | method-8 event-driven delivery check | 75 | pending |
| d-082 | paragraph | method | method-9 linear-response framework | 72 | pending |
| d-083 | paragraph | method | method-10 rate reduction, conductance sums | 74 | pending |
| d-084 | paragraph | method | method-11 characteristic equation | 84 | done |
| d-085 | paragraph | method | method-12 stability bounds | 84 | done |
| d-086 | paragraph | method | method-13 two-population E-PV loop | 84 | done |
| d-087 | paragraph | method | method-14 triangle term, net SST action | 84 | done |
| d-088 | paragraph | method | method-15 realised triangle-term sign | 84 | done |
| d-089 | paragraph | method | method-16 synaptic lags, threshold freq. | 78 | pending |
| d-090 | paragraph | method | method-17 linear onset of the E-PV loop | 84 | done |
| d-091 | paragraph | method | method-18 density in the loop products | 85 | done |
| d-092 | paragraph | method | method-19 readout under independent units | 80 | pending |
| d-093 | paragraph | method | method-20 E0 design; synthetic controls | 70 | pending |
| d-094 | paragraph | method | method-21 E1 design and criteria | 80 | pending |
| d-095 | paragraph | method | method-22 E1b design (post-hoc band) | 66 | pending |
| d-096 | paragraph | method | method-23 currents to LFP; RWS origin | 60 | pending |
| d-097 | paragraph | method | method-24 RWS proxy and probe kernel | 72 | pending |
| d-098 | paragraph | method | method-25 current-based CSD | 84 | done |
| d-099 | paragraph | method | method-26 spectra; LANSA LFP hash | 75 | pending |
| d-100 | paragraph | method | method-27 scorer implementation | 86 | done |
| d-101 | paragraph | method | method-28 scorer metrics and controls | 78 | pending |
| d-102 | paragraph | method | method-29 six-part pass rule | 74 | pending |
| d-103 | paragraph | method | method-30 readout ceilings | 85 | done |
| d-104 | table | method | Table 10 readout ceilings (no label) | 82 | pending |
| d-105 | paragraph | method | method-31 readout capacity geometry | 78 | pending |
| d-106 | paragraph | method | method-32 circuit block of the joint file | 84 | done |
| d-107 | paragraph | method | method-33 covariance parameterization | 85 | done |
| d-108 | paragraph | method | method-34 capacity objectives, optimizer | 85 | done |
| d-109 | paragraph | method | method-35 capacity checks | 74 | pending |
| d-110 | paragraph | method | method-36 distributed 41-source model | 85 | done |
| d-111 | paragraph | method | method-37 cross-area generalization | 85 | done |
| d-112 | paragraph | method | method-38 finite-size ladder L-FS | 85 | done |
| d-113 | paragraph | method | method-39 T1 design | 85 | done |
| d-114 | table | method | T1 axes and levels (no caption) | 82 | pending |
| d-115 | paragraph | method | method-40 T1 test; 0.95 target unreachable | 85 | done |
| d-116 | paragraph | method | method-41 T2 E/I (sealed, not run) | 86 | done |
| d-117 | paragraph | method | method-42 T3 PV/SST ratio (sealed, not run) | 86 | done |
| d-118 | paragraph | method | method-43 T4 silencing (sealed, not run) | 86 | done |
| d-119 | paragraph | method | method-44 T5 VIP (deferred) | 86 | done |
| d-120 | paragraph | method | method-45 T6 probe geometry | 85 | done |
| d-121 | paragraph | method | method-46 T8 design; arm records absent | 64 | pending |
| d-122 | paragraph | method | method-47 T8B design | 84 | done |
| d-123 | paragraph | method | method-48 weight runs; depth placement | 70 | pending |
| d-124 | paragraph | method | method-49 record identifiers | 78 | pending |
| d-125 | paragraph | data | data-1 LANSA source; hash unverified | 55 | pending |
| d-126 | paragraph | data | data-2 derived data hashes, D6 and outside | 74 | pending |
| d-127 | paragraph | data | data-3 D6 checks; remote LFS unverified | 64 | pending |
| d-128 | paragraph | data | data-4 E1b arrays and LFS objects | 82 | done |
| d-129 | paragraph | code | code-1 clean rerun and control outputs | 85 | done |
| d-130 | paragraph | code | code-2 repository, JaxFNE; no DOI | 64 | pending |
| d-131 | paragraph | data | LANSA files + derived data (no archive) | 50 | pending |
| d-132 | paragraph | code | jomission code (no archive or DOI) | 55 | pending |
| d-133 | paragraph | repo | hnxj/jomission main 6aab7f4, 11 behind dev | 45 | pending |
| d-134 | paragraph | appendix | acknowledgements [MISSING] | 10 | pending |
| d-135 | paragraph | appendix | author contributions, CRediT [MISSING] | 10 | pending |
| d-136 | paragraph | appendix | competing interests [MISSING] | 10 | pending |
| d-137 | paragraph | appendix | funding [MISSING] | 10 | pending |
| d-138 | paragraph | appendix | AI-use statement [MISSING] | 10 | pending |
| d-139 | bibliography | references | reference list (42 entries, 28 cited) | 60 | pending |
| d-140 | figure | supplement | [figS1](../../results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_V0_architecture.png) [map](../../results/viz/s1/sw_n4000_dens_k1_kd1_sst15_s1_T8_refmap.png) reference architecture | 85 | done |
| d-141 | caption | supplement | figS1 caption | 84 | done |
| d-142 | table | supplement | Table S1 modules (tag-only caption) | 80 | pending |
| d-143 | table | supplement | Table S2 edges per rule (Q header) | 70 | pending |
| d-144 | table | supplement | Table S3 run record (tag-only caption) | 80 | pending |
| d-145 | table | supplement | Table S4 parameters (SOM, Q rows) | 68 | pending |
| d-146 | figure | supplement | [figS2](../../results/viz/paper_w6/seed_diff.png) seed agreement, ladder | 85 | done |
| d-147 | caption | supplement | figS2 caption | 85 | done |
| d-148 | figure | supplement | [figS3](../../results/viz/ladder/lfs_n1000_s1_T8_laddermap.png) ladder maps, 9 runs | 85 | done |
| d-149 | caption | supplement | figS3 caption | 80 | pending |
| d-150 | figure | supplement | [figS4a](../../results/viz/t1/V3_kd_n4000_atlas.png) [b](../../results/viz/t1/V3_sst_n4000_atlas.png) [c](../../results/viz/t1/V3_sstd_n4000_atlas.png) T1 maps per level | 72 | pending |
| d-151 | caption | supplement | figS4 caption | 84 | done |
| d-152 | table | supplement | Table S5 sealed tests not run | 86 | done |
| d-153 | table | supplement | Table S6 T8 paired effects, t-intervals | 84 | done |
| d-154 | table | supplement | Table S7 records cited (C, S, D, R, N) | 78 | pending |

## Score evidence

Paths are relative to `paper/jomission_lansa/` unless they begin `docs/`. "cap" = not read line by line against its
sources (89 maximum); further points are taken only for the defects named.

- d-001: author line `[MISSING: affiliations, ORCID and corresponding author]`, codes only, main.tex:37; `\date` 2026-12-03 predates the 1d06c5c edits, main.tex:38.
- d-002: ~282 words after stripping LaTeX (target 250, owner kept 271 on 2026-12-01 per main.md), sections/abstract.tex:2; numbers on reference and T8B runs await Test 1 (SEAL_NULL_POISSON.md); hedge "for unresolved reasons"; O7 (INCONCLUSIVE as hedge) open.
- d-003: cap; 7 citations not checked against sources (M5 UNKNOWN: bibliography).
- d-004: O19 "According to its abstract" for Mulvey2024, sections/introduction.tex:15, although refs.bib:39 records the revised preprint read 2026-12-03.
- d-005: cap; citations not checked against sources.
- d-006: O19 "according to its abstract" for Herrera2026, sections/introduction.tex:33.
- d-007: repeats Results numbers (0.72 from 0.38), sections/introduction.tex:105-106; hedge "remains open".
- d-008: cap.
- d-009: cross-reference "stated in Methods", sections/results.tex:18.
- d-010: small fonts in panel E not measured (M5 m6); SOM labels, O11 (methods.tex:6 says figures other than Figs 2 and S1 use SOM).
- d-011: cross-reference to Fig. 3 inside caption, sections/results.tex:35; caption carries methods detail.
- d-012: O20, E0 PASS has no control on the sealed raster, sections/results.tex:47.
- d-013: 319 words with Monte Carlo and enumeration method detail; cross-reference "as described in Methods"; O9 PARTIAL, 10-80 Hz counts not in checkout, sections/results.tex:56; O7.
- d-014: Clopper-Pearson and multiplicity detail belongs to Methods, sections/results.tex:59-64; O7.
- d-015: O20, row "E0 & all & ... PASS" unlabelled as pipeline-only, sections/results.tex:77; O7 on INCONCLUSIVE row.
- d-016: r_ab, r_gm, crossing and mid-depth gamma of reference runs await Test 1; 0.655-0.662 explained by an uncomputed inference, sections/results.tex:98.
- d-017: 476 words, 3 hedges, untested inference "tails of the sub-gamma rhythms", sections/results.tex:113, repeated near verbatim in disc-4 (discussion.tex:32-33); awaits Test 1.
- d-018: O1, "secondary outcome" while the pass rule requires both band criteria, sections/results.tex:125.
- d-019: cap.
- d-020: small fonts not measured (M5 m6); map values await Test 1.
- d-021: caption describes a non-scored quantity and points to Fig. 3, sections/results.tex:152-153.
- d-022: SOM labels, O11.
- d-023: cap.
- d-024: O2, "reference-layout runs at 8 s exist for seeds 4 and 5" omits eph1_off s4-6 (0.5.10, unscored), sections/results.tex:171; repeats 0.83-0.86 and 0.32-0.47 stated again in result-11 and disc-1.
- d-025: cap.
- d-026: dirty-tree history and file paths in caption, sections/results.tex:179-183.
- d-027: crossing and split-half failures of seeds 2 and 3 rest on 2 SE calls that Test 5 revisits, sections/results.tex:188; lfs s2-s3 are Test 1 inputs.
- d-028: crossing column depends on 2 SE calls (Test 5).
- d-029: 584 words; duplicated sentences, sections/results.tex:231-233 (0.243-0.339 vs 0.354-0.466 stated twice, "The level it carried forward" twice); O2, "none exists for seed 6", sections/results.tex:231; halves call awaits Test 5; host-vs-dirty-tree cause unresolved.
- d-030: cap.
- d-031: 3 weight runs are Test 1 inputs; hedge "this is an inference", sections/results.tex:262; weight-run producer unknown (O9 PARTIAL).
- d-032: launcher not recorded, inferred, methods.tex:378.
- d-033: panel D small fonts not measured (M5 m6); SOM labels, O11.
- d-034: ~300-word caption with methods and provenance, "record C22" not linked, producing checkout absent, sections/results.tex:297.
- d-035: methods detail and cross-reference "as described in Methods"; control-arm delivery unknown, sections/results.tex:307.
- d-036: T8 outcomes await Test 1 on T8B arms; hedge "we infer", sections/results.tex:316.
- d-037: rule restated from Methods, cross-reference "set out in Methods", sections/results.tex:320-322.
- d-038: O15, values 1.14 and 1.17 not labelled T8 vs T8B, sections/results.tex:327.
- d-039: untestable "balance between units ... is a hypothesis", sections/results.tex:334-335.
- d-040: small fonts not measured (M5 m6); SOM labels, O11; control-arm run records absent.
- d-041: cap.
- d-042: O6 (16 arm-outcome cells vs "eight" in text); values await Test 1.
- d-043: O6, "All eight arm-outcome differences", sections/results.tex:376; O15, bit-for-bit claim lacks host and commit, sections/results.tex:376.
- d-044: definitions belong to Methods; "(Methods)" cross-reference, sections/results.tex:380.
- d-045: coherence screen "7 of the 24" awaits Test 2 (NULL-COH, unsealed), sections/results.tex:393; T8B arms are Test 1 inputs.
- d-046: hedge "we infer"; same inference repeated in disc-2, sections/discussion.tex:23.
- d-047: cross-reference "above", sections/results.tex:405.
- d-048: O4, 0.853 (cross terms) vs 0.845 (constrained optimum) unnamed, sections/results.tex:411-412; "0.62 +- 0.09 ... 7 of 11" repeated in result-25; cross-references "above", "set out in Methods".
- d-049: O13, 0.853 here vs 0.852 grid in Methods, sections/results.tex:417; O5, one name for the band-mean profile r.
- d-050: O4 and O5, rows r_gamma and r_gm, sections/results.tex:443-445.
- d-051: repeats result-23 values, sections/results.tex:463.
- d-052: cap.
- d-053: O10, "reruns the same search and selection" is false, sections/results.tex:489.
- d-054: O10, observed 0.725 (70 placements) vs 0.720 (59) unattributed, sections/results.tex:492; null method detail belongs to Methods; 2 hedges.
- d-055: 570 words; untested suggestion "holding the bin set fixed ... would test", sections/results.tex:502; no inferential test.
- d-056: cap.
- d-057: cap.
- d-058: cap; circular trigger disclosed.
- d-059: cap.
- d-060: restates Results values (0.83-0.86, 0.18-0.31, 0.243-0.339, 17 of 60), sections/discussion.tex:3-11; O2, "no reference run exists at 12 s for seeds 4-6", sections/discussion.tex:7.
- d-061: O19 "as its abstract reports", sections/discussion.tex:16; coherence statement awaits Test 2, sections/discussion.tex:22; repeats result-21.
- d-062: literature values (4.0%, 42-70%, 24.5%) not traced to Brigande2026 pages, sections/discussion.tex:28.
- d-063: 467 words, 7 hedge markers, repeats result-7 inference, sections/discussion.tex:32-33; O19, sections/discussion.tex:39.
- d-064: untestable hypothesis ("No analysis here tests this"), cross-reference "See Methods", sections/discussion.tex:46.
- d-065: 445 words of derivation results belong to Methods; repeats methods-18 and methods-19 numbers (0.25, 0.08, 1.005, 0.65, 0.66), sections/discussion.tex:48-49.
- d-066: predictions untested; one hedge allowed, "Under this hypothesis" twice, sections/discussion.tex:51.
- d-067: method content; cross-reference "follows from Methods", sections/discussion.tex:53.
- d-068: cap.
- d-069: O17, EPH-1 has no Methods or Results home, sections/discussion.tex:72; EPH-1 sensitivity awaits Test 3.
- d-070: cross-reference "in Results"; future work, sections/discussion.tex:74.
- d-071: first sentence unclear ("consistent with not generating alpha-beta by itself"); cross-reference "See Methods", sections/discussion.tex:76.
- d-072: repeats Results values (0.10-0.19, 0.44-0.62, 0.720, 59 of 1,330, tilt), sections/discussion.tex:82-83; RWS attribution to Mazzoni2015 unchecked, sections/discussion.tex:79; awaits Test 4.
- d-073: O19 "According to its abstract", sections/discussion.tex:94; repeats disc-2 scope.
- d-074: O11, SST in text vs SOM in figures and tables, methods.tex:6.
- d-075: three cross-references ("below", "as set out below"), methods.tex:11-13.
- d-076: cap.
- d-077: cap.
- d-078: O3, Methods never names 0.5.10 (31 EPH-1 records); 7 verdict-only families unstated, methods.tex:41.
- d-079: O3, "no delivery mode for the weight runs" contradicted by their 3 records (0.5.9, event), methods.tex:43.
- d-080: 390-word wall (M5 m9); T8 control-arm flags "not verified here", methods.tex:53.
- d-081: event-code identity unverified ("JaxFNE source not in this checkout"), methods.tex:60.
- d-082: framework not implemented or fitted, used by no result, methods.tex:68.
- d-083: O12, conductance basis 3,240 vs 3,239, methods.tex:84.
- d-084: cap; derivation not re-derived (M5 UNKNOWN).
- d-085: cap; derivation not re-derived.
- d-086: cap; derivation not re-derived.
- d-087: cap; derivation not re-derived.
- d-088: cap.
- d-089: 415 words; cross-references to Table S4 and Eq.; scan values assumed, methods.tex:121.
- d-090: cap.
- d-091: cap.
- d-092: cross-reference "The Results report", methods.tex:131.
- d-093: O20, "no control run on the sealed E0 raster is recorded", methods.tex:139.
- d-094: edge clause not in seal S2, methods.tex:142; O7.
- d-095: 480 words; gate-3 arrays not in repository or D6, smoke receipt not in repository, methods.tex:153.
- d-096: RWS delay and GABA coefficient "origin in that construction is unresolved", methods.tex:171; Test 4 (RWS-SCAN) unsealed.
- d-097: V_ref and GABA coefficient dependence untested, Test 4, methods.tex:173-179.
- d-098: cap.
- d-099: `spectrolaminar_data.mat` not in checkout, hash not verified, methods.tex:201.
- d-100: cap.
- d-101: 477 words; cross-reference to Results nulls, methods.tex:208-224.
- d-102: crossing_2se and halves use 2 SE; t-quantile sensitivity is Test 5, methods.tex:228-233.
- d-103: cap.
- d-104: table has a caption but no label and no reference; caption gives no source, methods.tex:243-258.
- d-105: O5, band-mean profile correlation named three ways, methods.tex:262-267.
- d-106: cap.
- d-107: cap.
- d-108: cap.
- d-109: O13, "largest rank-one mid was 0.852" vs 0.853 in Results, methods.tex:292.
- d-110: cap.
- d-111: cap.
- d-112: cap.
- d-113: cap.
- d-114: unnumbered table without caption, methods.tex:324-334.
- d-115: cap.
- d-116: cap.
- d-117: cap.
- d-118: cap.
- d-119: cap.
- d-120: cap.
- d-121: 403 words; control-arm run records absent, delivery mode unknown, throttle unverified, methods.tex:360-370.
- d-122: cap.
- d-123: launcher not recorded, inferred, methods.tex:378; O10 wording on the null rerun.
- d-124: T8 control-arm run records absent, methods.tex:389; cross-reference to Data availability.
- d-125: source `.mat` not in checkout, hash not verified, access terms not recorded, sections/backmatter.tex:2.
- d-126: 208-word wall (M5 m9), sections/backmatter.tex:4.
- d-127: remote presence of D6 files and LFS objects not verified; aa868ca count not re-verified, sections/backmatter.tex:6.
- d-128: cap.
- d-129: cap.
- d-130: no archive or DOI; PNGs do not reproduce byte for byte, sections/backmatter.tex:14.
- d-131: LANSA source files absent and access terms unrecorded; no archive, DOI or licence for derived data, sections/backmatter.tex:2,6.
- d-132: no archive or DOI for the jomission release, sections/backmatter.tex:14.
- d-133: origin/main 6aab7f4 is 11 commits behind origin/dev 5d15bf7 and differs in 6 paper files (`git diff --stat origin/main origin/dev -- paper/jomission_lansa`); clone main.log (2026-12-03 23:25) predates 2c4ccd5 and 1d06c5c, so the M1 build is not reverified here; O18 README count open.
- d-134: placeholder, sections/backmatter.tex:17.
- d-135: placeholder, sections/backmatter.tex:20.
- d-136: placeholder, sections/backmatter.tex:23.
- d-137: placeholder, sections/backmatter.tex:26.
- d-138: placeholder, sections/backmatter.tex:29.
- d-139: 14 of 42 refs.bib entries uncited (GarciaReyes2026 to FroudistWalsh2023); O19 abstract-only statements for Mulvey2024 and Herrera2026; Mazzoni2015 attribution unchecked; entries not checked against sources (M5 UNKNOWN).
- d-140: cap.
- d-141: cap; cross-reference to Fig. 8.
- d-142: caption is the run tag only, tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex:5.
- d-143: O12, header "Q (nS)" is the PORT_SPEC weight, not weight times tau, tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex:22; tag-only caption.
- d-144: caption is the run tag only, tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex:63.
- d-145: O11, 10 SOM rows, tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex:99-126; O12, "Q" rows, :133-137.
- d-146: cap.
- d-147: cap.
- d-148: cap.
- d-149: cross-references to Figs S1 and 2D; ladder rule repeated from Methods, sections/supplement.tex:45-49.
- d-150: small fonts not measured (M5 m6, Fig S4); SOM labels, O11.
- d-151: cap.
- d-152: cap.
- d-153: cap.
- d-154: T8 control-arm run records absent from checkout, sections/supplement.tex:96.

## Counts

- Rows: 154 (paragraph 111, table 18, figure 12, caption 12, bibliography 1). The 80-110 target is exceeded because
  every paragraph gets a row: 107 text paragraphs (abstract 1, intro 5, results 28, discussion 13, methods 49,
  data 4, code 2, declarations 5), plus the title row and the data, code and repo item rows.
- Status: pending 104, done 50, semi-final 0, final 0.
- Mean score: 72.9 (154 rows).
