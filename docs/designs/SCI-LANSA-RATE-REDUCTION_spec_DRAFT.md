# LANSA rate-level reduction: specification (DRAFT for scientific review)

Status: design only. No simulation, no JaxFNE run, no manuscript edit, no new mechanistic claim. Thresholds marked
PROPOSED are not frozen; the owner or reviewer confirms or replaces them before any run, and this file is committed
and pushed before that run (seal). Engineering checkpoint: `bc5ab98`. `V2_LOCAL_OPERATION = FAIL` (project_check
output) is a separate scientific failure and is not affected by this spec.
Authority: owner decision 2026-11-29 (specification and review only).
Scope: the reference layout of the manuscript, `e2_3unit_n4000_dens_k1_kd1_sst15`. The 21-bin ladder is out of scope.

Every constant in §1 was read from the source named in it. Derived numbers are marked "derived" and are computed from
those constants by the code path named; none is measured.

---

## 1. Reference system (source facts)

Sources: `jomission/laminar/caminos_stack.py` (`layout`, `build_config`, `lfp_weights`); `jomission/laminar/caminos_e0.py`
(`RULES`, receptors, `drive_spec`); `scripts/run_e2_stack.py` (run, recorded keys, proxy); `scripts/e2_motif_figure.py`
(`rws`, `cross_spectra`, `probe_power`, `SIGMA`); `scripts/e2_scorer.py` (`unit_spectra`); `jomission/laminar/caminos_analysis.py`
(peak estimator); JaxFNE v0.5.8: `jaxfne/emitters_adex.py` (`ADEX_CELL_TYPE_DEFAULTS`, `adex_step`, `simulate_adex` step
order), `jaxfne/_construct_adex.py` (drive, `ext_lambda`).

### 1.1 Cell model (JaxFNE v0.5.8, Table 1 values; Euler integration, dt 0.1 ms)

| type | C pF | gL nS | EL mV | VT mV | Δ mV | Vreset mV | a nS | b pA | τw ms | Tref ms | spike threshold VT+5Δ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| E | 200 | 10 | −65 | −50 | 2.0 | −65 | 4 | 50 | 500 | 5 | −40 mV |
| PV | 200 | 10 | −65 | −50 | 0.5 | −65 | 0 | 0 | 500 | 5 | −47.5 mV |
| SOM | 200 | 10 | −55 | −50 | 2.0 | −65 | 4 | 80 | 500 | 5 | −40 mV |

Membrane: C dV/dt = −gL(V−EL) + gL·Δ·exp((V−VT)/Δ) − w + Σ_r g_r(E_r − V).
Adaptation: dw/dt = (a(V−EL) − w)/τw per step; on spike V → Vreset, w → w + b, refractory Tref.
PV has no adaptation. E and SOM have adaptation with τw = 500 ms.

### 1.2 Synapses

Conductance update per step (JaxFNE docstring, step 3): g ← g·(1 − dt/τ_r) + Σ |w| (arrivals). Arrivals are delayed by
d = 2 ms (20 steps) on every edge, including inter-unit and external edges.

| receptor | τ ms | E_r mV | used by |
|---|---|---|---|
| AMPA | 2 | 0 | E→E, E→PV, E→SOM, inter-unit E, external |
| GABA | 8 | −80 | PV→E, PV→PV, SOM→PV |
| GABA_sst | 15 (`sst15`) | −80 | SOM→E only; weight scaled by 8/15 |

Intra-unit rules (per unit, `RULES`; p = p_loc, §1.3):

| rule | pre→post | receptor | weight nS |
|---|---|---|---|
| e_e | E→E | AMPA | 2.0 |
| e_pv | E→PV | AMPA | 3.0 |
| e_sst | E→SOM | AMPA | 3.0 |
| pv_e | PV→E | GABA | 5.0 |
| pv_pv | PV→PV | GABA | 5.0 |
| sst_e | SOM→E | GABA_sst | 5.0 × 8/15 = 2.67 |
| sst_pv | SOM→PV | GABA | 5.0 |

Absent: PV→SOM, SOM→SOM, and any external input to SOM. Consequence (derived from `RULES` and the drive's target
list): SOM cells receive only AMPA from E (local and inter-unit) and no inhibition.

