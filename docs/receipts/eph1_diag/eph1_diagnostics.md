# EPH-1 positive-control STOP: exploratory mechanism diagnostics (2026-12-03)

Status: EXPLORATORY. Owner order 2026-12-03 (Hamm, chat): diagnose the stage B STOP from existing stage A/B arrays,
no new simulation, no retrospective verdict change. The sealed result (`docs/receipts/eph1_result.md`,
`EPH1_POSITIVE_CONTROL_STOP`, H06 NOT TESTED) is unchanged; nothing here replaces the failed positive control.

Producer: `scripts/eph1_diagnostics.py` (definitions D1-D8 in its docstring and comments). Output:
`eph1_diagnostics.json` (this folder; summary and per-seed values). Inputs:
`results/laminar_e2/eph1_{off,rec,a300}_n4000_s{1..10}_T8` (npz, json, `_q.npy`). Window 2-8 s; the spectral
measures D4 and D7 use the scorer's spectra, 5 non-overlapping 1 s windows after the 6 ms RWS shift. Seeds 1-10,
paired. Intervals: 95% t over seeds, n = 10, uncorrected; descriptive, not tests.

Review: Sonnet (evidence, 82/100) and Neon (gemini-4-neon-high, mechanism; six findings, run flagged by the wrapper
because the writer committed during it, result recovered from its log). Neon's D3 and D7 findings replaced two
measures of the first version: the first D3 index (variance of the field over the summed variances of its 12
channel terms) depends on the decomposition, because each cell's channel currents sum to zero; the first D7
comparison used cyclic seed pairs. Both are kept in the JSON and no longer read.

## Results

Values OBSERVED in the JSON. D1 field statistics, D4-D7 and D8 are measured from saved arrays; the D1 current ratio,
D2 and D3 are DERIVED by first-order formulas, with K, V_ref = -65 mV and the drive conductance as declared
constants.

| | S | M | D |
|---|---|---|---|
| D1 field SD, open loop (rec), mV/mm | 0.209 | 0.391 | 0.953 |
| D1 field mean, a300, mV/mm | -0.28 | 0.03 | -0.58 |
| D1 log field SD, a300 / rec | -0.023 [-0.067, 0.021] | 0.002 [-0.054, 0.058] | -0.014 [-0.035, 0.008] |
| D1 feedback current SD / common-mode recurrent synaptic current SD | 0.0057 | 0.0056 | 0.0102 |
| D1 feedback current mean, pA | -1.01 | 0.12 | -2.09 |
| D2 polarization SD, leak only (alpha K E), mV | 0.073 | 0.141 | 0.338 |
| D2 gL / g_tot | 0.177 | 0.170 | 0.168 |
| D2 polarization SD, loaded (x gL / g_tot), mV | 0.013 | 0.024 | 0.057 |
| D2 tau_eff = C / g_tot, ms | 3.54 | 3.39 | 3.35 |
| D3 inter-module index, var(E_k) / sum_m var(E_k from module m), rec | 0.50 | 0.49 | 0.85 |
| D3 dipole-referenced index (synaptic planes referenced to the soma plane), rec | 0.54 | 0.50 | 0.81 |
| D4 log normalized alpha-beta (10-30 Hz) power, a300 - off | 0.033 [-0.101, 0.167] | -0.028 [-0.058, 0.002] | -0.031 [-0.067, 0.005] |
| D4 log normalized gamma (50-150 Hz) power, a300 - off | 0.016 [-0.057, 0.089] | 0.085 [-0.011, 0.181] | -0.012 [-0.149, 0.125] |
| D6 field-E-count coherence, rec, alpha-beta / gamma | 0.41 / 0.50 | 0.35 / 0.32 | 0.80 / 0.55 |
| D6 coherence a300 - rec, alpha-beta | -0.015 [-0.052, 0.022] | 0.000 [-0.031, 0.032] | 0.002 [-0.029, 0.034] |
| D6 coherence a300 - rec, gamma | -0.008 [-0.032, 0.016] | 0.018 [-0.009, 0.045] | 0.007 [-0.047, 0.061] |
| D7 correlation over seeds of log 1-150 Hz power, off vs a300 same seed | 0.16 | 0.39 | 0.24 |
| D7 spectral-shape residual rho: paired / off vs off | 0.356 / 0.364 | 0.361 / 0.367 | 0.360 / 0.356 |
| D8 GABA share of the readout (RWS) variance | 0.87 | 0.89 | 0.85 |

