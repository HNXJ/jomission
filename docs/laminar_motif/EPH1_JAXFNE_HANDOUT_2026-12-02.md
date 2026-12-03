# Handout: `source_feedback` in the JaxFNE AdEx kernel (for the Gemini jaxfne lane, 2026-12-02)

Owner: Hamm ruled on 2026-12-02, in chat in the jomission session, that the Gemini lane implements this ("gemini is
doing it"). Requester: jomission lineage SCI-LANSA-EPH-1 (ephaptic coupling; H06). Authority for the interface:
`docs/laminar_motif/EPH1_SPEC_DRAFT_2026-12-02.md` section 2 in HNXJ/jomission at a08057a or later (branch dev).
Section 2 binds; this page restates it against the current kernel. If anything here conflicts with section 2,
STOP and ask Hamm.

## Where it goes (OBSERVED at jaxfne origin/dev 7f0d52a4, version 0.5.10)

- `jaxfne/emitters_adex.py:832` `simulate_adex`; step order in its docstring (:890-:912). The current is formed at
  step 4: `I = sum_r g[:, r] * (E_r - V) + I_ext[t]`. There are three scan bodies (outputs at :1631, :1741, :1848;
  scan at :1873), one per edge-delivery/step-order path, plus the HDP variant (`I_ext_pA` at :2166, scan at :2365).
  Every path that EPH-1 uses must carry the feature. The unsupported paths refuse `source_feedback` with a message.
- `emitters_adex.py` has not changed since the jomission pin 351f6048 (`git diff --stat 351f6048 origin/dev`
  lists only `_construct_adex.py`, 29 lines). An off arm built on the dev tip should therefore reproduce the
  jomission reference bitwise. The smoke below checks this; it is not assumed.
- The model-level `Simulation` passes `source_feedback` through (`_model_simulate.py`, `_construct_adex.py`
  `adex_kernel_args`).
- Pulses need no work: `rate_schedule_hz` (1-D `[n_steps]` or 2-D `[n_steps, M]`) is already in
  `_construct_adex.py` (:386, :460, :1135-:1190).

## Interface

`simulate_adex(..., source_feedback={"R": R, "C": C, "lag_steps": 1, "q_replay": q})`

| name | shape | units | meaning |
|---|---|---|---|
| R | [M, N, n_r] | dimensionless | source map: channel m's current from cell j's receptor r current |
| C | [N, M] | pA per pA | feedback gain; traced, so an alpha grid does not recompile |
| lag_steps | int >= 1 | steps | causal lag; 0 refused |
| q_replay | [n_steps, M] | pA | replaces the computed q (open loop) |

Let I_jr(t) = g[j, r](t) (E_r - V_j(t)), the per-receptor synaptic current of step 4, in pA. Then:

- q(t) = sum_r R[:, :, r] @ I_r(t), shape [M].
- D[j, r] = sum_m C[j, m] R[m, j, r]. D is static; precompute it once, O(N n_r) per step.
- I_fb,j(t + lag) = sum_m C[j, m] q_m(t) - sum_r D[j, r] I_jr(t). The second term removes the cell's own
  contribution, using the same I(t) that formed q(t).
- I_fb is added to the step-4 current beside I_ext. I_fb = 0 for the first lag_steps steps.
- The scan carry needs a ring of length lag_steps holding q, and holding I_fb's self term (or I_jr). At lag 1 that is
  one [M] vector plus one [N] vector.

## Modes (the only accepted combinations; refuse the rest with a message)

| mode | inputs | behaviour |
|---|---|---|
| absent | no `source_feedback` | the existing code path, unchanged, bitwise |
| record only | R, C None | q computed and returned; no feedback term; every other output bitwise equal to absent |
| closed loop | R, C | as above |
| replay | C, q_replay, R absent | q_replay[t] replaces q(t) in the feedback; the D self term is off |

Refused: q_replay with R; q_replay without C; C without R or q_replay; lag_steps < 1; shape mismatches.
A traced C of zeros counts as closed loop at alpha = 0: it needs only numeric equality, since x + (-0.0) can flip
the sign bit of a -0.0 state.

## Output

Add one Signals field, `q`, of shape [n_steps, M] (pA). Do not record I_fb per cell. In replay mode the recorded q is
the replayed trace.

## Tests (each fails on the old code first)

1. Absent: bitwise (bit patterns, not allclose) equal to the current engine on an existing AdEx fixture, on every
   path. Guard 0 x inf, NaN and -0.0 explicitly.
2. Record only: bitwise equal to absent in every array except the new q. q matches a NumPy recomputation from
   recorded g and V.
3. Analytic source-receiver fixture: one source cell and one receiver cell, with hand-written R and C. Check the
   sign, units and magnitude of I_fb against a hand calculation. A lone cell receives zero feedback (D cancels it
   exactly).
4. Causality: I_fb = 0 for t < lag_steps. lag 0 is refused.
5. Replay: with q_replay equal to the q of a record-only run and C given, I_fb equals C q_replay with no D term.
   Each refused combination raises an error.
6. Convergence: the zero-lag closed-loop limit, with two cells kept subthreshold. Run at dt 0.1, 0.05 and
   0.025 ms. Measure max |V - V_ref| over the run. The ratio per halving should be about 2 (first order).
7. Traced C: changing C's values without changing its shape does not recompile (count compilations).
8. No regression: the broad gate of the jaxfne lane passes.

## Hand-back to jomission

The feature commit SHA on a pushed branch (or the merged dev SHA), and the test receipts. jomission then:

1. runs a seed-1 off-arm bitwise smoke against its t8b_ref npz on that SHA (whether it passes is not known yet);
2. freezes that SHA in the EPH-1 environment.

No EPH-1 sweep runs before the spec is sealed. The jaxfne lane does not run jomission simulations.

## Out of scope

The geometry (R, C, e), alpha values, the field readout E_axis = e @ q, and every EPH-1 analysis belong to jomission.
Make no change to jaxfne behaviour when `source_feedback` is absent. The release, version bump and PyPI publish
follow the jaxfne lane's own rules.