Inter-unit (adjacent units, E source; weights 2.0 nS to E, 3.0 nS to PV and SOM; AMPA): p(a→b) = 2·K_INTER/n_nb(b)/N_E(a),
K_INTER = 80, n_nb = 1 for an end unit, 2 for M. Derived: p(S→M) = 0.01383, p(D→M) = 0.03141, p(M→S) = p(M→D) = 0.04362.
Every unit's E cells receive 160 inter-unit E inputs in total (S: 160 from M; M: 80 from S and 80 from D; D: 160 from M).

### 1.3 Sizes and in-degrees (`layout`, reference mods n4000, dens, k1, kd1, sst15)

| unit | depth rel. L4 | N_E | N_PV | N_SOM | ρ = N_SOM/N_PV | local p |
|---|---|---|---|---|---|---|
| S | −0.4 | 5785 | 868 | 217 | 0.25 | 0.14 |
| M | 0.0 | 3668 | 344 | 344 | 1.0 | 0.14 |
| D | 0.3 | 2547 | 159 | 319 | 2.0 | 0.14001 |

Total 14251 cells. Local p is K_E·(density/mean density)/N_E per unit (`local_p`, kd1), so the local in-degree from E
differs by unit. Derived in-degrees onto each E cell of a unit: from local E 810 (S), 514 (M), 357 (D); from PV
0.14·N_PV = 121.5, 48.2, 22.3; from SOM 0.14·N_SOM = 30.4, 48.2, 44.7; from neighbour E 160 (§1.2); external 560 Poisson
sources. Local in-degree from SOM onto E is 0.14·N_SOM, not the rule's full weight. For the SOM→E conductance, see §1.2.

### 1.4 Drive

External: 560 private Poisson sources per E and PV cell (`drive_spec(0.07, seed)`: n_sources = round(0.07·8000) = 560),
4 Hz each, AMPA weight 2.5 nS, delay 2 ms, `target_cell_types` E and PV. Per step the mean count is
λ = 560·4·0.1e-3 = 0.224 (JaxFNE `_construct_adex.py:958`). Derived mean external conductance per E or PV cell:
g_ext = λ·2.5 nS / (1 − 0.95) = 11.2 nS (gL = 10 nS). No DC current in this layout (no `ipv` or `isom` token). The
realized target set is not verified; see D-9.

### 1.5 Observation (what the data report)

Recorded by `run_e2_stack.py`: per-block spike counts; `g_nS`, the recurrent conductance summed over the E cells of each
unit, one column per (unit, receptor), with the exponential filter `exp(−dt/τ)` and the 2 ms delay; rasters of 200 E,
50 PV and 50 SOM cells per unit. Not recorded: V, w, per-cell conductances, and the external drive.

RWS readout (`e2_motif_figure.rws`, from the saved `g_nS`): per unit, with d_RWS = 6 ms,
y_u(t) = Σ_{AMPA cols} |g·(−65 − E_r)| − 1.65·Σ_{GABA cols} |g·(−65 − E_r)|, the GABA term evaluated at t + 6 ms
(`ia[:-d] − α·ig[d:]`). Because g ≥ 0 and the driving force has fixed sign per receptor, |·| is inert, so y is
linear in g. Coefficients: 65 for AMPA, 15 for GABA and GABA_sst. α = 1.65 and the 6 ms delay are marked "origin not
verified" in the code (`scripts/e2_motif_figure.py:49`).

Spectra (`cross_spectra`, `unit_spectra`): 1 kHz bins (mean of 10 steps); discard 2 s; 1 s windows; per window demean;
DPSS with NW = 2 (K = 3 tapers).

Depth map: P_c(f) = Σ_{u,v} K_{cu} S_{uv}(f) K_{cv}, with K_{cu} = exp(−(z_c − z_u)²/(2σ²)), σ = 0.15 (code marks it an
assumption), 21 probes at z_c = −0.6 … 0.4, z_u the unit depths. Band profiles are normalised by the maximum over depth
per frequency. Verdict bands ("image"): α 10–30 Hz, γ 50–150 Hz.

Rate peak (`caminos_analysis.spectral_peak`, different estimator): Welch, 1 s Hann, 50% overlap; aperiodic fit 10–150 Hz;
peak search 20–80 Hz; excluded ±8 Hz; oscillation call if peak excess ≥ 4 and f_pk not within 2 Hz of 20 or 80 Hz.

### 1.6 Discrepancies found while reading