D5 rates, a300 - off (Hz; off rate in brackets): every one of the 9 populations has an interval containing 0; largest
are D SOM -0.28 [-0.58, 0.03] (off 9.31) and M SOM -0.09 [-0.25, 0.06] (off 6.71); E cells |diff| <= 0.021 Hz.

## Reading (INFERRED; each line names its basis)

1. Weak effective polarization (D1, D2). At alpha = 3 the fluctuating feedback current is 0.6-1.0% of the
   common-mode recurrent synaptic current onto E cells. Its mean is -1.0 pA in S and -2.1 pA in D, a DC
   hyperpolarizing bias. The conductance load (g_tot about 6 gL) cuts the leak-only polarization SD of 0.07-0.34 mV
   to 0.01-0.06 mV. The membrane time constant of 3.4 ms passes alpha-beta (gain 0.91-0.92 at 20 Hz) and halves
   gamma (0.49-0.51 at 80 Hz). The estimate omits two terms of opposite sign: AdEx adaptation (a) adds a DC shunt,
   lowering it, and the exponential spike term amplifies polarization near threshold, raising it. The net direction is
   UNKNOWN because V is not saved. External drive is independent per cell, not common-mode, so the comparator
   excludes it; the fixed V_ref sets the driving force.
2. Moderate cancellation (D3). By the gauge-free indices, contributions from different modules cancel to about half the
   summed variance in S and M and to 0.8-0.85 in D. Cancellation reduces the field amplitude by at most about 1.4
   (1 / sqrt(0.49)); it is not the main factor.
3. The coupling reaches few of the readout's generators (D8, design). PV and SOM cells carry K = 0 (owner ruling in
   the principal sweep, `jomission/laminar/eph1.py` K_EPH_MM). 85-89% of the readout's variance is GABA current, set
   by PV and SOM spiking. E cells fire at 0.4-1.5 Hz against PV 5.7-22.0 Hz and SOM 4.8-9.3 Hz (D5 off rates), so
   the field acts on the readout only through sparse E spikes onto interneurons. This is a structural reason for low
   readout sensitivity, separate from the field's magnitude.
4. No redistribution, rate or timing signature (D4-D6). Normalized band power, rates and field-spike coherence show no
   paired change whose interval excludes 0. The open-loop coherence of 0.3-0.8 is phase-blind and mostly forward:
   the synaptic currents that drive the spikes also make the field. Changes outside the readout are not measured:
   phase, cross-module coherence and power below 10 Hz. log a_u weights 1-150 Hz uniformly, so opposing band shifts
   would cancel in it.
5. Pairing preserves little (D7). Across seeds, log power of the a300 run correlates with its same-seed off run at
   r = 0.16-0.39, and the paired spectral-shape residual equals the independent-seed residual. The a300 trajectory
   decorrelates from its twin, so the paired design has close to independent-seed power.
6. Scale. Readings 1-5 are consistent with readout insensitivity at this coupling scale. They do not select it over a
   null effect of the term. No sample-size or alpha scaling is derived: the response is not shown to be linear, and
   alpha invariance of the field is observed only for alpha <= 3 (D1). A larger alpha is excluded by the owner order
   ("do not increase coupling arbitrarily").

## UNKNOWN (not recorded, not reconstructable from saved arrays)

- Per-receptor field contributions: q holds plane totals, and the planes mix receptors (AMPA and SST-GABA share the
  basal and apical planes).
- Realized per-cell membrane potential, distance to threshold and adaptation current: V and w are not saved.
- Per-cell synaptic current fluctuations: g_nS holds population sums, so the D1 comparator is the common-mode part
  only.
- AdEx parameters of the executed engine (jaxfne 41beee6) beyond the defaults read from the installed package.

## Consequence for any EPH-2 (proposal, owner decides)

The diagnostics point to readout and design, not field strength. Candidate changes are a readout dominated by E
currents or E spikes, the interneuron sensitivity arms the spec already names (alpha 1, K_eph,PV = K_eph,SOM = +0.14 and -0.29 mm,
`EPH1_SPEC_DRAFT_2026-12-02.md` section 3), and longer runs or more seeds for
estimation power. Each is a new lineage needing a seal; none is authorized.
