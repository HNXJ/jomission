# Stack rows transferred from jaxfne (2026-12-01)

Additive record. Owner ruling 2026-12-01 in the jaxfne session (jaxfne `artifacts/open_stack.md`, row O-0511):
transfer the 24 Crazy Sailor and Plasticity Boat todo rows and the open rows O-1 to O-9 from jaxfne to
jomission, "preserve IDs, dependencies and evidence", and "confirm destination ownership before removing
transferred rows from jaxfne". Until this record is accepted on the jomission side, the rows also stay in
jaxfne's stacks; after acceptance jaxfne deletes them and keeps a pointer to this file.

Source: jaxfne `dev` at 28e7f152, `artifacts/todo_stack.md` and `artifacts/open_stack.md`. Each row below is
copied byte for byte with its source line number; paths inside a row are jaxfne paths unless the row says
jomission. Row EX-29 (AAAI-27 author kit) is not transferred: it stays in jaxfne with T-72.

Already tracked here before this record: O-6, O-8 and O-9 in `HANDOFF.md` (open decisions table), and
`PB-DEV100-V2-VALIDATION` in `manifests/todo.json`. This record adds the jaxfne wording and the rows that
file does not hold; it changes no decision, criteria version or sealed artifact.

## Section notes in the source (context for the rows)

- `todo_stack.md:200` Crazy Sailor M2 (merged to dev 2026-11-20; contract §12)
  Scope and decisions: `programme/design/plans/crazy_sailor/m0_contract.md` §12.9. Ordered by effort.
- `todo_stack.md:212` Crazy Sailor exploration (contract §13; exploratory, not confirmatory)
  Goal and checklist: `programme/design/plans/crazy_sailor/m0_contract.md` §13.1, §13.5. Lanes run in parallel, at most three.
  Done (results in contract §13.8 registry): Lane A (F2, F2b, F4 vs F1, not F0), Lane B (F3, F5), Lane C (F0 zero-encoder, F1, F6); each re-derived from its JSON.

## Todo rows (24)

Source `todo_stack.md:204`:

- CS-3 [A] Generic `controller.init/step` adapter (§12.3.1). Closes when: a test drives the M2 controller through the generic interface and reproduces the rollout trajectory on the fixture.

Source `todo_stack.md:205`:

- CS-4 [A] 60 s closed-loop episode (3000 control intervals) with spikes, motor commands, positions and distance recorded. Closes when: one reproducible run records SHA, config and seed, with 3000 intervals.

Source `todo_stack.md:206`:

- CS-5 [A] Dashboard page "The Crazy Sailor" from the CS-4 run. Closes when: it renders from that run's data with provenance. Publishing needs Hamm's authorization.

Source `todo_stack.md:207`:

- CS-6 [A] GIFs of the CS-4 trajectory. Closes when: the GIFs render from that run. Blocked by: CS-4.

Source `todo_stack.md:208`:

- CS-7 [A] Spike-level feedback validation. Measured by contract §13.1 L2–L3. Closes when: a declared regime shows a reproducible nonzero change in motor counts with distance, or the null is recorded.

Source `todo_stack.md:209`:

- CS-8 [A] Goal-directed navigation. Measured by §13.1 L3 on the held-out set, which waits on EX-12. Closes when: the decoded force points toward `p*` over the declared episode set, against the F0 and F5 controls.

Source `todo_stack.md:210`:

- CS-9 [H] Empirical calibration of `b_i`, `g_i`, `d0`, the E/I weights, and fixed vs learned weights (§12.6). Hamm supplies the values with sources; the agent does not choose them. Closes when: the values are recorded in the contract and the M2 tests are re-frozen.

Source `todo_stack.md:218`:

- EX-15 [A] Seeds are not replicates: the M2 fixture has no stochastic input, so every seed gives one trajectory. Add seeded start jitter (§13.7). Closes when: EX-12 passes and the held-out set is generated. Blocks: every CI in §13.

Source `todo_stack.md:219`:

- EX-20 [H] Primary metric: the §13.4 tail mean is K-dependent for F1 (K = 600: 526; K = 3000: 4114) because F1 runs away at constant speed after the transient (R-10). Propose a metric that does not depend on K (for example time to radius r1, distance at a fixed time for each K, or drift rate), then freeze it. Closes when: Hamm's metric is frozen in contract §13.4 (O-4). Blocks: EX-12.

Source `todo_stack.md:220`:

