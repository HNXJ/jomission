# LANSA literature loop, round 1 (2026-12-03)

Order (Hamm, 2026-12-03): edits, refinements and a literature review around the current bibliography, run as a PRGS loop. Haiku workers, Sonnet planners, a Sonnet reviewer and a Neon (gemini-4-neon-high) evaluator.
Applied: commit a157128 (three claim-neutral edits; Borgers2005 added to `refs.bib`, Crossref-verified).
Everything below that touches a claim waits for the owner.

## Candidates (24; every DOI verified on Crossref)

| lane | DOI | first author, year | bears on |
|---|---|---|---|
| PING/ING/SST theory | 10.1152/jn.01095.2002 | Brunel, 2003 | frequency set by delay/rise time under irregular firing |
| | 10.1162/0899766053019908 | Börgers, 2005 | PING under noisy drive (cited, a157128) |
| | 10.1073/pnas.97.4.1867 | Kopell, 2000 | gamma vs beta synchronization |
| | 10.1152/jn.00490.2016 | Keeley, 2016 | fast/slow gamma from two interneuron classes |
| | 10.1371/journal.pcbi.1014391 | Sarkar, 2026 | multistability with two inhibition classes |
| | 10.1038/s42003-026-11324-3 | Rich, 2026 | noise weakens the PING attractor |
| LFP forward models | 10.1093/cercor/bhw237 | Hagen, 2016 | hybrid point-neuron LFP scheme |
| | 10.1016/j.jneumeth.2020.108871 | Teleńczuk, 2020 | kernel LFP from spiking networks |
| | 10.1371/journal.pcbi.1003137 | Łęski, 2013 | frequency-dependent LFP reach |
| | 10.1523/eneuro.0291-16.2016 | Miceli, 2017 | tissue impedance spectrum |
| | 10.1523/jneurosci.2573-09.2009 | Xing, 2009 | layer-dependent LFP spread in V1 |
| | 10.1371/journal.pcbi.1000239 | Mazzoni, 2008 | E/I network LFP spectra |
| spectrolaminar empirics | 10.1101/2021.07.28.454235 | Halgren, 2021 (preprint) | 1/f slope varies with depth |
| | 10.1371/journal.pbio.1000610 | Ray, 2011 | gamma vs high-gamma origins |
| | 10.1101/2025.05.07.652644 | Major, 2025 (preprint) | motif across independent datasets |
| | 10.1523/jneurosci.2041-09.2009 | Manning, 2009 | broadband power tracks spiking |
| | 10.1111/ejn.15361 | Donoghue, 2021 | oscillation-analysis methods |
| | 10.1016/j.neuron.2016.02.028 | Lundqvist, 2016 | gamma/beta bursts |
| linear response | 10.3389/fncom.2011.00025 | Ledoux, 2011 | E/I response to time-varying input |
| | 10.1371/journal.pcbi.1002408 | Trousdale, 2012 | correlations depend on operating point |
| | 10.1371/journal.pcbi.1005132 | Bos, 2016 | anatomical origin of coexisting oscillations |
| | 10.1371/journal.pcbi.1010353 | Hagen, 2022 | linearized multi-scale signal prediction |
| | 10.1038/s41586-024-07780-8 | Schneider-Mizell, 2025 | connectomic inhibitory specificity |
| | 10.1023/a:1008925309027 | Brunel, 2000 | sparse E/I network dynamics |

Neon's missing classics (not yet DOI-verified): Lindén 2011 (Neuron, LFP reach); Mejias 2016 (10.1126/sciadv.1601335); Wang 2010 (10.1152/physrev.00035.2008); Wallace 2011 (PLoS ONE, quasi-cycles); Donoghue 2020 (10.1038/s41593-020-00744-x).

## Owner proposals: verdicts

Reviewer = Sonnet reviewer; Neon = gemini-4-neon-high.

