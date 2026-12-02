# SCI-LANSA-EPH-1 P0a: code read (2026-12-02)

Question: where can a field-to-neuron (ephaptic) term with gain K_eph enter the frozen T8 reference?
Engine: JaxFNE 351f6048 (`JAXFNE_SITE=/home/hamm/.cache/claude-tmp/jaxfne_site_351f6048`), read-only.

## Findings (OBSERVED from source)

1. The T8 network is the AdEx conductance family: `jomission/laminar/caminos_stack.py:304`
   `.emitter(family="adex", ...)`, built by `construct_adex_model` (`caminos_stack.py:353-360`).
2. One call integrates the whole run: `scripts/run_e2_stack.py:72` `sig = model.simulate(sim)`.
3. The LFP proxy is computed offline after the run, from the spikes: `run_e2_stack.py:82-96` (synaptic conductance
   traces onto E cells, |g (V_ref - E_rev)| at a fixed V_ref -65 mV, summed per module). Nothing feeds back.
4. The engine's AdEx path builds no field. `jaxfne/_model_simulate.py` `_simulate_adex` docstring: "No field is built
   (``field`` is None)". Model-level per-step inputs are the Poisson drive (`ext_*`, optional `rate_schedule_hz`),
   `silence`, `replace` and `edge_gain`; current enters only as the constant per-cell `triple_drive_pA`
   (`_construct_adex.py:1094, 1114`, used by jomission via `triple_drive`). The kernel itself,
   `emitters_adex.simulate_adex`, accepts `I_ext_pA` as [N] or [n_steps, N] and adds `I_ext[t]` each step
   (`emitters_adex.py:851, 905`). No state-dependent callback exists at either level; the plain kernel returns no
   resumable state (`return_state` exists only on `simulate_adex_hdp_registered`, `emitters_adex.py:1933`).
   Correction after independent review: the first draft said the AdEx path had no per-step current.
5. `jaxfne/fields/` (proxy, kernel_lfp, solvers, probes) is readout only. Every output carries
   `physical_amplitude_calibrated: False` (`fields/proxy.py:330, 686, 1364`). The package docstring lists the solver
   acceptance contract (linear superposition, jit, metadata) and has no coupling back to membrane state.
6. A grep for `ephap` over jomission `scripts/`, `jomission/` and the engine finds nothing (and the 2026-12-02 todo
   grep agrees).

## Consequence

A closed-loop term N_alpha = N' + alpha E(K_eph) needs the field computed inside the integration step and returned to
each cell's membrane equation. That is an engine feature: a new JaxFNE version, and so a new execution authority for
the lineage. A jomission-side AdEx integrator would duplicate the engine, contrary to AGENTS.md ("JaxFNE must equal
the execution authority"). An open-loop variant is feasible on 351f6048 by calling the kernel directly with a
precomputed [n_steps, N] `I_ext_pA`; it is not ephaptic feedback. Chunked quasi-closed-loop (field from chunk k drives
chunk k+1) would need a resumable kernel state, which the plain AdEx kernel does not return (UNKNOWN whether the
hdp_registered variant reproduces T8; not checked).

## Options (owner decision)

1. Recommended: add an opt-in ephaptic coupling to the JaxFNE AdEx kernel. Design: per-step source term from the
   same conductance-current proxy, a declared geometry/conductivity map Q to Phi (RESEARCH_SCOPE R5), and a membrane
   term K_eph * dPhi/ds per cell class. Off (alpha = 0) must reproduce 351f6048 bit for bit. Then bump the engine pin
   for EPH-1 only, with a T8B-style bitwise determinism check at alpha = 0 against the t8b_ref runs.
2. Open-loop surrogate on 351f6048 (no engine change): drive cells through the kernel's `I_ext_pA` with the field
   recorded from t8b_ref. Not ephaptic feedback; it tests sensitivity to a field of that shape and size only. Useful
   as the positive control (the term acts) before option 1; not recommended as the H06 test.

K_phys calibration from cited sources (procedure step 2) does not depend on this choice.

## Owner decision (Hamm, chat, 2026-12-02)

"agree with your recommendation": option 1, an opt-in ephaptic coupling in the JaxFNE AdEx kernel.

Context found after the decision (jaxfne origin/dev a2d6985d, OBSERVED): JaxFNE already has `ephaptic_field`
(`jaxfne/hdp_rules_ephaptic.py`, T-94, owner spec 2026-11-17, placement "membrane via `drive_bias`"), a
neighbour-voltage coupling Phi_i = alpha sum_j M_ij (v_j - v_rest) on the Izhikevich and LIF routes. Its docstring
says it is "not derived from the source-field chain", and task-ephaptic (T-98) renames it a lateral voltage coupling.
The AdEx routes refuse it. The EPH-1 operator (source current -> volume-conductor field -> membrane polarization) is
therefore a separate operator; the engine work goes to the jaxfne owner session against the EPH-1 physics spec.
The jaxfne session takes it only on Hamm's word in that session (public API; jaxfne dev is handed to another lane).

## Engine drift check (2026-12-02, OBSERVED)

351f6048 is 521 commits behind jaxfne dev a2d6985d (0.5.10), including `_model_simulate.py` and the per-area layer
name resolution (33223424). t8b_ref s1 rerun on a2d6985d (side-install from `git archive`, feature absent, scratch
clone, tag `eph0_deva2d_ref_n4000_s1_T8`) vs the 351f6048 npz, `scripts/t8a_compare.py --npz`: `npz_bitwise_equal`
true, no differing array, r deltas 0. Known positive: vmac vs vlix differed in 21 arrays. The t8b runs stay the
off-arm base; the feature SHA must reproduce them bitwise with the feature absent and with C = 0.
