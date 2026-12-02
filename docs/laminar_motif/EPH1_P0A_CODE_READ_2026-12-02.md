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
   (``field`` is None)". Its per-step inputs are the Poisson drive (`ext_*`, optional `rate_schedule_hz`), `silence`,
   `replace` and `edge_gain`. There is no per-step current injection (`I_ext_pA`), and there is no state-dependent
   callback. `I_ext_pA` exists only on the LIF (`simulate_lif_edge`) and HH paths.
5. `jaxfne/fields/` (proxy, kernel_lfp, solvers, probes) is readout only. Every output carries
   `physical_amplitude_calibrated: False` (`fields/proxy.py:330, 686, 1364`). The package docstring lists the solver
   acceptance contract (linear superposition, jit, metadata) and has no coupling back to membrane state.
6. A grep for `ephap` over jomission `scripts/`, `jomission/` and the engine finds nothing (and the 2026-12-02 todo
   grep agrees).

## Consequence

A closed-loop term N_alpha = N' + alpha E(K_eph) needs the field computed inside the integration step and returned to
each cell's membrane equation. That is an engine feature: a new JaxFNE version, and so a new execution authority for
the lineage. A jomission-side AdEx integrator would duplicate the engine, contrary to AGENTS.md ("JaxFNE must equal
the execution authority"). An open-loop variant (inject a precomputed field) is not available on the AdEx path either,
and it would not be ephaptic feedback.

## Options (owner decision)

1. Recommended: add an opt-in ephaptic coupling to the JaxFNE AdEx kernel. Design: per-step source term from the
   same conductance-current proxy, a declared geometry/conductivity map Q to Phi (RESEARCH_SCOPE R5), and a membrane
   term K_eph * dPhi/ds per cell class. Off (alpha = 0) must reproduce 351f6048 bit for bit. Then bump the engine pin
   for EPH-1 only, with a T8B-style bitwise determinism check at alpha = 0 against the t8b_ref runs.
2. Open-loop surrogate: drive cells with a field recorded from t8b_ref. Not ephaptic feedback; it tests sensitivity
   only. Not recommended as the H06 test.

K_phys calibration from cited sources (procedure step 2) does not depend on this choice.