- EX-21 [H] Stage-1 working title and provisional abstract ("Fixation Boat", 2026-11-19) are not frozen. Mismatches with the implemented model: "biophysically detailed" (the circuit is 10 LIF neurons, contract §12.3.4, `paradigm.py` emitter "lif"); reward "when the boat enters a predefined fixation region" (implemented reward is dense −Δe, §13.3 F3; no fixation region exists); "fixation" is not a contract term (the goal is drive to p*, §13.1); "HDP-dependent STDP" (F3 uses the HDP eligibility rule, `jaxfne/hdp_rule.py`; "STDP" not checked). Closes when: Hamm picks wording that matches the implemented model, or approves a new goal and scope, recorded in `goal_stack.md` or the manuscript plan. Blocks: manuscript Stage 2.

Source `todo_stack.md:221`:

- EX-22 [A] Revise §13.7 for the critic round (Agent C, VERDICT REVISE, 9 findings; critique file blocked by a hook, text in the handback). Fix: (1) pin the window: pre-step `errors[480:600]` gives F1 = 526.32, post-step positions 481..600 give 527.86, same trajectory; (2) gate each contrast Δ_j, not per-strategy D_j; exempt F0; add an L2 weight-change gate before any CI; (3) name the baseline per contrast (F1 for H-on-F1, F3 at η = 0, F5 for the shuffle); (4) F1 falsifier names its metric (tail D_j ≤ R: 0 of 3 so far; transient min_k ≥ 1 < R: 2 of 3, R-11); (5) F4 ≡ F2 by construction, report as duplicate, and fix its description (scales input amplitude); F2b missing from §13.3 and §13.6; (6) shuffle permutation seed per start; (7) mark R-03/R-04/R-06 CIs "no CI" (n_eff = 1); (8) pin the dev-start draw call (`default_rng(2025).uniform(0, 2π, 20)`, used in R-12). Closes when: §13.7a records each finding resolved or rejected with a reason, and a fresh reviewer (not the writer) re-reads it.

Source `todo_stack.md:222`:

- EX-24 [A] Directional positive control on the 10-neuron fixture with the Option A encoder (owner, 2026-11-19): a known-correct controller must bring the boat to p* from all 20 dev starts. Replaces EX-9 for the critical path. Closes when: a JSON with per-start final distance and fixation occupancy, re-derived from source. Blocked by: none.

Source `todo_stack.md:223`:

- EX-25 [A] Build the 100-neuron LIF circuit spec (E/I 80/20, fixed-seed sparse recurrence, four motor groups, Option A encoder) and run zero-drive and stationary controls. Closes when: a spec file and control JSON exist, and the controls match the expected values. Waits on Hamm's O-8 and O-9 (`open_stack.md`).
  Progress 2026-11-19: spec `code/dev100_model.py`; R1, R3, R5 PASS; R2, R4 FAIL (O-8); P1 PASS 20/20, N1 0/20, T05 20/20 (`dev100_gate_record.md`). Files moved to jomission branch `_temp_plasticity_boat` (pushed at 280ebd0; the 13 files are under `_temp_plasticity_boat/artifacts/programme/`); the next step is the jomission todo `PB-DEV100-V2-VALIDATION` (BLOCKED on O-8 and the JaxFNE pin). Open: O-8 (criteria v2 or drop), O-9 (decoder sum vs mean). Not closed: the controls do not match the frozen expected values.

Source `todo_stack.md:225`:

- EX-26 [H] Freeze the eight-strategy list and the metric (jomission `_temp_plasticity_boat/artifacts/programme/design/plans/plasticity_boat/protocol_v0.md` §3 to §5; resolves EX-20). Blocks: all confirmatory runs. Owner decision: confirm S1 to S8, or name changes. Closes when: `protocol_v0.md` §3 to §5 are marked frozen (O-6).

Source `todo_stack.md:226`:

- EX-28 [A] Move every figure-source JSON from `_temp/` to a tracked path before citation. Closes when: `git ls-files` lists each source and each figure's legend cites it.

Source `todo_stack.md:228`:

- EX-31 [A] Plasticity Boat checks that run in jomission `_temp_plasticity_boat`, carried here so they are not lost: the 33-file tier-0 suite under `suite_lock` (not run; the sandbox denies the shared `suite.lock`), and the `release_artifacts` gate (not examined; dist absent). Closes when: each run's summary line is read and recorded in jomission `HANDOFF.md`, or the handoff marks it not run with the reason. Blocked by: none.

Source `todo_stack.md:229`:

- EX-17 [A] F6 rerun storing d[600] and the κ = 0 equivalence. Closes when: F6 mean is recomputed under the pinned window (errors[480:600]).