| id | proposal (site) | verdict | correction |
|---|---|---|---|
| OP1 | operating regime is fluctuation-driven: 560 × 4 Hz × 2.5 nS × 2 ms = 11.2 nS mean external AMPA, E 0.39–1.58 Hz; PING as loop motif, not limit cycle (methods.tex:7-8) | forward | — |
| OP2 | multi-lag frequency vs gain (methods.tex:121-123) | drop the body; cite Brunel 2003 only | both regimes already stated; f rises with K in both |
| OP3 | c_u per unit; φ′ at observed rates (methods.tex:125-129) | forward | SST rate spread is 2×, PV 4× |
| OP4 | frequency-dependent LFP reach; σ_e in S/m vs dimensionless h (methods.tex:193-195) | forward | units are inconsistent (observed) |
| OP5 | V_ref and GABA-weight scan (methods.tex:173-181) | forward; run as ID5 | weighting 1.65 × 15/65 = 0.381 verified |
| OP6 | t quantiles for jackknife (methods.tex:208-214) | sensitivity only; sealed criteria unchanged | ±2 SE at 4 dof covers 88.4%, not 87%; `halves` has 1–2 dof (n = 5) and 3–4 dof (n = 9); max-normalization bias is ≤ 0 at the max contact |
| OP7 | Poisson shot-noise floor; 30–80 Hz secondary band (methods.tex:201-203) | forward | exponential synapses give 1/f² roll-off |
| OP8 | rank-one coherence bound unreachable under delays | reject mechanism | 6 ms AMPA shift is common to all units; reciprocal 2 ms delays allow zero-lag synchrony; methods.tex:272-273 exact for band-mean C |
| OP9 | p_u ladder 0.56, 0.28, 0.14; `sstNN` scope (methods.tex:26-34) | forward the numbers and scope | drop the 1/N claim: W = QpN_Y holds at any p |
| OP10 | E0 34 Hz placement; Keeley 2016 | drop | placement already stated; Keeley needs PV↔SST mutual inhibition, absent here |

## Ideas, ranked by value/cost (Neon)

1. ID5: V_ref (−70 to −55 mV) and GABA weight (1.0–2.0) scan on saved `g_nS`; L_u is linear in g, so no resimulation.
2. ID3: rate-matched Poisson rasters through the RWS proxy and scorer: null of r_gm, `crossing_2se` and the 50–150 Hz floor.
3. ID4: t-interval/block-bootstrap sensitivity of `crossing_2se`; sealed verdicts stay.
4. ID1: analytic quasi-cycle spectrum S = H G S_ξ G* H*; out of scope now (needs unmeasured g_X, τ_m^eff and the omitted E→E).
5. ID6: per-frequency delayed C(f) bound; low value (see OP8).
6. ID2: profile likelihood of c_u on E1; underdetermined (12 oscillating E1 points).

## Proper tests for open claims (rule: nothing untestable)

| claim | test | cost | new run? |
|---|---|---|---|
| RWS weights (1.65, 6 ms) do not drive the M gamma result | ID5 scan on saved conductances | minutes | no simulation; analysis sealed first |
| M gamma deficit exceeds a spiking shot-noise floor | ID3 Poisson-raster null | minutes | no simulation; sealed first |
| `crossing_2se` calls are robust to small-sample quantiles | ID4 re-scoring | minutes | no; sensitivity record, verdicts unchanged |
| fixed Gaussian depth kernel does not create the motif | OP4: frequency-dependent σ(f) kernel (Łęski 2013 range) on saved conductances | hour | no simulation; sealed first |
| units run fluctuation-driven, not limit-cycle | OP1: CV of ISI and Fano factor per population from saved spikes; peak Q vs drive | minutes | no |

Each "sealed first" item is an analysis lineage: spec committed and pushed before execution, criteria fixed.

## Writing audit against the owner's manuscript rules (2026-12-03)

Seven Haiku lanes plus a Sonnet planner (workflow wf_5be14048-f36). Lanes: numbers ×2, untested claims, hedges, repetition, flow and sentence length.
They raised 256 findings, 131 of them claim-touching. The planner made 43 batch edits.
Applied: 28 edits; each anchor matched exactly once, values were checked against `paper/jomission_lansa/data/` and the edits were reviewed.

Rejected:
- [11] The `Re coh` ±1 in the table belongs to the r = 0.845 constrained optimum (coh_SD = −1.000, `readout_joint_clean_01891ac.json`); the −0.98 in the text belongs to the 0.853 optimum.
- [8] The scope it adds is already in the sentence.

Held for the owner:
- [15], [16], [18] delete reported runs.
- [19]–[21], [32]–[34] change sealed verdict wording (O7).
- [38], [40] depend on the reorder (O14).
- [10] arm label: the generated `t8_paired.tex` must change with the inline table.

The sentence-split pass is pending as its own lane.
Its gate: the multiset of numbers in each file stays unchanged.

### Owner items (claim-touching)

