# M3 number trace, LANSA manuscript (2026-12-03)

Rubric M3: every number in the abstract, results, discussion, tables and captions traces to a source file holding
that value. Traced at f59e5ec (results.tex unchanged to c20592d) by two read-only Claude subagents; each row names
the location, value, class and source file. Lanes A and B cover the M3 rubric; lane C adds the Methods and
backmatter body text.

| lane | scope | rows | MATCH | DERIVED-OK | STATED-UNAVAILABLE | MISMATCH | UNTRACED |
|---|---|---|---|---|---|---|---|
| A (`m3_laneA.tsv`) | results.tex body to line 505 | 395 | 208 | 181 | 5 | 1 | 0 |
| B (`m3_laneB.tsv`) | abstract, discussion, every table cell with a value, every figure and table caption | 534 | 469 | 65 | 0 | 0 | 0 |
| C (`m3_laneC.tsv`) | methods.tex and backmatter.tex body text (at 2680012) | 635 | 524 | 97 | 2 | 0 | 12 |
| D (`m3_laneD.tsv`) | results.tex 506-528 and supplement.tex body text outside captions and tables (at 2680012) | 18 | 18 | 0 | 0 | 0 | 0 |

Lane D: results.tex 506-528 holds numbers only in captions (lane B); the 18 rows are the supplement's figure panel
labels. With A-D every section file is covered.

Lane C (owner order 2026-12-03: M3 over the entire manuscript) was traced by a Claude worker; the dispatcher resolved
3 of its 15 UNTRACED rows (methods.tex:131 band 50-150 Hz, `scripts/e2_mid_gamma.py:21`; backmatter.tex:6 aa868ca,
`docs/laminar_motif/PLAN_LANSA_SCORE_2026-11-28.md:3`). The 12 left are provenance claims whose source the worker
did not find (jax 0.10.2 at methods.tex:45; the kd1p41 8 s run and 0.5.8 at :58, :60, :346; the 1 Hz bin at :136;
per-seed excess calls at :142; draft r1 seeds at :149; the observation date at backmatter.tex:8): unresolved, not
mismatched.

Class counts re-tallied from the TSVs (`cut -f3 | sort | uniq -c`). DERIVED-OK: recomputed from the cited files.
STATED-UNAVAILABLE: the text says the value has no record, and the files confirm it.

Reruns (lane B): `scripts/t8_paired_intervals.py` reproduces `tables/t8_paired.tex` and
`data/t8_paired_intervals.json` byte for byte; `scripts/details_md_to_tex.py` gives the same numbers as
`tables/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.tex`, with wording differences at lines 173, 175-177, 185 (the
file was hand-edited despite its header; numbers unaffected; left as is).

## Corrections applied (no claim changed)

| location | was | now | evidence |
|---|---|---|---|
| results.tex:94 | in-degree 810, 513, 357 | 810, 513, 356 | realized E→E edges / E count: 4,684,637/5,785 = 810, 1,882,762/3,668 = 513, 907,526/2,547 = 356 (`results/viz/paper_w3/sw_n4000_dens_k1_kd1_sst15_s1_T8_details.json`); 357 was the nominal D value (356.60, set by m7 in `paper/jomission_lansa/evidence/m5_review_2026-12-03.md:46`) beside a realized M value (nominal 513.52 rounds to 514); one basis now, realized, as in Table S1 |
| discussion.tex:29 | 42-70% and 62-88% attributed to V1 to MT/V5 | attributed to V1 and V2 | Brigande 2026 Table 9 (MERFISH, V1/V2): CB+ 51/42, 69/59, CR+ 68/50, 70/47 (% GAD1+/VGAT+); SST+ 82/62-63, VIP+ 85-88/66-67 (`docs/laminar_motif/LANSA_ANATOMY_REFS_SYNTHESIS_2026-12-03.md:53-66`); 4.0% is the V1-MT/V5 immunofluorescence count |
| supplement.tex:98, backmatter.tex:6 | JaxFNE 0.5.8 or 0.5.9 | adds 0.5.10 for the EPH-1 runs (D25) | `jaxfne_version` 0.5.10 in all 66 eph1/eph1smoke records under `results/laminar_e2`; no other record carries it |

Not changed: discussion.tex:49 "largest mean 0.66" (source 0.66497, rounds to 0.66); the T8 table's "ref higher"
label on an interval containing 0 is the sealed rule label, stated in the caption.
