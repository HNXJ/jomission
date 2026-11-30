# F6 protocol amendment v1.1 (prospective; recorded before any new F6 run)

Date: 2026-11-29. Amends `SCI-LANSA-F6_contract_DRAFT.md` (v1.0, commit 0770a1e). The confirmed tolerances (Q_min = 4, gain
ln 1.25, 90% of frequencies) and the acceptance rules of v1.0 §6 are unchanged. This amendment is a prospective protocol change, not an
F6 result. Owner ruling (pasted 2026-11-29): approve A and B and multi-tone conditionally, with execution conditions 1–5 and the stop rule.

## A. Reference operating point (retained)

Arm A is at the reference E rate, 0.75 Hz (all-unit mean; seeds 2 and 3 of the T8 reference, `docs/receipts/lansa_rate_reduction_f6/
ref_rate_2026-11-29.json`). Arm A reports the non-refractory terms only. Its refractory component is UNKNOWN, whatever its numerical fit
(`power_check_2026-11-29.txt`: the negative control cannot fail at 0.75 Hz).

## B. High-rate control (new arm; operating point selected before observing F6 outcomes)

Arm B is an isolated E population at a higher external rate, with the same cell model, drive, and refractory period.

Selection (frozen here):
1. Sweep the external rate r0 (Hz) on calibration seeds only (seeds 101–103, N = 500, 10 s), targeting a mean rate of 45–55 Hz. The
   sweep uses measured rates only; no F6 response is used.
2. Predicted control power, computed from the measured p̄ and the calibrated OP, not from approximation error: for each sweep candidate
   compute the refractory contrast C(f) = max(|ln|H_with/H_without||/ln(1.25), |arg(H_with/H_without)|/(4·4/f)) over the 12 test frequencies,
   where H_with includes the refractory factor and H_without omits it, both evaluated at the measured p̄ with κ_act from the DC step.
3. Admissible: C_max ≥ 1.2 (candidate margin over the frozen tolerances). Among admissible candidates within the rate window, choose the one
   whose measured p̄ is closest to 50 Hz. If none is admissible, B has no operating point and the arm is UNKNOWN (stop rule, §F).
4. Score B only if, at the chosen point on the calibration seeds, C_max exceeds 1 (the measured refractory contrast exceeds the frozen
   tolerance). Do not assume 50 Hz is sufficient; the contrast is evaluated at the calibrated point.

## C. Multi-tone estimation (conditional on controls)

Single-tone per frequency is not feasible (about 2 min per 22 s run; several hundred runs). The estimator is multi-tone: 12 tones at
integer cycles of a 20 s analysis window, one run per arm and amplitude:
- Tone frequencies: the 12 log-spaced frequencies in 2–200 Hz, each snapped to the 0.05 Hz grid (so each is an integer number of cycles in
  20 s). The snapped frequencies are fixed by this rule before the run.
- Rate modulation r(t) = r0 + Σ_k ε sin(2π f_k t), ε = 2% of r0 per tone (candidate). Total run 22 s: 2 s discard plus 20 s analysis.
- Demodulation at each tone frequency f_k over the 20 s window; the input complex amplitude A_r(f_k) is computed from the same DFT of r(t).
- Model equivalence is not assumed. Before the multi-tone results are used, the following controls must pass on calibration seeds.

Controls (execution conditions 2, 3):
1. Single-tone oracle: at arm B's calibrated OP, single-tone runs at three frequencies (5, 50, 150 Hz) with the same per-tone ε, N, and
   duration. Compare complex H (gain and phase) with the multi-tone H at the same frequencies. Pass: |H_mt − H_st| ≤ max(floor, 2σ) in
   complex form, where the floor is the complex SD of the null arm (§C.4).
2. No-modulation control: the multi-tone run with ε = 0 has A_p(f_k) within the floor at every tone bin.
3. Off-frequency leakage: A_p at f_k ± 0.025 Hz (half bin) is within the floor, so energy does not leak between bins.
4. Floor: complex SD across calibration null seeds of A_p(f_k) (the null arm of §D), so the floor is measured, not assumed.
5. Intermodulation and linearity (arm D): compare A_p(f_k) at amplitude 2ε with 2·A_p(f_k) at ε. Linear response requires agreement within
   the floor. Intermodulation products scale as ε² and show as a violation. Off-grid IM products at f_i ± f_j fall on grid bins and are
   caught by the same test.

## D. Calibration and held-out seeds (fixed here)

- Calibration seeds: 101–110 (κ_act by DC step, null floor, controls §C).
- Held-out seeds: 201–205 (scored arms only).
- Per operating point (A, B): null (ε = 0), DC current step (+δI = 5 pA, common seed), and κ_act from the DC step (contract §5).

## E. Arms as scored

| arm | OP | refractory | prediction | verdict role |
|---|---|---|---|---|
| A | 0.75 Hz | 50 steps | H_full | non-refractory terms only; refractory UNKNOWN |
| B | selected in §B | 50 steps | H_full | scored only if §B.4 holds |
| C | A and B | 50 steps | — | null floor |
| D | A and B | 50 steps | H_full | linearity and cross-talk (§C.5) |
| E | A and B | 0 steps (control) | H_full without refractory factor | positive control: must pass |
| F | A and B | 50 steps | H_full without refractory factor | negative control: must fail where §B.4 says it should |

Measured quantities used by H_full: p̄, V̄_act (active steps: not refractory, i.e. no spike in the previous 50 steps, excluding the spike
step itself), F_P, κ_act (DC step), ḡ = 2.8·r0 nS (external only; 2.5·0.056·r0/(1 − d_A)). w̄ is recorded as a diagnostic only.

## F. Stop rule (owner, verbatim in substance)

If B cannot reach an admissible operating point with adequate negative-control power, or multi-tone fails controls §C.1–§C.5, stop the
affected scoring and report UNKNOWN. Do not adjust tolerances, do not select favourable frequencies, and do not change the
operating-point rule after seeing outcomes.

## G. Budget and limitations

Runs: calibration sweep 6 (N = 500, 10 s); oracle and multi-tone controls about 8 at N = 2000 (22 s); calibration 40 (A and B, null and DC);
held-out 35 (7 per seed). About 3 h of CPU on the verification venv, in one background job with one JSON record per run.
Limitations: a single population without recurrence (H is tested in isolation, not in the network); the operating point is the
isolated population's, not the network's; w-channel refractory terms are not tested separately; lags beyond 50 steps are not covered.

No LANSA campaign, manuscript change, release, or publication is authorized by this amendment.
