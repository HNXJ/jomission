# EPH-1 physics and protocol: DRAFT, not sealed (2026-12-02)

Lineage SCI-LANSA-EPH-1, parent SCI-LANSA-T8B (reference = t8b_ref layout, seeds 1-3). Hypothesis H06: ephaptic
coupling enhances or stabilizes the motif. Owner decision 2026-12-02: opt-in coupling in the JaxFNE AdEx kernel
(`EPH1_P0A_CODE_READ_2026-12-02.md`). Order per RESEARCH_SCOPE R5: Q -> Phi under declared geometry, conductivity,
reference and boundaries, then feedback. Every symbol in a box below needs a cited value before sealing; none may be
chosen by a LANSA score.

## 1. Chain (one step, lag 1)

1. Source. For each E cell i and receptor r, the signed synaptic current at the actual membrane potential:
   I_ir(t) = g_ir(t) (E_r - V_i(t)) (pA; positive = inward, depolarizing). Placed as a current dipole along the
   cortical axis z (positive toward pia): a sink of I_ir at the synaptic plane z_soma + [d_r] (signed; one or more
   planes per receptor, e.g. basal and apical) and the return source at the soma plane. Far from the planes this is
   the dipole p_i = sum_r d_r I_ir. ASSUMED (standard reduction): only E (pyramidal) cells form sources; PV and SOM
   contribute none (closed-field geometry).
2. Field. Homogeneous, isotropic, infinite volume conductor of conductivity [sigma] (S/m); no boundaries; reference
   at infinity. Module m's somata fill a slab of radius [R_m] and thickness [h_m] around [z_m]; each source or sink
   plane is a uniform disc of current density s = I / (pi R^2), s > 0 for a source (current leaving into the
   extracellular space), s < 0 for a sink. On the axis, with Delta = z_obs - z_disc, a disc gives
   Phi = (s / 2 sigma)(sqrt(R^2 + Delta^2) - |Delta|) and E_z = (s / 2 sigma)(sgn Delta - Delta / sqrt(R^2 + Delta^2)),
   discontinuous by s / sigma across the disc. The field at a cell is the sum over all planes of all modules,
   averaged over the cell's depth within its slab; a cell's own contribution is excluded by the engine (section 2;
   ASSUMED: the depth average is a modelling choice). The dipole
   form below is the far-field limit (|Delta| much larger than d_r) and holds only between modules.
3. Membrane. Cell j at module depth z_j receives an equivalent current
   I_eph,j(t + dt) = alpha * gL_j * [K_c(j)] * E_axis(z_j, t),
   where E_axis is the field component pointing from the apical dendrite to the soma (= -E_z for upright pyramids)
   and [K_c] is the somatic polarization per unit uniform field (mV per V/m) of class c in {E, PV, SOM}. In a
   passive membrane at rest this shifts V by alpha K_c E_axis; with total conductance G_tot the shift is
   alpha K_c E_axis gL / G_tot, as for any injected current (the measured K already includes the cell's state in the
   slice). alpha = 1 is the physical coupling; alpha = 0 is off.