- D-1. The manuscript Methods defines H(ω) = (iωI − J)^{-1} (`paper/jomission_lansa/sections/methods.tex:73`). That form
  omits the 2 ms delay on every edge (§1.2). It holds only for a delay-free J. Not edited here; amend in the next
  manuscript cycle.
- D-2. The proxy filter is exp(−dt/τ) (`run_e2_stack.py`), but the simulator uses 1 − dt/τ (JaxFNE docstring: 0.951229 vs
  0.95 per step for AMPA). The observable is defined as the recorded proxy; the reduction must use that filter for C.
- D-3. The RWS GABA term is evaluated 6 ms after the AMPA term. Phase statements must state this sign and alignment.
- D-4. The recorded g excludes the external drive, so the readout sees the drive only through recurrent activity.
- D-5. Two estimators are in use: Welch Hann for rate peaks, DPSS for the LFP map. A falsifier must use the estimator of
  its own observable.
- D-6. V and w are not recorded, so the operating-point mean membrane and adaptation cannot be read from existing records.
- D-7. The reference seeds mix JaxFNE 0.5.9 and 0.5.8 (manuscript Software paragraph). A reduction calibrated on one
  version is not evidence for the other.
- D-8. The record of `model.simulate` may or may not return V (`_model_simulate.py` uses `record_v=True` in other paths).
  UNKNOWN until checked.
- D-9. The realized Poisson target set (E and PV) is declared in `drive_spec`; the run path is not verified against it.

---

## 2. Reduction

### 2.1 Level (decision D1)

- R-mean: deterministic mean-field. States are conductance means and adaptation means; rates are Φ of those means.
- R-noise: adds fluctuation dependence (input variance per receptor) to Φ. Required unless the comparison in §5 shows R-mean
  reproduces the spiking mean rates and linear responses.

Recommendation (reviewer to confirm): R-noise. The operating point is noise-driven (sparse Bernoulli wiring, Poisson
drive), so a mean-only closure is expected to fail.

### 2.2 State per unit u (dimension 8)

x_u = (g_{E,A}, g_{E,G}, g_{E,Gs}, g_{P,A}, g_{P,G}, g_{S,A}, w_E, w_S),
where g_{p,r} is the mean conductance (nS) of receptor r on population p (P = PV, S = SOM) and w_p the mean adaptation
(pA) of E and SOM. Total dimension 24 for the three units.

### 2.3 Dynamics (ν in spikes/ms; the conductance and adaptation equations are the reduction's)

- Conductance: dg_{p,r}/dt = −g_{p,r}/τ_r + Σ_q K_{pr←q} · ν_q(t − d), with K = (in-degree × weight) in nS, d = 2 ms.
  Inputs from neighbour units and from the external source enter with the same delay. External: ν_ext = 4 Hz per source,
  K_ext = 560 · 2.5 nS.
- Adaptation: dw_p/dt = (a_p(V̄_p − EL_p) − w_p)/τw + b_p·ν_p, for p = E, S.
- Rates: ν_p = Φ_p(x_u), the stationary rate of one cell of type p under mean input x_u (plus fluctuation terms under R-noise).
  Φ_p has no closed form here (exponential term, refractory period, conductance input). It is estimated numerically (§4).
- V̄_p: the stationary mean membrane potential from the current balance of the mean conductances and w_p. Its linearisation
  is part of Φ_p.

### 2.4 Delayed linear form (replaces the delay-free H of D-1)

Let δν be the deviation of rates, and H_p(s) the transfer from conductance input to rate of population p, including its
membrane and adaptation dynamics (estimated, §4). Receptor filters are F_r(s) = 1/(s + 1/τ_r), with s in 1/ms.
Then

- δg(s) = Λ(s) · K · e^{−sd} · δν(s), with Λ(s) = diag over (p, r) of F_r(s);
- δν(s) = H(s) · δg(s).

The closed-loop operator is M(s) = H(s) · Λ(s) · K · e^{−sd}, and the modes are the complex s with

  det(I − M(s)) = 0.

Frequency f = Im(s)·1000/(2π) Hz; decay rate Re(s) in s⁻¹; damping ζ = −Re(s)/|s|. The manuscript's J-eigenvalue
construction is a special case without the e^{−sd} factor and is not used for the reference.

