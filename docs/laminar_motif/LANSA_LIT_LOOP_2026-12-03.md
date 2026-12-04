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