| id | site | issue | options |
|---|---|---|---|
| O1 | results.tex:126 | Clause calls r_gm secondary and cites S7 as the sealed primary outcome. The T1 pass rule needs both, and S7 names r_ab primary for T8 only. | (a) Say the pass rule requires both. (b) Declare r_ab primary for T1 and amend Methods. Wording affects the acceptance decision. |
| O2 | results.tex:172 and :232 | The claim that no reference-layout run exists for seeds 4-6 at 8 s conflicts with tracked eph1_off records for seeds 4, 5 and 6. Unknown whether eph1_off equals the reference configuration (coupling off). | (a) State that eph1_off runs exist, unscored. (b) Score them (cheap, see tests). (c) Leave as is if eph1_off is not the reference. Keep one sentence at :232. |
| O3 | methods.tex:41 and supplement.tex:98 | Software versions are inconsistent. 0.5.10 appears in the supplement and backmatter but not in Methods. Counts conflict: 31 tracked records (git ls-files) vs 66 files on disk (grep includes untracked and logs). The README receipt says 66. Also the axis-1 reference seed 1 is on 0.5.9, and the 15 ms axis-3 level is 0.5.8 without delivery, against the Methods sentence. | Author confirms which count is the record set, then Methods lists 0.5.8, 0.5.9, 0.5.10 with counts. Correct the T1 axis wording as the numbers-B lane proposes, after checking the records. |
| O4 | results.tex:411 and :420 | Same-object numbers disagree: gamma depth correlation 0.853 with cross terms (r) vs 0.845 for the constrained optimum (the table row); 0.657 without cross terms (r) vs 0.66 (mid-depth). They are different quantities. Names are missing, not necessarily values. | Trace to receipts C5 and C7, name each quantity in each sentence, and fix the table row label. Likely a labeling edit, but the author must confirm. |
| O5 | results.tex:445-458, :413 | The band-mean profile correlation has three names (r_gamma, 'gamma depth correlation', r(P,y)) and r_gm = r_gamma at the optimum. | Pick one symbol (for example r_y) for the band-mean profile correlation and keep r_gm for the scored map. Touches the table, caption, text and Methods:278. |
| O6 | results.tex:378 | 'All eight arm-outcome' differences. Table tab:t8 has 4 controls x 4 outcomes = 16. | Count against t8b_summary.json and name the set (for example eight r_ab and r_gm differences). Needs data. |
| O7 | results.tex:57-62, 83, abstract, discussion:31 | Whether a sealed verdict word INCONCLUSIVE counts as the one allowed hedge. The table cell at results:83 is kept unchanged. | (a) Keep the abstract as the keeper and the table cell as a verdict label (plan as written). (b) Keep results:494 'descriptive, uncorrected' as the keeper and restore verdict words. |
| O8 | results.tex:59-62 | 'As sealed' for the 10-80 Hz band conflicts with the abstract, which says the band was chosen after re-reading seeds 1-3. Arm B 'passes all four criteria' lacks the post-hoc qualifier. | State the seal date and re-read date from the S8 record, drop 'as sealed' if the seal postdates the re-read, and add the post-hoc qualifier at the first Results mention. |
| O9 | results.tex:59 pre-seal smoke run, :260 and :262 untracked trials, :57 counts not in checkout, :298 producer absent | Results report items with no record. Delete, record, or rerun are all claim-touching. | Delete the sentences (cheapest), or add records through the tests listed. Pre-seal unrecorded runs are a bias risk: disclose once in Methods. |
| O10 | results.tex:494-495 and discussion | Observed value for the spectral-shift null: 0.725 from 70 placements (incoherent spectra) vs 0.720 from 59 (reported run) vs 0.724 unconstrained. 'Reruns the same search' is not true if the spectra differ. | Give the incoherent-spectra search its own row, state p is relative to 0.725, or reword. Needs author check. |
| O11 | methods.tex:6 and tables (SOM vs SST) | Same population is SOM in figures and tables, SST in the text. Fix belongs in generators and figure scripts. | Relabel figures to SST (cleanest) or add a one-line note. Not hand-editable in the generated table. |
| O12 | results.tex Q column in tables/sw_..._details.tex, methods:84, :114 | Q (nS) header in the table is the PORT_SPEC weight; Methods Q_XY is weight x tau in nS.ms. Also nominal vs realized in-degree basis (3,240 vs 3,239). | Rename the header and add a note at the generator (details_md_to_tex.py), and state basis in Methods:84. |
| O13 | methods.tex:292 vs results.tex:418 | 0.852 (rank-one grid) vs 0.853 (optimizer) for 'the largest' mid-depth gamma. | Name the search for each in one phrase (a lower bound on the optimum) or report one. Author confirms. |
| O14 | results.tex order (outline) | The flow lane proposes moving the readout subsection, Fig 4, Table 7, and the circuit-versus-optimum comparison. This is structural. | Accept the outline below, accept in part (only readout directly after the reference column), or keep the order and delete forward pointers only. |
| O15 | results.tex:329 and :389 (T8 vs T8B values) | 1.14 and 1.17 (T8) vs 1.17 and 1.20 (T8B) with no label; 'bitwise' reruns lack host and commit. | Label each value T8 or T8B and name host and commit for the bitwise claim. |
| O16 | discussion.tex:23 vs results.tex:400 | One inference worded two ways (which unit dominates the probe vs unit amplitude). | Use the single sentence 'density acts on the scored gamma map mostly through unit amplitude, which sets which unit dominates the probe' in Results and delete the copy in Discussion (the author confirms it keeps the proposition). |
| O17 | discussion.tex:73 and EPH-1 | EPH-1 results appear only in Discussion with no Methods or Results home, and a file path in the text. | Create a Methods paragraph (seal, alpha, readout intervals, receipt id) and one Discussion sentence; the author supplies seal and receipt details. |
| O18 | docs/receipts/m3_trace_2026-12-03/README.md:39 | Receipt says 66 eph1 records; tracked count is 31. Outside the manuscript. | Change to 'all 31 tracked EPH-1 records' after the count ruling above. |
| O19 | introduction.tex:15 and discussion:39-40 | Citations stated from abstracts only (Mulvey2024, Herrera2026). | Confirm full texts were read; if not, check the stated measurements and keep 'per abstract' once. |
| O20 | results.tex:48 | E0 PASS states that no control was run on the sealed raster. Reviewer will ask for the control. Test listed below. | Run the control (cheap), or label the table row 'pipeline only; controls not run'. |

