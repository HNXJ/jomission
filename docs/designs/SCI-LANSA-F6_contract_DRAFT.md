# F6 contract: adequacy of the approximate open-loop operator H_P^full (DRAFT, frozen before execution)

Status: pre-execution contract. Committed before any F6 run; a change to any frozen item below requires a new contract version and a
rerun. No simulation has been run under this contract. Owner decision in force (2026-11-29): H_P^full is kept as an explicitly
approximate closure; F6 decides whether it may be used for mechanistic mode attribution. If F6 fails, H_P^full is not used for
mode attribution and the age-resolved renewal formulation is derived. The negative result is preserved.

Reference: `docs/designs/SCI-LANSA-RATE-REDUCTION_spec_DRAFT.md` (rev 7), §2.2 (input b_P per Hz), §2.4 (H_P^full, κ_act, β_P,
D_P, refractory factor), §2.7 (noise), §8 (F6). Source: JaxFNE tag v0.5.8 = commit 11957afa (`emitters_adex.py`).

## 1. Question

Does H_P^full(ω) predict the complex linear response of a population of reference-type E cells to sinusoidal modulation of its
external Poisson rate, within a frozen tolerance, over 2–200 Hz, at the reference E-population operating point, on seeds not used
for calibration?

## 2. Population and input (fixed)

- Cells: N = 2000 AdEx E cells, no recurrence (single population, so G = 0 and the closed loop is trivial).
- Cell parameters: the E defaults of §1.1 (C 200 pF, g_L 10 nS, E_L −65 mV, V_T −50 mV, Δ 2.0 mV, V_reset −65 mV, a 4 nS,
  b 50 pA, τ_w 500 ms, refractory 50 steps). Threshold V_T + 5Δ = −40 mV; R = 25 mV.
- Refractory: 50 steps (on). Control arms change it as stated in §4.
- Drive: external Poisson AMPA, 560 sources per cell, weight 2.5 nS, τ_A 2 ms (d_A = 0.95), delay 20 steps, time-varying
  per-step rate: λ(t) = 560 · r(t) · dt/1000 with r(t) = r0 + ε·sin(2πft) (Hz). No other input.
- Operating point: r0 is chosen so that the population's mean spike rate equals the reference E-cell mean rate. The reference rate
  is read from the calibration receipts (T8 reference, `results/laminar_e2/`) and recorded in the F6 receipt before any run. It is
  not assumed here. Arm B (§4) uses a second rate, to be fixed the same way.
- Operating-point measurements (calibration seeds only): p̄ (spike rate × dt), V̄_act (mean V over active steps), w̄_act (mean w over
  active steps; L3), F_P = mean of exp((V − V̄)/Δ) over active steps (α caveat, §2.4), and κ_act (§5). The approximation uses these,
  not any value from the test seeds.

## 3. Prediction

Predicted response to the rate modulation, per step and per Hz, in the notation of §2.2 and §2.4:

  R_pred(f) = H_P^full(e^{iωdt}) · b_P(e^{iωdt}) with b_P = (0 − V̄_act)·2.5·0.056·F_A(z)·z^{−20} (per Hz),

with H_P^full = κ_P (dt/C)(1 − cz⁻¹)/[D_P(z)·(1 + p_act S(z))], κ_P = (1 − r̄)κ_act, and every quantity measured as above. The
F_P caveat is applied as in §2.4 (F_P times the exponential term in α_P), with F_P measured.

## 4. Arms and controls (all run on the same kernel and sampling)

| arm | population | refractory | prediction | role | must |
|---|---|---|---|---|---|
| A (test) | rate r0 (reference E rate) | 50 steps | H_P^full | the test | be assessed by §6 |
| B (test, second OP) | rate r1, fixed as in §2 | 50 steps | H_P^full | the operating-point dependence | be assessed by §6 |
| C (null) | as A | 50 steps | — | ε = 0; measures the estimator's floor | show no response beyond the floor |
| D (linearity) | as A | 50 steps | H_P^full | ε and 2ε | agree within the floor |
| E (positive control) | as A with refractory 0 | 0 | H_P^full with the refractory factor removed | tests the machinery (α, β, D_P, κ_act, estimator) | pass §6 |
| F (negative control) | as A | 50 steps | H_P^full with the refractory factor removed | tests whether F6 has power to see the refractory term | fail §6 at some frequency where |factor − 1| exceeds the tolerance of §6; if it does not, F6 is UNKNOWN and no conclusion is drawn |

Modulation amplitude: ε1 = 2% of r0 (candidate); ε2 = 2·ε1 (arm D). The response to ε1 must be linear within the floor.

## 5. Estimator and calibration

- Input to the estimator: the known modulation s(t) = sin(2πft) at each frequency f on a log grid of 12 values in 2–200 Hz.
- Response: per-step population spike probability p(t) = (number of spikes at step t)/N. The complex amplitude at f is
  A_p(f) = (2/T)·Σ_t p(t) e^{−2πi f t}, over an integer number of cycles after a 2 s discard (≥ 4τ_w). Each run is T = 20 s.
- Measured response: H_meas(f) = A_p(f)/(ε·b_P(f)) with ε in Hz (rate amplitude) and b_P as in §3, so H_meas is per step per pA and comparable with H_P^full.
- κ_act calibration (calibration seeds only): a DC current step δI on the same population gives G0 = δp/δI. With H_P^full(z = 1) =
  (1 − r̄)² κ_act (dt/C)(1 − c)/D_P(1), solve for κ_act (linear in κ_act through β_P and the b-term). κ_act is then fixed. This is
  a calibration of the DC scale; the test is then the frequency dependence and the complex error of §6, which κ_act enters but
  does not fix on its own. The DC error is zero by construction after this fit, so it is reported as a calibration residual and is not a test.