Source `todo_stack.md:230`:

- EX-19 [A] Decoder sweep over e in [0, 5] to check the "+x at every distance" claim (critic finding 7). Closes when: the crossover e is reported from the tonic and baseline values.

Source `todo_stack.md:231`:

- EX-9 [A] Labelled directional-encoder scenario S3-dir (separate from the fixture; gain on the +x/−x channel by sign of p_x). K=200, starts ±5. Closes when: a JSON with per-start final distance and a corrective-direction count. Blocked by: none; explicitly not the M2 fixture.

Source `todo_stack.md:232`:

- EX-10 [A] Labelled symmetric-gain scenario S1-sym (g[1] = 24). Prediction: zero net force, boat stays. Closes when: a 40-interval probe confirms or refutes it.

Source `todo_stack.md:233`:

- EX-11 [H] Hamm decision on the fixture defect (contract §13.7): keep the fixture, or approve a labelled separate scenario. Closes when: Hamm's choice is recorded in contract §13.7 (O-3). Blocks: confirmatory runs, §13 conclusions, integration.

Source `todo_stack.md:234`:

- EX-12 [H] Hamm approval of §13.7 gates (after EX-8) before any held-out run. Closes when: Hamm's approval is recorded in contract §13.7a. Blocks: the held-out confirmatory set (N = 40).

Source `todo_stack.md:235`:

- EX-13 [A] Lane A F0 vs F1 K=600 discrepancy (527.86 vs 526.32): find the cause or record it unresolved with the two paths. Closes when: a 40-interval run of both code paths is compared bit-wise and the K=600 cause is named or marked unknown.

Source `todo_stack.md:236`:

- EX-14 [A] Scale the best one or two strategies to S2. Closes when: n ≥ 20 start-level results per cell. Blocked by: EX-11, EX-12.

## Open rows (7)

Source `open_stack.md:18`:

- O-1 Stage-1 title and provisional abstract ("Fixation Boat") not frozen: mismatches implemented 10-neuron LIF model and dense −Δe reward | Hamm | since 2026-11-19 | closes when Hamm picks wording (EX-21)

Source `open_stack.md:19`:

- O-2 §13.7 critic round (Agent C): VERDICT REVISE, 9 findings; open: F2b and F4 rows of §13.3, the dev-start draw call, the decoder sweep (EX-19) | agent; gates Hamm | since 2026-11-19 | closes when §13.7a resolves each finding and fresh reviewer re-reads (EX-22)

Source `open_stack.md:20`:

- O-3 Fixture defect: −x motor has no distance drive, so F1 pushes +x at every distance | Hamm | since 2026-11-19 | closes when Hamm keeps fixture or approves labelled separate scenario (EX-11)

Source `open_stack.md:21`:

- O-4 Primary metric is K-dependent for F1 (tail 526 at K=600, 4114 at K=3000) | Hamm | since 2026-11-19 | closes when a K-independent metric is frozen (EX-20)

Source `open_stack.md:22`:

- O-6 Plasticity Boat: eight-strategy list and primary metric not frozen | Hamm | since 2026-11-19 | closes when jomission `protocol_v0.md` §3–§5 are frozen (EX-26)

Source `open_stack.md:23`:

- O-8 Plasticity Boat dev-100: R4 fails at all 7 criteria-v2 g_s tested; R2 passes only at g_s ≤ 4.5 (jomission `O8_decision_packet.md`) | Hamm | since 2026-11-19 | closes when Hamm decides criteria v3 / stop / drop (EX-25)

Source `open_stack.md:24`:

- O-9 Plasticity Boat dev-100: decoder group count is sum vs mean over each 5-neuron motor group | Hamm | since 2026-11-19 | closes when Hamm confirms sum or mean (EX-25)

## Dependencies between the rows (as stated in them)

- EX-20 (metric, O-4) blocks EX-12; EX-11 (fixture, O-3) and EX-12 block EX-14 and every confirmatory run;
  EX-12 and EX-15 gate the held-out set, which CS-8 waits on; EX-26 (O-6) resolves EX-20 and blocks all
  confirmatory runs; EX-25 waits on O-8 and O-9; CS-6 waits on CS-4; EX-21 (O-1) blocks manuscript stage 2;
  EX-22 is O-2.
- Evidence the rows point at: jaxfne `artifacts/programme/design/plans/crazy_sailor/m0_contract.md` (§12, §13),
  jomission `O8_decision_packet.md`, `protocol_v0.md`, `dev100_gate_record.md` and this branch's `HANDOFF.md`.