### Proper tests proposed by the audit (rule 1)

New runs need a sealed spec before execution and owner authorization.

| id | claim | test | data | cost |
|---|---|---|---|---|
| T1 | E0 pipeline PASS (results:48,78): no rate-matched Poisson null or known-answer control on the sealed raster | Rerun E0 seeds 1-5 under the jax 0.10.2 environment (D11 reproduces exactly), apply 1000 rate-matched Poisson surrogates, a 5 ms jitter null and a planted 34 Hz modulation through the same estimators. PASS stands if the null never gives a peak excess over 4 inside the margin and the plant is recovered within E0 margins. | New runs: 5 module runs, 12 s each. Scoring is minutes. | About 1.5 h CPU, half a day of effort |
| T2 | C4/T1: the T1 winner lost deep alpha-beta (selection-to-fresh drop 0.32-0.47 to 0.24-0.34) and the cause is 'not established'; reference-vs-winner mixes setting, seed set and duration | 2x2x2 design (setting x seeds 1-3/4-6 x 8/12 s) with a random seed intercept, plus winner seeds 7-12 at 12 s and reference seeds 4-12 at 12 s. Reference minus winner CI excluding 0 at both durations means a real setting effect; otherwise report selection shrinkage. | Existing runs fill 3 of 8 cells per seed set. New: 9 runs for the 2x2x2 plus 6 (winner 7-12) plus about 6 more reference seeds. About 15 runs overall. | About 6.5 h CPU serial, under 1 h at 11 concurrent; 1 day plus seal |
| T3 | C12 T8 controls: 'ref higher' and 'control higher' labels from n = 3 with a 2SD/sqrt3 rule, no inferential test | Add 7 fresh seeds (4-10) per arm, 5 arms, 8 s, same host as T8B. Sealed paired exact sign-flip test on r_ab (n = 10, min two-sided p = 2/1024), Holm over 4 controls, BH for secondary outcomes, BCa CI. | 35 new runs; T8B hosts and delivery as recorded | About 10 h CPU serial, about 1 h at 11 concurrent; 2 days plus seal |
| T4 | E1/E1b: SST/PV effect on peak frequency confounded with PV count and total inhibition; E1b PASS is retrospective, and 'oscillation' is called by threshold | Pre-registered orthogonal N_PV x N_SST grid (3x3), with and without conductance-controlled GABA, 3 fresh seeds, surrogate-based oscillation test (1000 phase-randomized surrogates, window jackknife). Include arm B as a row for the prospective replication. | New: 54 module runs. E1b saved counts can pilot the surrogate test now. | About 9 h CPU; 1 week with seal |
| T5 | Readout-dependent claims (C3, C9, C10): 'inconclusive' attribution, sigma assumed, RWS proxy delay and GABA coefficient unvalidated, readout filtering untested | Re-score all 22 saved npz over sigma in {0.10,0.15,0.20,0.25} with sigma-specific nulls, delay {0..12 ms} x GABA coefficient grid (25 cells), and a depth/receptor filter family against matched-spread random filters. Zero-cross-term, full-spectrum and phase-randomized r_gm comparison on saved cross-spectra. Optional LFPy ground truth. | Saved npz (22 non-EPH runs plus EPH-1); no new simulation for the first three | Hours of CPU; 1-2 days |
| T6 | C7 depth placement: geometry-only account 'not excluded'; null has 20 draws, conditional on passing placements | Unconstrained max r_proto over 1330 placements, at least 1999 circular spectral shifts plus smooth-spectrum null; select on seed 1, evaluate on held-out seeds and on LANSA leave-one-area-out. Sealed decision rule. | Saved npz (sw, lfs s2-3, t8b_ref); clean confirmation npz not tracked, so rerun seeds 4-6 (3 runs) for them | 1-2 h CPU plus 3 runs; 1-2 days |
| T7 | Provenance: 14 dirty-tree records, T8 control arms with unknown delivery, axis-3/axis-1 version mix | Regenerate dirty-flagged runs (t1_sstd21 x2, t1_sstd7p5 x2, t1_sst42 x2, o38s x2, t8_ref x3) at one clean commit; compare to replica-noise floor from a 10-replica 1-ulp perturbation (SD of r_ab, r_gm, r_proto); event vs default route on 8 design runs. | 11 regeneration runs, 10 replicas, 8 route-check runs | About 9 h CPU; 1-2 days |
| T8 | C11 and leave-one-area-out: optimum 'not proven global'; 7 of 11 and mean 0.62 reported without interval | Bisect-over-r SDP/SOCP certificate (cvxpy) at sigma 0.15 and 0.20; Clopper-Pearson interval for 7/11 and an area-level bootstrap with refitting for the mean r (2000 draws). | Saved readout_joint_*.json and readout_capacity_loao.json; no new simulation | Minutes of compute; 1 day |
| T9 | Closed-form S-only value 0.655-0.662 is 'inferred' | Compute mean over contacts -0.6 to -0.3 of exp(-(z+0.4)^2/0.15^2) (about 0.658 by hand) and assert it in the data script; replace 'we infer' with the value. | Kernel definition only | 10 minutes |
| T10 | Probe geometry (tilt, offset, N) described on 3 seeds with no test; bin set not held fixed | Fixed-bin re-analysis on saved probe_geometry files; add seeds 4-10 at N = 4000; mixed model with Holm over the 36 cells. | Saved results/viz/paper_w5; 7 new runs for n = 10 | About 2 h CPU; 1-2 days |
| T11 | T8B collective dynamics 'not identified' (coherence nonzero in 7 of 24 cells, uncorrected) | Circular-shift null (2000 draws, lags of at least 1 s) per cell from saved npz, BH-FDR across 24 cells. | Saved t8b npz (5 arms x 3 seeds) | Minutes; half a day |
| T12 | EPH-1: positive control failed, readout insensitivity vs null effect not separated | Planted gains 0-30% on saved EPH-1 series, minimum detectable effect at 80% power, TOST equivalence at +/-10%. | Saved EPH-1 npz (10 seeds per arm) | Minutes; 2 days |
| T13 | Mechanism hypotheses: M fast mode vs S-fed tails; weights set both bands; fast-generator need; analytic loop products | Specparam/IRASA on saved M spectra with surrogates; S->M lesion runs; sealed weight response surface; rate-matched PV-kinetics perturbation; linear-response eigenmodes vs simulated peaks. | Saved t8b npz for the first; new runs for the rest (3 to 54 runs each) | Between hours and 15 h CPU each; 1 day to 1 week each |
| T14 | Stationary drive vs peri-stimulus drive, three-unit discretization, family-wide negative claim, not-run T2-T4 | Peri-stimulus simulation; 5-unit column; sealed multi-parameter search with hold-out; run T2, T3, T4. | New runs (3 to 450 each) | About 18 to 130 h CPU; 1 to 2 weeks each. Alternative is to state each as a limitation with the named test. |