Adaptation implies a slow mode. Derived: with adaptation as the only slow process, Re(s) ≈ −1/τw = −2 s⁻¹ (τw = 500 ms).
That mode lies outside the scored bands; it can still enter the 10–30 Hz estimates.

### 2.5 Observation

Observation is linear in g (§1.5), so C is a fixed matrix on the conductance states. Per unit u, the RWS readout in
frequency domain is Y_u(s) = 65·g_{E,A}(s) − 1.65·15·Σ_{GABA cols} g_{E,r}(s) · e^{+6 ms · s}, with recurrent g only
(D-4) and the proxy filter (D-2). The depth map is the kernel K of §1.5 applied to Y.

---

## 3. Operating point

- Definition: the stationary (or statistically stationary) state x*, ν*, w*, V̄* of the reference configuration, one JaxFNE
  version (D-7), one seed per estimate.
- Estimation: time averages over [2 s, T] (the 2 s discard equals 4 τw, as in the analysis). Rates per population from the
  recorded counts. Conductance means from `g_nS` onto E cells only. V̄* and w* require a recording path (D-6, D-8).
- Stationarity (PROPOSED): rates in four consecutive windows of equal length differ from their mean by ≤ 10%. Otherwise: stop.
- Closure check (PROPOSED): Φ_p(x*) equals ν*_p within 15% for each population. Otherwise: stop (S1).

---

## 4. Linear response: estimation

- Perturbation: a sinusoidal modulation of the external rate of E and PV, given as a per-step schedule
  (`simulate_adex`, `ext_lambda` as a `[n_steps]` or `[n_steps, M]` array; per-unit groups via `ext_target_groups`). Amplitude
  ε ≤ 5% of λ (PROPOSED); frequencies 2–200 Hz, log-spaced (PROPOSED).
- Precondition: the layout path (`Simulation(poisson_drive=…)`, constant rate) and the schedule path must be shown to give
  the same baseline statistics. UNKNOWN until checked.
- Estimator (preferred): with the modulation as known input U(ω), H(ω) = X(ω)/U(ω), with X the population rates or receptor
  conductances. Averaged over ≥ 3 noise seeds (PROPOSED). The spread across seeds bounds finite-size bias.
- Noise: S_ξ estimated from the unmodulated runs. Needed for the peak statistic in §5.
- Linearity test (S2): H at ε and 2ε must agree to within 20% (PROPOSED).
- Decision D2: estimate H_p from the network (preferred for the first pass, no single-cell approximation) or from
  single-cell numerics (cross-check). Network-estimated H is calibrated on the same network it predicts, so validation
  must use held-out seeds and held-out perturbation families (§6).

---

## 5. Eigenmodes and observability

- Roots of det(I − M(s)) = 0 for Im(s) in [0, 2π·200 Hz], found by argument-principle counting, Newton continuation from a grid,
  and rational fitting of H(s) for analytic continuation. The fit is validated on held-out frequencies.
- Participation of population p in unit u for mode k: P_{k,(u,p)} = |ψ_{k,(u,p)} φ_{k,(u,p)}| / Σ, with right and left eigenvectors
  ψ_k, φ_k of the linearised loop.
- Observability: O_k = |Y ψ_k| (§2.5). A mode is visible in the observable if its predicted peak excess, computed by the same
  estimator and noise S_ξ as the data (§1.5), is ≥ 4 (the existing threshold, reused).
- Resolution: the Lorentzian half-width is |Re s|·1000/(2π) Hz. The 2 Hz multitaper half-bandwidth sets the resolution of the
  LFP map; the rate estimator resolves 1 Hz.

---

## 6. Validation

- Calibration: network seeds 1–3 (reference seeds; D-7 applies).
- Held-out: at least 3 new seeds (new connectivity draws, same layout; PROPOSED). Not used for H or G.
- Held-out perturbation families (not in calibration):
  - P-H1: external modulation of E only (calibration used E and PV together).
  - P-H2: external modulation of unit M only (inter-unit path).
  - P-H3: SOM-targeted constant current (`isomUV` token; SOM is driven by no external input in the layout).
  - P-R (rate-matched control for P-H3): the same current plus an external-rate change that holds the E rates within 5% of
    baseline (PROPOSED). The layout grammar has no E-rate token; adding one needs its own seal.
- Metrics: complex gain error |H_pred/H_meas − 1| and phase error (degrees), per unit, population and band, from 5 to 150 Hz;
  and the error of the predicted RWS spectrum in the depth map.