Far-field limit (checked by the independent review 2026-12-02; valid only for |Delta| much larger than d_r, i.e.
between modules, not inside a slab, where d_r of about 80 um is comparable to R_m of 124-198 um). A z-dipole p at the origin: Phi = p z / (4 pi sigma r^3). A disc of
surface density P / (pi R^2) at Delta below the observer:
Phi(Delta) = P / (2 sigma pi R^2) (sgn Delta - Delta / sqrt(R^2 + Delta^2)). For Delta != 0, using
d/dDelta [Delta / sqrt(R^2 + Delta^2)] = R^2 / (R^2 + Delta^2)^{3/2}:
E_z = -dPhi/dDelta = P / (2 pi sigma (R^2 + Delta^2)^{3/2}), parallel to p on the axis (consistent with a single
dipole's axial field 2p / (4 pi sigma r^3) as R -> 0). Its finite Delta -> 0 value P / (2 pi sigma R^3) is not the
field felt by cells inside the module: there the source and sink planes act separately, the field between them
opposes p, and its sign depends on a cell's depth relative to the planes. Units: P in A m, sigma in S/m, R in m
gives V/m.

## 2. Engine primitive requested from JaxFNE (general; physics stays in jomission)

`simulate_adex(..., source_feedback={"R": [M, N, n_r], "C": [N, M], "lag_steps": 1})`:
q_t = sum_r R[:, :, r] @ I_r(t) (M sources), I_fb(t + lag) = C @ q_t (pA per cell), added to the step current
beside I_ext. jomission builds R from (s_r, d_r, module membership) and C from (sigma, R, z_m, K_c, gL, alpha).
Requirements: absent `source_feedback` takes the unchanged code path; C = 0 equals the absent case bit for bit;
the receptor currents use the same V and g as the step's own current; Model-level `Simulation` passes it through;
an analytic test (one cell pair, known C) and a refusal for shape errors.

Interface clarifications (answers to the JaxFNE session's questions, 2026-12-02; agent picks, reversible until the
feature lands):
- Self-interaction: the engine subtracts each cell's own term, I_fb,j -= sum_r (sum_m C[j, m] R[m, j, r]) I_jr
  (O(N M n_r) per step), because R and C are module-level (rank M) and jomission cannot zero a per-cell diagonal
  through them; the ruled acceptance list (section 6) requires feedback without self-interaction. The analytic
  fixture checks it (a lone cell receives zero feedback). C = 0 must stay bitwise equal to absent, compared as bit
  patterns; the engine must guard the 0 * inf / NaN and -0.0 cases (signed zero added to I_ext) rather than rely on
  finite inputs. The subtraction removes the cell's module share of q, a model choice for the self term, not the
  disc field at the cell's own position. "Causal" means lag_steps >= 1 only.
- Convergence in dt: the physical coupling is instantaneous, so the limit is the zero-lag closed loop and lag_steps
  stays in steps. Fixture: two-cell analytic case, subthreshold throughout (spike and reset break the order), at dt 0.1, 0.05, 0.025 ms; norm max |V(t) - V_ref(t)| over the run;
  expected first-order error (ratio about 2 per halving).
- Generation, recording, feedback: "R without C" is a required mode (q computed and returned, no feedback). The only
  recorded quantity is q[n_steps, M] (a new Signals field); I_fb per cell is not recorded (jomission recomputes
  C @ q offline).

## 3. Controls (R5) and readouts

| control | construction | expected |
|---|---|---|
| off | alpha = 0 | bitwise equal to the t8b_ref runs at JaxFNE 351f6048 (determinism check as T8B check 1) |
| uniform Phi | add a spatially constant Phi | no change (only E_axis enters) |
| zero gradient | C = 0 with the source readout active | bitwise equal to off |
| no feedback | open loop: inject the recorded I_eph(t) of the alpha = 1 run through I_ext | separates feedback from field presence |
| geometry matched | same E_z amplitude distribution, depths shuffled across modules | separates laminar geometry from field size |

Readouts per arm vs off, n = 3 paired seeds: (a) source amplitude (per-unit gain a_u); (b) spectral composition
(D_u, G, and phi for r_ab, r_gm) from `scripts/e2_t8a.py`; (c) collective dynamics: coherence change dC, band phase
locking of spikes to E_axis, and perturbation recovery (time for band power and coherence to return within the
off-arm seed range after the transient excitatory pulse to S ruled in section 6, analysed apart from the stationary
readouts); (d) motif organization:
the sealed T8 map scores. T1 stays FAIL whatever the result.

## 4. Calibration (sources: `EPH1_CALIBRATION_SOURCES_2026-12-02.md`)

| symbol | proposed value at alpha = 1 | basis | status |
|---|---|---|---|
| sigma | 0.3 S/m, isotropic | inside 0.26-0.40 (Anastassiou 2011 resistivity) | cited range; point value a choice |
| K_E | 0.12 mV per V/m | Bikson 2004 mean (rat CA1 slice); alternatives 0.18 (Deans 2007, CA3), 0.27 (Radman 2009 L5 example), about 0.25 from Fröhlich 2010 (0.49 +/- 0.12 mV at 2 mV/mm, ferret slice infragranular neurons, n 11; ratio DERIVED) | choice among cited values, not a cited macaque value; Radman's ranges include negatives, so "inside the range" checks nothing |
| K_PV, K_SOM | 0 | Radman interneurons -0.29 to 0.14, FS example -0.02; no class mean | assumption; sensitivity arm at the range ends |
| thickness T | 1750 um (bracket 1500-2000) | macaque V1 in vivo 1.5-2.0 mm (Zhang, Li, Callaway 2024 bioRxiv) | cited range; point value a choice |
| z_m | depth_rel_L4 x T: S -700, M 0, D +525 um | `lansa_density_X.json` units: "bins -0.6..0.4 of cortical depth around mid-L4" | INFERRED consistent (2026-12-02): Mulvey et al. 2024 (bioRxiv 10.1101/2024.03.27.587084v1) Methods 4.7 defines depth as (cell depth - mid-L4 depth) / total thickness, pia to white matter = 1, negative superficial; an axis -0.6..+0.4 spans exactly 1, so it is this space with mid-L4 at 0.6 of depth, placing S at 0.2 (L2/3), M at 0.6 (L4), D at 0.9 (L6) of depth and z = rel x T valid. Conflict left: `scripts/import_lansa_density.py` labels the source "uniform space", which Methods 4.11 defines as +-0.5 rescaled separately above and below L4; that space cannot hold -0.6 and would map to um piecewise. Confirm which space `standard_edges` in `LANSA_processed_cyto.mat` uses (owner, private tree) |
| h_m | slab thickness per module | not sourced (per-layer thickness NOT FOUND) | needed for the near field |
| R_m | sqrt(N_m / (pi n_A f_m)): S 198, M 124, D 134 um | n_A 200,000 neurons/mm^2, f 28/45/27% (O'Kusky & Colonnier 1982) | arithmetic DERIVED; the S/M/D to layer-group mapping and equating model cell counts with a real-density patch are choices |
| d_r, s_r | per receptor planes; not chosen | rat L5 E->E contacts 63% basal at 82 +/- 35 um, 27% apical oblique at 145 +/- 59 um (Markram 1997; contact distances, not current-dipole moments); PV dendritic contacts 82.5 +/- 50 um plus somatic (Kubota 2015); SST on tuft, apical and basal shafts (Wang 2004), no distance distribution | owner ruling needed |

Field scale (DERIVED by `scripts/eph1_field_scale.py` on t8b_ref s1, 2-8 s; far-field dipole form; recurrent
conductances only at fixed V_ref; per receptor, not summed, although AMPA and GABA currents are correlated and
partly cancel). Between modules the far-field form is valid: per um of net separation, the field from an adjacent
module is 50-70 times smaller than the script's Delta = 0 value (S/M 50, M/D 67) and S from D about 800 times
smaller; these ratios depend on z_m and so are conditional on its unit (section 4 row). The Delta = 0 values themselves (SD 0.04-0.26, 99th-percentile |AC| 0.12-1.0 mV/mm per um) are the
far-field formula evaluated where it does not hold (review finding, 2026-12-02); the within-module field needs the
plane model of section 1 and h_m, and its size and sign are UNKNOWN. Retracted: "the coupling acts mainly within a
module" and the 2-20 um net-separation estimate that rested on it. Kept as an order of magnitude only (INFERRED):
at alpha = 1 with a field of a few mV/mm the polarization is K E of order 0.3 mV at DC and less at gamma, so a null at
alpha = 1 is plausible unless the network amplifies it; the alpha grid needs supra-physical points as the positive
control.

Checks against physical observables (declared as checks, not fitted): the alpha = 1 field E_axis at each module
must fall in the in vivo range (median peak 2.36 mV/mm, Fröhlich 2010, ferret slow oscillation; typical under
5 mV/mm, Anastassiou 2011; no gamma-band amplitude was found, and Anastassiou's entrainment threshold rises from
0.74 mV/mm at 1 Hz to 5.58 mV/mm at 30 Hz); this check is void if d_r is set from the same in vivo amplitude;
the injected-current form must attenuate the polarization at 50-60 Hz by about the measured 0.4 (Deans 2007),
which the AdEx membrane low-pass sets. A field more than 10 times outside the in vivo range is a STOP, not a reason
to retune K or sigma.

Frequency transfer (DERIVED, ADEX_CELL_TYPE_DEFAULTS at 351f6048: C 200 pF, gL 10 nS for E, PV and SOM, so
tau_m = 20 ms at rest): a passive point membrane passes 1 / sqrt(1 + (2 pi f tau_m)^2) of the DC polarization,
0.157 at 50 Hz and 0.132 at 60 Hz, against about 0.4 measured (Deans 2007). The equivalent-current form therefore
under-transmits gamma-band fields 2.5-3 times at rest (less in the high-conductance state, where the effective tau
is shorter; not computed). The measured ratio reflects dendritic cable transfer (Aspart 2016 ball-and-stick B(f)).
Choice for the owner: (a) accept and declare that gamma coupling is underestimated; (b) add a declared linear
filter matching the cable transfer, which needs an engine filter on q (not in the section 2 request).

Synaptic planes from the cited contact distributions (owner ruling, section 6; DERIVED where arithmetic, ASSUMED
where marked). Each receptor's current on an E cell enters at one or more planes z_soma + d with weight w (sum 1)
and returns at the soma plane; the sign comes from I = g(E_r - V), so inhibitory (outward) currents make the
synaptic plane a source with no extra sign. Contact distances are path distances along dendrites; the vertical
offset is d = c x path, with c the mean vertical projection (ASSUMED bracket: apical oblique c_ap in [0.5, 1],
upward; basal c_b in [0, 0.5], downward, basal trees spreading around and below the soma).

| receptor | plane | weight w | path (um) | d (um) | source |
|---|---|---|---|---|---|
| ampa (E->E) | basal | 0.70 | 82 +/- 35 | -41 to 0 | Markram 1997: 63% basal, 27% apical oblique (weights renormalized over the 90% placed; the other 10% unplaced) |
| ampa (E->E) | apical oblique | 0.30 | 145 +/- 59 | +73 to +145 | same |
| gaba (PV->E) | soma | 0.10-0.37 | 0 | 0 (no dipole) | basket axo-somatic share 10-37% in rat frontal cortex (Kawaguchi & Kubota 1998, as cited in the Kubota et al. 2016 review); 12% of inhibitory contacts axo-somatic in monkey V1 (Beaulieu et al., as cited there) |
| gaba (PV->E) | dendritic | 0.63-0.90 | 82.5 +/- 50 | -41 to 0 (ASSUMED basal side; apical vs basal split NOT FOUND) | Kubota 2015 |
| gaba_sst (SOM->E) | tuft, apical, basal | NOT FOUND | NOT FOUND | NOT FOUND | Wang 2004 names targets only |

Net AMPA dipole per unit current, sum w d: from 0.70 x (-41) + 0.30 x 73 = -6.8 um to 0 + 0.30 x 145 = +43.5 um
(DERIVED over the bracket), so even its sign rests on the projection assumption at the low end; the plane model
keeps the two planes apart, so the near field does not depend on the net value alone. Gaps before the C matrix can
be built: the SOM->E planes (no distance distribution in the sources), the PV apical/basal split, and the projection
factors c; options are new sources, or a declared assumption with the in vivo field amplitude as the check.

## 5. Open before sealing

| item | status |
|---|---|
| d_r, s_r (source and sink planes per receptor) | ruled (section 6): from the cited contact distributions; the in vivo amplitude stays a check; AMPA and PV planes derived as ranges (section 4, "Synaptic planes"); SOM planes, the PV apical/basal split and the projection factors c are not in the sources |
| near-field model inside a module (planes, h_m, depth average) | to implement in `scripts/eph1_field_scale.py` before the C matrix is built |
| z_m unit | Methods 4.7 relative space fits (section 4 row, INFERRED); confirm that `standard_edges` uses 4.7, not the 4.11 uniform space |
| K_E, K_PV, K_SOM | ruled (section 6): K_E 0.12 mm nominal; K_PV = K_SOM = 0 as in section 4 |
| gamma under-transmission (0.16 vs 0.4 at 50 Hz) | ruled (section 6): option (a), declared |
| perturbation pulse | ruled in form (section 6); amplitude, phase-control method and meaningful-effect thresholds still to declare |
| alpha grid | ruled (section 6): 0, 0.25, 0.5, 0.75, 1, 3 |
| seed precision target | to declare (section 6 blocker) |
| JaxFNE feature SHA and its alpha = 0 bitwise check | engine work (jaxfne owner session) |
| decision rule per H06 outcome (enhances / disrupts / no change) | to declare from the four readouts |

## 6. Owner rulings (Hamm, chat, 2026-12-02)

Proposed in chat as "proposed rulings for owner approval"; asked whether they stand with a positive-control point,
Hamm answered "Yes, add alpha 3". The table below is therefore ruled, with the alpha grid amended to
0, 0.25, 0.5, 0.75, 1, 3 (alpha = 3 is the supra-physical positive control required by the todo procedure). These
rulings fill symbols in sections 3-5; the spec stays unsealed until the blockers listed after the table close.

| item | ruling | agent note |
|---|---|---|
| engine | `source_feedback` in JaxFNE AdEx, target 0.5.11+; JaxFNE owns the physics implementation, jomission the geometry, intervention and interpretation | the jaxfne session still needs Hamm's word there; acceptance list below adds to section 2 |
| d_r, s_r | published contact distributions | keeps the in vivo field amplitude as an independent check |
| K_E | 0.12 nominal, subject to dimensional verification | units: mV per V/m = mm (polarization length); 0.12 mm, as in Bikson 2004 |
| gamma transfer | option (a): accept and declare the underestimate (model/empirical at 50 Hz = 0.16/0.40 = 0.40); never compensate through alpha; frequency correction is a separate lineage | a null on superficial gamma then has limited interpretability, declared in advance |
| z_m | resolve against the original density source (Mulvey et al. 2024, bioRxiv 10.1101/2024.03.27.587084), mandatory before sealing | read 2026-12-02 (bioRxiv v1 full text, Methods 4.7 and 4.11); see the section 4 z_m row: 4.7 space fits, one confirmation left |
| alpha grid | 0, 0.25, 0.5, 0.75, 1, 3; alpha = 3 is the positive control | proposal was 0-1 only, which conflicted with the todo procedure's "positive control showing the term acts"; resolved by the owner adding 3 |
| perturbation | transient excitatory input to S, 20 ms provisional, amplitude calibrated independently (measurable, nonsaturating), timing matched across arms with the initial oscillation phase controlled; primary LANSA composite; secondary recovery time, band power, rates, crossover; unit = paired seed; decision by effect intervals against prospectively declared meaningful-effect thresholds; stationary and perturbation analyses kept separate | replaces the silence pulse in section 3 (c); the Model path has a per-step Poisson `rate_schedule_hz` at a2d6985d (`_model_simulate.py:2335`), not checked at 351f6048 |
| engine acceptance | exact legacy behavior when off; sign, dimensions and magnitude against an analytic source-receiver fixture; causal feedback without self-interaction; convergence as dt decreases; independent control of field generation, recording and feedback; no regression on existing AdEx routes | extends section 2 |
| interpretation | T8 stays the uncoupled reference N'; T1 stays FAIL | as section 3 |

Blockers before sealing (ruled): depth units, physical coupling calibration, source-receiver geometry, seed precision target, perturbation amplitude, decision thresholds.
