# F6 preflight, 2026-11-29 (not scored; no held-out seed used)

Contract: `docs/designs/SCI-LANSA-F6_contract_DRAFT.md`. Owner confirmed the candidate tolerances as written (Q_min = 4,
gain 0.25, 90% of frequencies). This preflight found three problems that the frozen contract does not resolve. The scored run
is not started.

## 1. Reference operating point (observed)

Source: `results/laminar_e2/lfs_n4000_s{2,3}_T8.npz` (counts, 8 s, dt 0.1 ms; analysis window 2–8 s). Layout
`e2_3unit_n4000_dens_k1_kd1_sst15`, JaxFNE 0.5.8 (`ref_rate.py`, `ref_rate_2026-11-29.json`).

| population | seed 2 (Hz) | seed 3 (Hz) |
|---|---|---|
| E, all units | 0.756 | 0.732 |
| S_E / M_E / D_E | 0.410 / 0.732 / 1.578 | 0.403 / 0.754 / 1.449 |
| PV, all units (for scale) | ~6–23 | ~6–22 |

The reference E rate is about 0.75 Hz. The contract's arm A is defined at this rate.

## 2. Problem A: arm F cannot fail at the reference rate (derived, `power_check_2026-11-29.txt`)

The refractory factor 1/(1 + p_act S) against the confirmed tolerances (gain ln 1.25 = 0.223; phase 16/f rad):
- 0.75 Hz: ratio ≤ 0.02 everywhere. Arm F cannot fail.
- 10 and 30 Hz: gain ratio up to 0.73, phase ratio up to 0.70. Arm F cannot fail.
- 50 Hz: gain ratio 1.29 at 2 Hz (fails); phase ratio 0.55 at 50 Hz.
- 80 Hz: fails on both criteria.

Under the frozen rule, arm F must fail for F6 to pass, so at the reference rate F6 is UNKNOWN by construction, whatever the approximation's
quality. The confirmed tolerances therefore give arm F power only at isolated-population rates of about 45–50 Hz and above
(r̄ ≥ 0.2).

## 3. Problem B: arm B is undefined

The contract says arm B uses "r1, fixed as in §2", which is not a rate. Problem A means arm B must be at ≥ ~50 Hz for arm F to have power.
No receipt gives an E rate that high: the reference E rates are below 2 Hz. An isolated population at the reference 4 Hz external drive fires at
about 32 Hz (kernel smoke, `kernel_check_2026-11-29.txt`), which is below the power threshold.

## 4. Problem C: single-tone per frequency is not feasible

One 5 s run of 2000 cells takes about 29 s on CPU in the verification venv (`bench_run_2026-11-29.txt`, including JIT). A 20 s run is
about 2 min. The contract's arms need 12 frequencies, two amplitudes, and five held-out plus ten calibration seeds: several hundred runs,
on the order of 10 h of CPU, and the arms multiply that. Multi-tone within one run (12 tones at integer cycles of the 20 s window, each
demodulated at its own frequency) is the feasible form. For a linear response the per-tone estimates are separable; cross-talk from
nonlinearity is what arm D (ε and 2ε) is for. This changes the contract's estimator from single-tone to multi-tone.

## Decisions needed (not taken here)

1. Arm B rate r1 (sets whether arm F has power). Candidates: the isolated-population rate at which the refractory factor just clears
   the tolerances (about 50 Hz; needs the external rate set by a calibration sweep), or a different tolerance (this would be a new contract).
2. Estimator: multi-tone (recommended) versus single-tone (not feasible in the available time).
3. Whether arm A at 0.75 Hz is kept as a partial test of the non-refractory terms, reported as UNKNOWN for the refractory term, or dropped.

No LANSA campaign, held-out seed, or threshold change has been made.