- Pass (PROPOSED): median gain error ≤ 25% and phase error ≤ 30° over 20–80 Hz, across all held-out families. Any family
  failing: S3.
- Independence: a run the reduction did not see, on a seed it did not see, with a family it was not fitted on. Calibration
  on the same run is not validation.

---

## 7. Falsifiers

Each falsifier has a result fixed before the run.

- F1 (existing peaks): for each unit, the predicted rate and RWS spectral peaks, with the §1.5 estimators applied to the
  predicted spectrum, must match the measured peaks of the reference records: |Δf| ≤ 2 Hz and presence or absence in both
  (PROPOSED). The measured peak values are not read in this phase (UNKNOWN); reading them is the first step of the run.
- F2 (50–150 Hz mode): the reduction must predict a root with f in 50–150 Hz and peak excess ≥ 4 in the predicted spectrum,
  if and only if the spiking spectrum shows one with the same estimator. A disagreement in either direction rejects any
  gamma attribution to a mode.
- F3 (decomposition, §8): the ablations must change the predicted mode set as the subsystem claim says, and the spiking
  ablations (rate-matched) must show the same change.
- F4 (delay): compare the delay-free and delayed mode sets. If a mode in 20–150 Hz moves by more than the F1 tolerance when
  the delay is included, the delay-free form (D-1) is refuted for this network.

---

## 8. The decomposition hypothesis (a hypothesis to test, not an assumption)

Not assumed: that the E–PV loop alone generates the 50–150 Hz activity and the E–SOM loop alone generates the 10–30 Hz
activity. The test:

- Compute the modes of (a) the full coupled reduction; (b) the E–PV subsystem (SOM feedback removed: sst_e and sst_pv set to
  zero); (c) the E–SOM subsystem (PV feedback removed: pv_e and pv_pv set to zero).
- Decomposition is supported only if a subsystem reproduces a full-system mode (|Δf| ≤ 2 Hz, |Δζ| ≤ 0.1, PROPOSED) with
  observability O_k comparable to the full mode, and the full modes are not reproduced by either subsystem alone (if they are,
  the decomposition is not needed).
- Spiking analogues: rate-matched ablations (pv_e = 0; sst_e = 0), each with E rates held within 5% of baseline. These are
  new runs and not part of this phase.
- The single-seed hand-chosen weight runs in the manuscript are hypothesis sources only.

---

## 9. Stopping rules

Any one of these ends the mechanistic interpretation. None is overridden by a good fit elsewhere.

- S1 Operating point: not stationary (§3), or the closure check fails.
- S2 Linearity: H at ε and 2ε differ by more than 20%.
- S3 Held-out prediction: any held-out family fails the §6 pass criteria.
- S4 Peaks: any F1 mismatch, or F2 disagreement.
- S5 Observability: a predicted mode with peak excess < 4 is claimed as present in the data, or a data peak is unexplained by
  any predicted mode with observability.
- S6 Version: the reduction calibrated on one JaxFNE version fails on the other.
- S7 Identifiability: H fitted on different calibration seeds differs by more than 20% (PROPOSED).

Pass path: only if S1–S7 pass and F1–F4 hold, the reduction may be called a local approximation around the stated operating
point. Even then it does not establish a mechanism. It supports the hypothesis in §8 as something to discriminate.

---

## 10. Decisions for the owner and reviewer (ranked)

1. D1: reduction level, R-mean or R-noise (§2.1). Recommended: R-noise.
2. D2: transfer-function estimator, network or single-cell (§4). Recommended: network first, with held-out validation.
3. Thresholds marked PROPOSED (§3–§9): confirm or replace before any run.
4. Recording: V and w per population. Check whether `model.simulate` returns V with `record_v` (D-6, D-8); otherwise a new run path.
5. Rate-matched control: a new E-rate modifier needs its own seal (§6).
6. JaxFNE version for all new runs: a single version (D-7). 0.5.8 is the minimum admitted version (manuscript Software).
7. Confirm D-1 for the manuscript's next cycle: the Methods formula must carry the delay.

## 11. Not in scope

No simulation or run; no manuscript edit; no change to the Methods formula; no claim about the motif; no change to any
acceptance criterion or gate; no reading of reference peak values (that is the first step of a later run, not this phase).