- Seeds: ≥ 10 calibration seeds (κ_act, operating point, floor) and ≥ 5 held-out seeds (scoring). Seeds are the drive key
  PRNGKey(seed); the seed set is fixed before the run and recorded.
- Estimator uncertainty: the standard error of H_meas(f) from the spread across held-out seeds; a block bootstrap over 1 s blocks
  within a seed as a check.

## 6. Acceptance (frozen before the run)

Error measures, per frequency f, on held-out seeds:
- gain error g(f) = ln|H_pred(f)/H_meas(f)|; phase error φ(f) = arg(H_pred(f)/H_meas(f)), wrapped to (−π, π].
- absolute complex error ε_abs(f) = |H_pred(f) − H_meas(f)|/|H_meas(0)|, reported near zeros of H_meas (where a relative ratio is
  unstable).

Tolerances (derived, not chosen after the data):
- Phase, derived from the F1 criterion (peak frequency within 2 Hz) and a second-order resonance of quality factor Q at f0:
  the phase slope at resonance is 2Q/f0, so a phase error δφ shifts the resonance by δφ·f0/(2Q). Requiring a shift ≤ 2 Hz gives
  δφ_max(f0, Q) = 4Q/f0. For a fixed phase error the shift is largest at the lowest Q (a broad resonance moves more), so the binding case is the
  lowest Q that counts as a mode. Operating rule: δφ(f) = 4Q_min/f with Q_min = 4 (candidate, to be confirmed by the owner before the run).
- Gain, derived from the presence criterion (peak excess ≥ 4, existing constant): a gain error must not move a peak of excess 4
  below the presence threshold, which allows a relative error of 1/4 = 0.25; tolerance |g(f)| ≤ ln(1.25) = 0.223 (candidate).
- Uncertainty term: a frequency passes the gain (phase) criterion if |g| ≤ max(0.223, 2σ_g) (|φ| ≤ max(δφ(f), 2σ_φ)), with σ from §5.

Pass rule for arm A (and B): the approximation passes at a frequency when both criteria hold; it passes F6 when it passes at ≥ 90%
of the 12 frequencies (candidate). The 90% level follows the family-coverage level of §11 of the spec. Arm C (null): the floor is the measured |A_p(f)| at ε = 0, and any test-arm response below that floor counts as zero.
Arm D: the ε2 and ε1 responses must agree within the floor at each frequency.
Arm E (positive control): must pass by the same rule. Failure means the machinery is wrong; F6 is then UNKNOWN for arm A.
Arm F (negative control): must fail at ≥ 1 frequency. If it passes everywhere, F6 has no power and the result is UNKNOWN.

These values are fixed in this file before the run. A post-run change to any tolerance, the 90% level, the Q_min, or the arms is
not permitted under this contract; it would be a new contract and a new run.

## 7. Outputs

- Receipt per run: seed, ε, r0, r1, T, N, refractory, κ_act, p̄, V̄_act, w̄_act, F_P, the 12-frequency table of H_meas, H_pred,
  g(f), φ(f), σ, pass/fail per frequency, arm verdicts, and F6 verdict.
- The receipt names the JaxFNE tag (v0.5.8, 11957afa) and the commit of this repository.

## 8. Falsifier and stopping rule

- F6 fails (arm A fails the pass rule, arm E passes, arm F shows power): H_P^full is not used for mechanistic mode attribution. The
  negative result is recorded, and the age-resolved renewal formulation is derived next (owner sequence step 5).
- F6 passes (arm A passes; arms C–F valid): H_P^full is retained only within the tested operating point (arm A and B rates), the
  tested frequency range (2–200 Hz), and the stated uncertainty. It is not extended to other rates without a further test.
- F6 UNKNOWN (arm E or arm F invalid): no conclusion on H_P^full; the cause is reported.

## 9. Kernel call (to be verified by the probe, not assumed)

Per-step state is obtained from the `adex_step` loop (v0.5.8 `emitters_adex.py:160`, returns ((V, w, ref), spk)) or from
`simulate_adex` (`:501–532`) with `record_v=True` for V. The noise is the kernel's Poisson external drive (`ext_targets`,
time-varying `ext_lambda` of shape [n_steps, M], `ext_weight`, `ext_receptor` = declared AMPA index, `ext_delay_steps` = 20,
`key` = PRNGKey(seed)). The probe must verify: (i) the time-varying `ext_lambda` path exists in v0.5.8 and matches the expected λ(t);
(ii) the drive reproduces the mean count of §2; (iii) the spike raster from `simulate_adex` equals the `adex_step` loop on a short run.

## 10. Implementation boundary

The smallest F6 probe: one population, arms C and A first (null and test), on the calibration seeds only, to fix κ_act and the
operating point. Then arms D, E, F and the held-out seeds, all under this contract. The probe is written as a script under
`docs/receipts/lansa_rate_reduction_f6/` and run by path. No LANSA network run, no manuscript change, no threshold change after the
first scored run.

## 11. Open items (not solved here)

- The downstream tolerance uses a second-order resonance model; the owner must confirm the candidate values (Q_min = 4; gain 0.25;
  90%) before the run. This file records them as candidates until then.
- The w-channel refractory coupling and the all-cell vs active-cell w̄ (spec L3) are not in H_P^full. F6 measures w̄_act but does not
  test the w-channel term separately.
- Lags beyond 50 steps in Var g are not covered by F6 (F6 has no noise-covariance test).
