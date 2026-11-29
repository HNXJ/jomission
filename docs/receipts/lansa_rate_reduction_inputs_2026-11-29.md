# LANSA rate-reduction: source audits and blind derivations, 2026-11-29

Read-only. No LANSA simulation, no JaxFNE construct or simulate call, no repository edit. Five source audits (S1–S5) and two
blind derivations (D1, D2) of the closed-loop equation, reconciled (C). Reference table: `docs/receipts/lansa_rate_reduction_reference_table.py`,
output `docs/receipts/lansa_rate_reduction_reference_table_2026-11-29.txt`.

## Critical finding: the derivations used the wrong layout

D1, D2 and the reconciliation used the default layout `e2_3unit` (N_E = 8000, fixed inter-unit p = 0.01, no SST receptor).
The manuscript reference is `e2_3unit_n4000_dens_k1_kd1_sst15` (`paper/jomission_lansa/sections/methods.tex:38`). The
reconciliation's statements that the reference has N = 28500 and no SST receptor are wrong. The reference: N = 14251, local
in-degree from E 810 / 514 / 357 (S / M / D), SST→E on GABA_sst with τ = 15 ms, weight 2.667 nS.

## Run version (observed)

- Reference receipt `results/laminar_e2/sw_n4000_dens_k1_kd1_sst15_s1_T8.json`: `jaxfne_version` 0.5.9.
- Verify venv `~/.venvs/jomission_verify_r2`: JaxFNE 0.5.8. Its `emitters_adex.py`, `_construct_adex.py`, `_model_simulate.py`,
  `_signals.py` and `connectivity.py` are byte-identical to tag v0.5.8.
- The 0.5.9 `emitters_adex.py` differs from 0.5.8 in gated branches; `adex_step` text is identical.
- `rate_schedule_hz` exists in JaxFNE 0.5.9 only.

## Realizability (S1–S3, S5; confirmed by reviewers)

| channel | route | result |
|---|---|---|
| shared E+PV external rate | run path, scalar `rate_hz` (`run_e2_stack.py:67`) | static only |
| E-only / PV-only external rate, time-varying | 0.5.9 list entries with `rate_schedule_hz` | 0.5.9 only; not used by LANSA |
| per-unit external rate | no unit or layer selector in the drive; targets by cell type | not realizable on the run path |
| per-unit external rate by direct kernel call | kernel takes `ext_lambda` [n_steps, M] for any target index | realizable outside the run path; needs its own receipt |
| ipv (PV), isom (SOM) per unit, static | layout tokens (`caminos_stack.py:209-225`) | realized |
| time-varying current | kernel accepts `I_ext` [n_steps, N] (`emitters_adex.py:811-820`); builder and metadata do not | direct kernel call only; needs its own receipt |
| grouped static rates (0.5.8) | builder needs G dividing 560 and 13371 | not possible: gcd = 1 |
| recording: per-step counts (9 blocks) | `run_e2_stack.py:79-80, 107` | realized |
| recording: V per cell | `Signals.V_m`, 4.56 GB for N = 14251, 8 s | realized, memory heavy |
| recording: w, per-cell conductance, external counts | not returned by the public API | not realized |

## Discrete step (S4)

Per step: arrivals at t − 20 (2 ms); g(t) = d·g(t−1) + arrivals; external counts drawn at t − 20 added after the decay; current
Σ g(E−V); Euler adex update; spike when V_candidate ≥ VT + 5Δ; reset; w += b; refractory 50 steps. Effective τ: AMPA 1.9496 ms,
GABA 7.9499 ms, GABA_sst(15) 14.9499 ms.

## Observation (S5)

The recorded g_nS is a post-hoc proxy: spikes @ W, exponential filter exp(−dt/τ), recurrent only, summed over E cells. It is not
the simulator's conductance. RWS: 65·g_AMPA(t) − 1.65·15·g_GABA(t + 60 steps), linear because g ≥ 0. 1 kHz bins are means of 10
steps (boxcar, −3.6% at 150 Hz, 4.5-step lag).

## Derivations (D1, D2) and reconciliation (C)

- Agreed: discrete recursion; population sums; loop operator G (entries and delays); open-loop diagonality.
- D2 is the better model. D1's H was dimensionally a membrane filter (no spike gain). D1's identification rank ignored the
  external E drive, and its time-varying statement was wrong for 0.5.9.
- Both omitted the variance channel of the external rate.
- Closed-loop identity: H = (T⁻¹ + G)⁻¹ holds algebraically for the stated G.

## Review of revision 2 (algebra check and three reviewers)

| review | verdict | status in revision 3 |
|---|---|---|
| algebra check on a toy system (7 checks, negative controls fail as intended) | PASS | identities confirmed; spike-candidate convention stated |
| mathematical review | REVISE: F1 SOM identifiability conclusion wrong; F2 noise term dimensionally inconsistent; F3 R-noise not covered by identity; F4 root region and completeness; minors m1–m10 | fixed in revision 3 (§2.5–§2.7, §3, §6) |
| methods and scope review | REVISE: 7 majors (identifiability; noise units; sealed estimator above 80 Hz; replicate floors at n = 3; leakage; silent rule bypass; §9 comparison not like-for-like); 14 minors | fixed in revision 3 (§3, §7–§10, §9); minors listed in §14 |
| completeness critic | not ready to freeze: blockers B1 reset term, B2 external conductance in ḡ, B3 per-population identity, B4 per-unit channel, B5 D-2 number, B6 noise closure validity | B1, B2, B3, B4, B5, B6 fixed in revision 3 |

Authority: the owner rulings are in `docs/receipts/lansa_rate_reduction_rulings_2026-11-29.md`.
