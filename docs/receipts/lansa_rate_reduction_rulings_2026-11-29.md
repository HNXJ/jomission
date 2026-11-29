# LANSA rate-reduction: owner rulings, 2026-11-29 (recorded for authority)

Source: owner decision packet pasted in the session on 2026-11-29. Recorded here so that the design documents cite a
file, not a chat message. Wording is condensed; decisions are exact.

## Decisions

| decision | ruling |
|---|---|
| D1 reduction level | R-noise, with R-mean as mandatory baseline. Test whether R-noise improves held-out predictions. |
| D2 transfer-function estimator | Network-level empirical response first. Single-cell estimator as an independent cross-check. |
| thresholds | Not frozen. Derive or calibrate them with independent numerical controls; do not select thresholds to fit LANSA outcomes. |
| simulation | Not authorized. Specification and independent scientific review only. |
| D-1 (manuscript) | Approved as a manuscript defect: the delay-free Jacobian formula is not an exact representation of the delayed reference circuit. Correct in a separately reviewed manuscript cycle, preserving any use as an explicitly labelled approximation. |

## Required corrections (P0 and P1)

- P0 closed vs open loop: define whether H_p is an isolated population susceptibility or a network response; do not reuse a
  closed-loop estimate as open-loop gain.
- P0 continuous vs discrete: discrete-time linear response, or quantify the continuous approximation error.
- P0 noise closure: define how input variance and covariance enter Φ_p.
- P0 RWS observation: preserve the proxy's exponential filters and the 6 ms relative alignment; the time advance is an offline
  transformation, not causal feedback.
- P1 modal analysis: bounded region, root-counting completeness, numerical residuals, convergence criteria.
- P1 participation and observability: modal participation is not spectral power; for nonnormal dynamics excitation and
  left/right eigenvectors matter; a mode's existence does not guarantee an observable peak.
- P1 statistical validation: per-family, per-population coverage with uncertainty and independently defined failure criteria;
  no pooled median-only acceptance.

## Scientific corrections

1. Adaptation does not imply an eigenmode at s = −1/τ_w. Describe −1/τ_w as an uncoupled reference timescale.
2. The subsystem test needs matched operating points. Compare (a) the full circuit at its operating point, (b) a mathematical
   loop removal with the original operating point held fixed, (c) a physically realizable rate-matched spiking ablation.

## Next authorized work (owner)

1. Correct the mathematical specification (open/closed loop).
2. Check source-level realizability of perturbation and recording interfaces.
3. Define the minimal R-mean and R-noise closures and their independent comparison.
4. Obtain a non-writer scientific review, preferably with an independent derivation of the characteristic equation.
5. Return corrected thresholds and the validation contract for freezing.

Status at the ruling: D1 and D2 selected; mathematical revision authorized; thresholds, simulations and new mechanistic claims
gated. `dev@bc5ab98` unaffected.
